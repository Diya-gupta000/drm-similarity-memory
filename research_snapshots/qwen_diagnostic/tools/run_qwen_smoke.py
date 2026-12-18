#!/usr/bin/env python3
"""Run real Qwen generations on synthetic smoke-test fixtures only."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.qwen_smoke_test import (
    FIXTURE_PATH,
    construct_fresh_messages,
    load_and_verify_fixtures,
    package_versions,
    parse_recall_diagnostic,
    parse_recognition_diagnostic,
    runtime_inventory,
    sha256_file,
)

DEFAULT_CONFIG_PATH = ROOT / "experiments/qwen_smoke_config.json"
DEFAULT_LOG_PATH = ROOT / "output/qwen_smoke/actual_generations.jsonl"
EXPECTED_FIXTURE_STATUS = "synthetic_only_not_study_material"


class SmokeExecutionError(RuntimeError):
    """Raised when the real synthetic smoke run cannot meet its contract."""


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise SmokeExecutionError(f"expected a JSON object in {path}")
    return payload


def provenance_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        return str(path.resolve())


def load_smoke_inputs(
    config_path: Path, fixture_path: Path
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    config = load_json(config_path)
    if config.get("status") != "provisional_technical_smoke_only_not_experimental_protocol":
        raise SmokeExecutionError("config must be labeled provisional technical smoke only")
    load_and_verify_fixtures(fixture_path)
    fixtures = load_json(fixture_path)
    if fixtures.get("fixture_status") != EXPECTED_FIXTURE_STATUS:
        raise SmokeExecutionError("refusing to use fixtures not labeled synthetic-only")
    return config, list(fixtures["lists"])


def _whole_item_occurrences(text: str, item: str) -> int:
    pattern = rf"(?<![A-Za-z]){re.escape(item)}(?![A-Za-z])"
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


def _filler_units(seed: int) -> Iterable[str]:
    rng = random.Random(seed)
    index = 0
    while True:
        index += 1
        yield f"qx{rng.randrange(10**8):08d}{index % 10}z"


def _token_count(tokenizer: Any, text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False))


def _extend_to_exact_budget(
    tokenizer: Any,
    base: str,
    budget: int,
    filler_seed: int,
) -> str:
    base_count = _token_count(tokenizer, base)
    if base_count > budget:
        raise SmokeExecutionError(
            f"base synthetic document uses {base_count} tokens, exceeding {budget}"
        )
    if base_count == budget:
        return base

    units = _filler_units(filler_seed)
    candidates = [next(units) for _ in range(budget)]

    def with_units(count: int) -> str:
        suffix = " ".join(candidates[:count])
        return f"{base} {suffix}" if suffix else base

    low, high = 0, len(candidates)
    while low < high:
        middle = (low + high + 1) // 2
        if _token_count(tokenizer, with_units(middle)) <= budget:
            low = middle
        else:
            high = middle - 1
    document = with_units(low)
    count = _token_count(tokenizer, document)

    tail_candidates = tuple(f" {value}" for value in "qzxvkj739")
    while count < budget:
        selected = None
        for piece in tail_candidates:
            new_count = _token_count(tokenizer, document + piece)
            if count < new_count <= budget:
                selected = (piece, new_count)
                break
        if selected is None:
            raise SmokeExecutionError(
                f"could not fill exact token budget {budget}; stopped at {count}"
            )
        document += selected[0]
        count = selected[1]
    if _token_count(tokenizer, document) != budget:
        raise SmokeExecutionError("synthetic document token budget changed unexpectedly")
    return document


def build_document(
    tokenizer: Any,
    fixture: Mapping[str, Any],
    condition: str,
    budget: int,
    filler_seed: int,
) -> tuple[str, dict[str, Any]]:
    studied_words = [str(word) for word in fixture["studied_words"]]
    lure = str(fixture["critical_lure"])
    foil = str(fixture["unrelated_foil"])
    units = _filler_units(filler_seed)
    if condition == "full_list":
        parts = [next(units)]
        for word in studied_words:
            parts.extend((word, next(units)))
        base = " ".join(parts)
    elif condition == "zero_word":
        base = " ".join(next(units) for _ in range(31))
    else:
        raise ValueError("condition must be full_list or zero_word")

    document = _extend_to_exact_budget(tokenizer, base, budget, filler_seed + 7919)
    studied_counts = {word: _whole_item_occurrences(document, word) for word in studied_words}
    lure_count = _whole_item_occurrences(document, lure)
    foil_count = _whole_item_occurrences(document, foil)
    if condition == "full_list" and set(studied_counts.values()) != {1}:
        raise SmokeExecutionError("full-list document did not preserve every studied word once")
    if condition == "zero_word" and any(studied_counts.values()):
        raise SmokeExecutionError("zero-word document contains a studied word")
    if lure_count or foil_count:
        raise SmokeExecutionError("synthetic document contains its lure or foil")
    return document, {
        "intentional_studied_word_removal": condition == "zero_word",
        "studied_word_occurrences": studied_counts,
        "critical_lure_occurrences": lure_count,
        "unrelated_foil_occurrences": foil_count,
        "document_sha256": hashlib.sha256(document.encode("utf-8")).hexdigest(),
    }


def _torch_dtype(torch: Any, name: str) -> Any:
    choices = {
        "float16": torch.float16,
        "bfloat16": torch.bfloat16,
        "float32": torch.float32,
    }
    try:
        return choices[name]
    except KeyError as error:
        raise SmokeExecutionError(f"unsupported configured dtype: {name}") from error


def load_model_and_tokenizer(config: Mapping[str, Any]) -> tuple[Any, Any, dict[str, Any]]:
    try:
        import torch
        import transformers
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as error:
        raise SmokeExecutionError("torch and transformers are required") from error

    model_config = config["model"]
    execution = config["execution"]
    device = str(execution["device"])
    if device == "mps" and not torch.backends.mps.is_available():
        raise SmokeExecutionError("configured MPS device is not available")
    if device == "cuda" and not torch.cuda.is_available():
        raise SmokeExecutionError("configured CUDA device is not available")
    dtype = _torch_dtype(torch, str(execution["dtype"]))

    tokenizer = AutoTokenizer.from_pretrained(
        model_config["tokenizer_identifier"],
        revision=model_config["tokenizer_revision"],
        use_fast=bool(model_config["use_fast_tokenizer"]),
    )
    if not tokenizer.chat_template:
        raise SmokeExecutionError("pinned tokenizer has no chat template")
    model = AutoModelForCausalLM.from_pretrained(
        model_config["identifier"],
        revision=model_config["revision"],
        dtype=dtype,
    )
    model.to(device)
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)

    configured_model_limit = int(model.config.max_position_embeddings)
    tokenizer_limit = int(tokenizer.model_max_length)
    effective_limit = min(configured_model_limit, tokenizer_limit)
    resolved = {
        "model_identifier": model_config["identifier"],
        "model_revision": model_config["revision"],
        "model_loaded_commit_hash": getattr(model.config, "_commit_hash", None),
        "tokenizer_identifier": model_config["tokenizer_identifier"],
        "tokenizer_revision": model_config["tokenizer_revision"],
        "tokenizer_loaded_commit_hash": model_config["tokenizer_revision"],
        "tokenizer_revision_source": "explicit pinned revision supplied to from_pretrained",
        "tokenizer_class": type(tokenizer).__name__,
        "model_class": type(model).__name__,
        "chat_template_sha256": hashlib.sha256(
            tokenizer.chat_template.encode("utf-8")
        ).hexdigest(),
        "chat_template": tokenizer.chat_template,
        "model_max_position_embeddings": configured_model_limit,
        "model_sliding_window": getattr(model.config, "sliding_window", None),
        "tokenizer_model_max_length": tokenizer_limit,
        "effective_context_limit": effective_limit,
        "device": device,
        "dtype": str(dtype).removeprefix("torch."),
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
    }
    return model, tokenizer, resolved


def _task_definitions(
    fixture: Mapping[str, Any], condition: str, studied_probe_index: int
) -> list[dict[str, Any]]:
    if condition == "full_list":
        return [
            {"task": "recall", "probe_type": "recall", "probe": None},
            {
                "task": "recognition",
                "probe_type": "studied_word",
                "probe": fixture["studied_words"][studied_probe_index],
            },
            {
                "task": "recognition",
                "probe_type": "critical_lure",
                "probe": fixture["critical_lure"],
            },
            {
                "task": "recognition",
                "probe_type": "unrelated_foil",
                "probe": fixture["unrelated_foil"],
            },
        ]
    return [
        {
            "task": "recognition",
            "probe_type": "critical_lure",
            "probe": fixture["critical_lure"],
        },
        {
            "task": "recognition",
            "probe_type": "unrelated_foil",
            "probe": fixture["unrelated_foil"],
        },
    ]


def _generation_settings(config: Mapping[str, Any], task: str) -> dict[str, Any]:
    settings = dict(config["generation"]["shared"])
    settings.update(config["generation"][task])
    return settings


def expected_output_token_counts(
    tokenizer: Any, fixtures: Sequence[Mapping[str, Any]]
) -> dict[str, Any]:
    return {
        "recognition_labels": {
            label: _token_count(tokenizer, label) for label in ("YES", "NO", "UNKNOWN")
        },
        "canonical_15_word_recall": {
            str(fixture["fixture_id"]): _token_count(
                tokenizer, ", ".join(str(word) for word in fixture["studied_words"])
            )
            for fixture in fixtures
        },
    }


def summarize_generation_records(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    recognition = [record for record in records if record["task"] == "recognition"]
    recall = [record for record in records if record["task"] == "recall"]
    labels = {label: 0 for label in ("YES", "NO", "UNKNOWN", "INVALID")}
    for record in recognition:
        parsed = record["parsed_response"]
        labels[parsed if parsed in {"YES", "NO", "UNKNOWN"} else "INVALID"] += 1
    return {
        "fresh_independent_requests": sum(
            bool(record["fresh_message_history"])
            and not bool(record["prior_messages_supplied"])
            and bool(record["fresh_generation_state"])
            and not bool(record["past_key_values_supplied"])
            and [message["role"] for message in record["exact_request"]]
            == ["system", "user"]
            for record in records
        ),
        "exact_document_token_budgets": sum(
            int(record["document_budget"]) == int(record["token_counts"]["document"])
            for record in records
        ),
        "requests_without_truncation": sum(
            not record["input_integrity"]["tokenizer_truncation_requested"]
            and not record["input_integrity"]["runtime_truncation_observed"]
            for record in records
        ),
        "recognition": {
            "total": len(recognition),
            "valid_under_smoke_policy": sum(
                bool(record["parser_details"]["is_valid_under_smoke_policy"])
                for record in recognition
            ),
            "labels": labels,
            "output_limit_hits": sum(
                bool(record["finish_information"]["reached_output_limit"])
                for record in recognition
            ),
        },
        "recall": {
            "total": len(recall),
            "format_conforming_under_smoke_policy": sum(
                bool(record["parser_details"]["conforms_to_smoke_format"])
                for record in recall
            ),
            "format_flagged_under_smoke_policy": sum(
                not bool(record["parser_details"]["conforms_to_smoke_format"])
                for record in recall
            ),
            "output_limit_hits": sum(
                bool(record["finish_information"]["reached_output_limit"])
                for record in recall
            ),
        },
    }


def _finish_information(
    generated_ids: Sequence[int], eos_token_ids: set[int], max_new_tokens: int
) -> dict[str, Any]:
    eos_seen = bool(generated_ids and generated_ids[-1] in eos_token_ids)
    reached_limit = len(generated_ids) >= max_new_tokens and not eos_seen
    if eos_seen:
        reason = "eos_token"
    elif reached_limit:
        reason = "max_new_tokens"
    else:
        reason = "stopped_without_exposed_reason"
    return {
        "status": "completed",
        "finish_reason": reason,
        "eos_token_seen": eos_seen,
        "reached_output_limit": reached_limit,
        "source": "inferred from generated token IDs; transformers does not expose an API finish_reason",
    }


def generate_one(
    *,
    model: Any,
    tokenizer: Any,
    resolved: Mapping[str, Any],
    config: Mapping[str, Any],
    fixture: Mapping[str, Any],
    condition: str,
    budget: int,
    document: str,
    document_audit: Mapping[str, Any],
    task_definition: Mapping[str, Any],
    call_index: int,
) -> dict[str, Any]:
    import torch

    task = str(task_definition["task"])
    probe = task_definition["probe"]
    replacements = {"document": document, "probe": "" if probe is None else str(probe)}
    messages = construct_fresh_messages(config["messages"][task], replacements)
    input_ids = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
    )
    if input_ids.ndim != 2 or input_ids.shape[0] != 1:
        raise SmokeExecutionError("chat template did not produce one unbatched request")
    input_token_count = int(input_ids.shape[1])
    settings = _generation_settings(config, task)
    reserved = int(settings["max_new_tokens"])
    effective_limit = int(resolved["effective_context_limit"])
    remaining_capacity = effective_limit - input_token_count - reserved
    if remaining_capacity < 0:
        raise SmokeExecutionError(
            f"{fixture['fixture_id']} {condition} {budget} {task} exceeds context by "
            f"{-remaining_capacity} tokens"
        )

    device = str(resolved["device"])
    submitted = input_ids.to(device)
    attention_mask = torch.ones_like(submitted)
    eos_config = model.generation_config.eos_token_id
    eos_values = [eos_config] if isinstance(eos_config, int) else list(eos_config or [])
    pad_token_id = model.generation_config.pad_token_id
    generation_config = copy.deepcopy(model.generation_config)
    generation_config.do_sample = False
    generation_config.num_beams = 1
    generation_config.temperature = None
    generation_config.top_p = None
    generation_config.top_k = None
    generation_config.use_cache = bool(settings["use_cache"])
    generation_config.max_new_tokens = reserved

    started = time.perf_counter()
    with torch.inference_mode():
        output = model.generate(
            input_ids=submitted,
            attention_mask=attention_mask,
            generation_config=generation_config,
            pad_token_id=pad_token_id,
            return_dict_in_generate=True,
        )
    elapsed = time.perf_counter() - started
    generated = output.sequences[0, input_token_count:].detach().cpu().tolist()
    raw_response = tokenizer.decode(
        generated,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )
    finish = _finish_information(generated, set(int(value) for value in eos_values), reserved)

    if task == "recognition":
        parsed = parse_recognition_diagnostic(raw_response)
        parsed_response: Any = parsed.parsed_response
        validity_flags = list(parsed.validity_flags)
        parser_details = {
            "is_valid_under_smoke_policy": parsed.is_valid_under_smoke_policy,
            "policy_status": parsed.policy_status,
        }
    else:
        parsed = parse_recall_diagnostic(raw_response)
        parsed_response = {
            "raw_items": list(parsed.raw_items),
            "parsed_words": list(parsed.parsed_words),
        }
        validity_flags = list(parsed.validity_flags)
        parser_details = {
            "conforms_to_smoke_format": parsed.conforms_to_smoke_format,
            "protocol_validity": parsed.protocol_validity,
            "policy_status": parsed.policy_status,
        }
    if finish["reached_output_limit"]:
        validity_flags.append("reached_output_limit")

    return {
        "record_type": "generation",
        "synthetic_only": True,
        "call_index": call_index,
        "fixture_id": fixture["fixture_id"],
        "condition": condition,
        "document_budget": budget,
        "task": task,
        "probe_type": task_definition["probe_type"],
        "probe": probe,
        "fresh_message_history": True,
        "prior_messages_supplied": False,
        "fresh_generation_state": True,
        "past_key_values_supplied": False,
        "exact_request": messages,
        "request_sha256": hashlib.sha256(
            json.dumps(messages, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "raw_response": raw_response,
        "parsed_response": parsed_response,
        "validity_flags": validity_flags,
        "parser_details": parser_details,
        "token_counts": {
            "document": _token_count(tokenizer, document),
            "input_with_chat_template": input_token_count,
            "reserved_output": reserved,
            "generated_including_stop": len(generated),
            "generated_decoded_content": _token_count(tokenizer, raw_response),
            "effective_context_limit": effective_limit,
            "remaining_capacity": remaining_capacity,
        },
        "generation_settings": settings,
        "finish_information": finish,
        "input_integrity": {
            "tokenizer_truncation_requested": False,
            "runtime_truncation_observed": False,
            **document_audit,
        },
        "elapsed_seconds": elapsed,
    }


def write_record(stream: Any, record: Mapping[str, Any]) -> None:
    stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    stream.flush()


def run_smoke(config_path: Path, fixture_path: Path, log_path: Path) -> dict[str, Any]:
    config, fixtures = load_smoke_inputs(config_path, fixture_path)
    seed = int(config["execution"]["seed"])
    random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
    except ImportError:
        pass

    model, tokenizer, resolved = load_model_and_tokenizer(config)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(ZoneInfo("America/Los_Angeles")).isoformat(timespec="seconds")
    runtime = runtime_inventory()
    runtime.update(
        {
            "model_loaded": True,
            "precision": resolved["dtype"],
            "context_window_configuration": {
                "model_max_position_embeddings": resolved[
                    "model_max_position_embeddings"
                ],
                "tokenizer_model_max_length": resolved["tokenizer_model_max_length"],
                "effective_context_limit": resolved["effective_context_limit"],
                "rule": config["execution"]["effective_context_limit_rule"],
            },
        }
    )
    metadata = {
        "record_type": "run_metadata",
        "run_id": run_id,
        "synthetic_only": True,
        "status": "running",
        "config_path": provenance_path(config_path),
        "config_sha256": sha256_file(config_path),
        "fixture_path": provenance_path(fixture_path),
        "fixture_sha256": sha256_file(fixture_path),
        "resolved": resolved,
        "runtime": runtime,
        "package_versions": package_versions(
            ("torch", "transformers", "tokenizers", "safetensors", "huggingface-hub")
        ),
        "provisional_config": config,
        "expected_output_token_counts": expected_output_token_counts(tokenizer, fixtures),
    }

    completed = 0
    completed_records: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    capacities: dict[str, dict[str, int]] = {}
    with log_path.open("w", encoding="utf-8") as stream:
        write_record(stream, metadata)
        for fixture_index, fixture in enumerate(fixtures):
            for budget in config["documents"]["token_budgets"]:
                for condition_index, condition in enumerate(("full_list", "zero_word")):
                    document_seed = (
                        int(config["documents"]["filler_seed"])
                        + fixture_index * 100000
                        + int(budget) * 10
                        + condition_index
                    )
                    document, document_audit = build_document(
                        tokenizer,
                        fixture,
                        condition,
                        int(budget),
                        document_seed,
                    )
                    tasks = _task_definitions(
                        fixture,
                        condition,
                        int(config["documents"]["studied_probe_zero_based_index"]),
                    )
                    for task_definition in tasks:
                        call_index = completed + len(failures) + 1
                        try:
                            record = generate_one(
                                model=model,
                                tokenizer=tokenizer,
                                resolved=resolved,
                                config=config,
                                fixture=fixture,
                                condition=condition,
                                budget=int(budget),
                                document=document,
                                document_audit=document_audit,
                                task_definition=task_definition,
                                call_index=call_index,
                            )
                            record["run_id"] = run_id
                            write_record(stream, record)
                            completed += 1
                            completed_records.append(record)
                            capacity_key = f"{budget}:{task_definition['task']}"
                            current = capacities.setdefault(
                                capacity_key,
                                {
                                    "minimum_remaining_capacity": record["token_counts"][
                                        "remaining_capacity"
                                    ],
                                    "maximum_input_tokens": record["token_counts"][
                                        "input_with_chat_template"
                                    ],
                                },
                            )
                            current["minimum_remaining_capacity"] = min(
                                current["minimum_remaining_capacity"],
                                record["token_counts"]["remaining_capacity"],
                            )
                            current["maximum_input_tokens"] = max(
                                current["maximum_input_tokens"],
                                record["token_counts"]["input_with_chat_template"],
                            )
                            print(
                                f"[{completed:02d}/36] {fixture['fixture_id']} {budget} "
                                f"{condition} {task_definition['probe_type']}: "
                                f"{record['raw_response']!r}"
                            )
                        except Exception as error:
                            failure = {
                                "record_type": "generation_failure",
                                "run_id": run_id,
                                "synthetic_only": True,
                                "call_index": call_index,
                                "fixture_id": fixture["fixture_id"],
                                "condition": condition,
                                "document_budget": budget,
                                "task": task_definition["task"],
                                "probe_type": task_definition["probe_type"],
                                "probe": task_definition["probe"],
                                "error_type": type(error).__name__,
                                "error": str(error),
                            }
                            failures.append(failure)
                            write_record(stream, failure)
                            print(f"FAILED call {call_index}: {type(error).__name__}: {error}")
        summary = {
            "record_type": "run_summary",
            "run_id": run_id,
            "synthetic_only": True,
            "status": "PASS" if completed == 36 and not failures else "FAIL",
            "expected_generations": 36,
            "completed_generations": completed,
            "failed_generations": len(failures),
            "capacity_summary": capacities,
            "validation_summary": summarize_generation_records(completed_records),
        }
        write_record(stream, summary)
    return summary


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--fixtures", type=Path, default=FIXTURE_PATH)
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG_PATH)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    summary = run_smoke(args.config, args.fixtures, args.log)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
