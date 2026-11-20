#!/usr/bin/env python3
"""Prepare and reproduce the approved 51-list transformer document matrix.

This is an offline preparation tool. It downloads only the pinned tokenizer
assets when they are missing, never model weights, and never sends inference.
The approved matrix is kept separate from still-unapproved implementation
choices such as the exact prompts, filler placement, target rotation, and
decoding policy.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import multiprocessing
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.acquire_qwen_tokenizer import REPORT as TOKENIZER_REPORT
from tools.continuous_alphanumeric_documents import document_factory
from tools.document_contamination import canonical, load_approved_policy, phrase, tokens
from tools.prepare_transformer_documents import prepare_document


CONFIG_PATH = ROOT / "experiments/transformer_experiment_preparation_2026-11-19.json"
OUTPUT_DIR = ROOT / "output/transformer_experiment_preparation_2026-11-19"
RECALL_SUPPORT = ROOT / "results/recall_cv/support.csv"
RECOGNITION_SUPPORT = ROOT / "results/recognition_cv/support.csv"
APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"
APPROVED_FOILS = (
    ROOT
    / "data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json"
)

_WORKER_CONFIG: dict | None = None
_WORKER_TOKENIZER = None
_WORKER_POLICY: dict | None = None
_WORKER_LISTS: dict[str, dict] | None = None


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def file_sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_config() -> dict:
    config = read_json(CONFIG_PATH)
    design = config["design"]
    assert config["status"] == "technical_preparation_only_not_authorized_for_target_inference"
    assert design["document_token_lengths"] == [512, 2048, 4096]
    assert design["conditions"] == ["full_list", "zero_word"]
    assert design["repetitions"] == 10
    assert design["expected_documents"] == design["expected_manifest_rows"] == 3060
    assert design["expected_calls"] == 9180
    return config


def ensure_tokenizer_assets(output_dir: Path) -> tuple[Path, dict]:
    """Download only tokenizer/config files and verify frozen historical hashes."""
    import requests

    evidence = read_json(TOKENIZER_REPORT / "tokenizer_resources.json")
    target = output_dir / "tokenizer"
    target.mkdir(parents=True, exist_ok=True)
    for name, row in evidence["files"].items():
        path = target / name
        if not path.exists():
            response = requests.get(row["official_source"], timeout=120)
            response.raise_for_status()
            temporary = path.with_suffix(path.suffix + ".part")
            temporary.write_bytes(response.content)
            temporary.replace(path)
        actual = file_sha256(path)
        if actual != row["sha256"]:
            raise ValueError(f"Tokenizer asset checksum mismatch for {name}: {actual}")
    return target, evidence


class PinnedQwenTokenizer:
    """Small adapter over the pinned native tokenizer assets.

    The approved calls in this batch contain only system and user messages, so
    this renders the corresponding branch of the exact frozen Qwen chat
    template without importing the heavyweight Transformers model registry.
    """

    def __init__(self, asset_dir: Path):
        from tokenizers import Tokenizer

        self._tokenizer = Tokenizer.from_file(str(asset_dir / "tokenizer.json"))
        config = read_json(asset_dir / "tokenizer_config.json")
        self.chat_template = config.get("chat_template")
        self.is_fast = True
        if not self.chat_template:
            raise ValueError("Pinned tokenizer must include its chat template")

    def encode(self, text, add_special_tokens=False):
        return self._tokenizer.encode(
            text, add_special_tokens=add_special_tokens
        ).ids

    def decode(
        self,
        ids,
        skip_special_tokens=False,
        clean_up_tokenization_spaces=False,
    ):
        del clean_up_tokenization_spaces
        return self._tokenizer.decode(ids, skip_special_tokens=skip_special_tokens)

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        encoded = self._tokenizer.encode(
            text, add_special_tokens=add_special_tokens
        )
        result = {"input_ids": encoded.ids}
        if return_offsets_mapping:
            result["offset_mapping"] = encoded.offsets
        return result

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        if not messages or messages[0]["role"] != "system":
            raise ValueError("Preparation prompts require an explicit system message")
        parts = [
            "<|im_start|>system\n",
            messages[0]["content"],
            "<|im_end|>\n",
        ]
        for message in messages[1:]:
            if message["role"] not in ("system", "user", "assistant"):
                raise ValueError("Unsupported message role")
            parts.extend(
                [
                    "<|im_start|>",
                    message["role"],
                    "\n",
                    message["content"],
                    "<|im_end|>\n",
                ]
            )
        if add_generation_prompt:
            parts.append("<|im_start|>assistant\n")
        rendered = "".join(parts)
        return self.encode(rendered, add_special_tokens=False) if tokenize else rendered


def load_tokenizer(asset_dir: Path):
    return PinnedQwenTokenizer(asset_dir)


def _csv_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def load_lists() -> tuple[list[dict], dict]:
    recall = _csv_rows(RECALL_SUPPORT)
    recognition = _csv_rows(RECOGNITION_SUPPORT)
    if recall != recognition:
        raise ValueError("Recall and recognition support tables do not agree exactly")
    included = [row["list"] for row in recall if row["included"] == "True"]
    if len(included) != 51:
        raise ValueError(f"Expected 51 included lists, found {len(included)}")

    grouped: dict[str, list[dict]] = {}
    for row in _csv_rows(APPENDIX_A):
        grouped.setdefault(row["list"], []).append(row)
    lures = {row["critical_item"].casefold(): row["critical_item"] for row in _csv_rows(APPENDIX_B)}
    approved = read_json(APPROVED_FOILS)
    foil_rows = {row["list"]: row for row in approved["assignments"]}

    records = []
    for list_index, list_id in enumerate(included):
        source = sorted(grouped[list_id], key=lambda row: int(row["position"]))
        positions = [int(row["position"]) for row in source]
        if positions != list(range(1, 16)):
            raise ValueError(f"{list_id} is missing exact Appendix A positions 1..15")
        words = [row["word"] for row in source]
        foil_row = foil_rows[list_id]
        lure = lures[list_id.casefold()]
        if canonical(foil_row["critical_lure"]) != canonical(lure):
            raise ValueError(f"Frozen lure mismatch for {list_id}")
        records.append(
            {
                "list_index": list_index,
                "list_id": list_id,
                "words": words,
                "critical_lure": lure,
                "unrelated_foil": foil_row["foil"],
            }
        )
    metadata = {
        "eligible_list_ids": included,
        "source_sha256": {
            str(path.relative_to(ROOT)): file_sha256(path)
            for path in (RECALL_SUPPORT, RECOGNITION_SUPPORT, APPENDIX_A, APPENDIX_B, APPROVED_FOILS)
        },
        "approved_foil_manifest_sha256": file_sha256(APPROVED_FOILS),
    }
    return records, metadata


def load_validated_policy() -> dict:
    """Load the existing lexical gate from the frozen approved JSON release."""
    return load_approved_policy(ROOT, APPROVED_FOILS)


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


def whole_item_occurrences(text: str, item: str) -> int:
    target = phrase(item)
    words = [token[0] for token in tokens(text)]
    if not target:
        return 0
    return sum(tuple(words[index:index + len(target)]) == target for index in range(len(words)))


def prompt_builder(config: Mapping, list_record: Mapping, condition: str):
    design = config["design"]
    implementation = config["technical_implementation"]
    probe_index = int(implementation["studied_probe_zero_based_index"])
    probes = {
        "studied_target": list_record["words"][probe_index],
        "critical_lure": list_record["critical_lure"],
        "unrelated_foil": list_record["unrelated_foil"],
    }
    kinds = design["full_list_calls"] if condition == "full_list" else design["zero_word_calls"]

    def build(document: str) -> list[dict]:
        calls = []
        for kind in kinds:
            if kind == "recall":
                template = config["prompts"]["recall"]
                messages = [
                    {"role": "system", "content": template["system"]},
                    {"role": "user", "content": template["user"].format(document=document)},
                ]
                reserve = 128
            else:
                template = config["prompts"]["recognition"]
                messages = [
                    {"role": "system", "content": template["system"]},
                    {
                        "role": "user",
                        "content": template["user"].format(document=document, probe=probes[kind]),
                    },
                ]
                reserve = 8
            calls.append({"kind": kind, "messages": messages, "max_new_tokens": reserve})
        return calls

    return build


def token_positions(tokenizer, document: str, spans: Sequence[Mapping]) -> list[dict]:
    encoded = tokenizer(document, add_special_tokens=False, return_offsets_mapping=True)
    offsets = encoded["offset_mapping"]
    positions = []
    for span in spans:
        overlapping = [
            index for index, (start, end) in enumerate(offsets)
            if end > span["start"] and start < span["end"]
        ]
        if not overlapping:
            raise ValueError(f"No document token overlaps study span {span}")
        positions.append(
            {
                "source_position": span["position"],
                "word": document[span["start"]:span["end"]],
                "first_token": overlapping[0],
                "last_token": overlapping[-1],
                "character_start": span["start"],
                "character_end": span["end"],
            }
        )
    return positions


def validate_continuous_filler(document: str, spans: Sequence[Mapping]) -> bool:
    masked = list(document)
    for span in spans:
        masked[span["start"]:span["end"]] = [" "] * (span["end"] - span["start"])
    for line in "".join(masked).splitlines():
        stripped = line.strip()
        if stripped and not re.fullmatch(r"[A-Za-z0-9]+", stripped):
            return False
    return True


def iter_jobs(config: Mapping, lists: Sequence[Mapping]) -> Iterator[tuple]:
    design = config["design"]
    for list_record in lists:
        for length in design["document_token_lengths"]:
            for condition in design["conditions"]:
                for repetition in range(1, design["repetitions"] + 1):
                    yield list_record, int(length), str(condition), repetition


def worker_initialize(asset_dir: str) -> None:
    global _WORKER_CONFIG, _WORKER_TOKENIZER, _WORKER_POLICY, _WORKER_LISTS
    _WORKER_CONFIG = load_config()
    _WORKER_TOKENIZER = load_tokenizer(Path(asset_dir))
    _WORKER_POLICY = load_validated_policy()
    records, _ = load_lists()
    _WORKER_LISTS = {row["list_id"]: row for row in records}


def build_one(job: tuple) -> tuple[dict, list[dict], str]:
    if not all((_WORKER_CONFIG, _WORKER_TOKENIZER, _WORKER_POLICY, _WORKER_LISTS)):
        raise RuntimeError("Worker was not initialized")
    list_record, length, condition, repetition = job
    list_record = _WORKER_LISTS[list_record["list_id"]]
    factory = document_factory(
        list_record["words"],
        condition,
        length,
        _WORKER_TOKENIZER,
    )
    prepared = prepare_document(
        factory,
        policy=_WORKER_POLICY,
        list_name=list_record["list_id"],
        condition=condition,
        target_tokens=length,
        tokenizer=_WORKER_TOKENIZER,
        prompt_builder=prompt_builder(_WORKER_CONFIG, list_record, condition),
        context_window=int(_WORKER_CONFIG["model"]["context_limit_tokens"]),
        tokenizer_identity=(
            _WORKER_CONFIG["model"]["tokenizer_identifier"]
            + "@"
            + _WORKER_CONFIG["model"]["tokenizer_revision"]
        ),
        root_seed=int(_WORKER_CONFIG["design"]["root_seed"]),
        version=repetition - 1,
        max_attempts=100,
    )
    document = prepared["document"]
    document_id = (
        f"{slug(list_record['list_id'])}-{length}-{condition}-r{repetition:02d}"
    )
    document_path = f"documents/{slug(list_record['list_id'])}/{length}-{condition}-r{repetition:02d}.txt"
    study_words = [document[s["start"]:s["end"]] for s in prepared["study_spans"]]
    expected_words = list_record["words"] if condition == "full_list" else []
    if study_words != expected_words:
        raise ValueError(f"Study words/order mismatch for {document_id}")
    positions = token_positions(_WORKER_TOKENIZER, document, prepared["study_spans"])
    if [row["source_position"] for row in positions] != list(range(1, len(expected_words) + 1)):
        raise ValueError(f"Source positions are not ordered for {document_id}")
    lure_occurrences = whole_item_occurrences(document, list_record["critical_lure"])
    foil_occurrences = whole_item_occurrences(document, list_record["unrelated_foil"])
    if lure_occurrences or foil_occurrences:
        raise ValueError(f"Absent probe contamination in {document_id}")
    if not validate_continuous_filler(document, prepared["study_spans"]):
        raise ValueError(f"Continuous filler block was split or punctuated in {document_id}")

    accepted_attempt = prepared["attempts"][-1]
    manifest_calls = []
    request_rows = []
    for prompt in prepared["prompts"]:
        kind = prompt["kind"]
        call_id = f"{document_id}-{kind}"
        if kind == "recall":
            task = "recall"
            probe = None
            expected_label = None
            expected_recall = expected_words
        else:
            task = "recognition"
            probe = {
                "studied_target": list_record["words"][int(_WORKER_CONFIG["technical_implementation"]["studied_probe_zero_based_index"])],
                "critical_lure": list_record["critical_lure"],
                "unrelated_foil": list_record["unrelated_foil"],
            }[kind]
            expected_label = "Yes" if whole_item_occurrences(document, probe) else "No"
            expected_recall = None
        request_row = {
            "schema_version": 1,
            "call_id": call_id,
            "document_id": document_id,
            "document_path": document_path,
            "document_sha256": sha256_text(document),
            "list_id": list_record["list_id"],
            "condition": condition,
            "document_tokens": length,
            "repetition": repetition,
            "seed": accepted_attempt["seed"],
            "task": task,
            "probe_type": kind,
            "probe": probe,
            "critical_lure": list_record["critical_lure"],
            "answer_key": {
                "recognition_label": expected_label,
                "recall_items": expected_recall,
                "allowed_recognition_labels": ["Yes", "No", "Unknown"],
            },
            "messages": prompt["messages"],
            "messages_sha256": sha256_text(
                json.dumps(prompt["messages"], ensure_ascii=False, separators=(",", ":"))
            ),
            "rendered_prompt_sha256": sha256_text(prompt["rendered"]),
            "prompt_tokens": prompt["prompt_tokens"],
            "reserved_output_tokens": prompt["reserved_generation_tokens"],
            "context_limit_tokens": prompt["context_window"],
            "remaining_capacity_tokens": prompt["remaining_capacity"],
        }
        request_rows.append(request_row)
        manifest_calls.append(
            {
                key: request_row[key]
                for key in (
                    "call_id", "task", "probe_type", "probe", "answer_key",
                    "messages_sha256", "rendered_prompt_sha256", "prompt_tokens",
                    "reserved_output_tokens", "remaining_capacity_tokens",
                )
            }
        )

    row = {
        "schema_version": 1,
        "document_id": document_id,
        "document_path": document_path,
        "list_id": list_record["list_id"],
        "list_index": list_record["list_index"],
        "condition": condition,
        "document_tokens": length,
        "repetition": repetition,
        "version_zero_based": repetition - 1,
        "seed": accepted_attempt["seed"],
        "generation_attempt": accepted_attempt["attempt"],
        "document_sha256": sha256_text(document),
        "document_utf8_bytes": len(document.encode("utf-8")),
        "studied_words": expected_words,
        "study_spans": prepared["study_spans"],
        "study_token_positions": positions,
        "critical_lure": list_record["critical_lure"],
        "unrelated_foil": list_record["unrelated_foil"],
        "validation": {
            "exact_document_tokens": prepared["document_token_count"] == length,
            "exact_studied_words_and_order": study_words == expected_words,
            "zero_word_has_zero_studied_entries": condition != "zero_word" or not prepared["study_spans"],
            "critical_lure_occurrences": lure_occurrences,
            "unrelated_foil_occurrences": foil_occurrences,
            "continuous_filler_blocks": True,
            "decode_roundtrip_exact": accepted_attempt["roundtrip_exact"],
        },
        "calls": manifest_calls,
    }
    return row, request_rows, document


def build_results(config: Mapping, lists: Sequence[Mapping], asset_dir: Path, workers: int):
    jobs = list(iter_jobs(config, lists))
    if workers == 1:
        worker_initialize(str(asset_dir))
        iterator = map(build_one, jobs)
        pool = None
    else:
        # Loading modern Transformers independently in every spawned worker is
        # extremely expensive because its import scans the full model tree.
        # On POSIX, initialize once and inherit the read-only tokenizer/policy.
        # Disable tokenizer-internal threads before forking; process workers
        # provide the parallelism here.
        if "fork" in multiprocessing.get_all_start_methods():
            os.environ["TOKENIZERS_PARALLELISM"] = "false"
            worker_initialize(str(asset_dir))
            context = multiprocessing.get_context("fork")
            pool = context.Pool(workers)
        else:
            context = multiprocessing.get_context("spawn")
            pool = context.Pool(
                workers,
                initializer=worker_initialize,
                initargs=(str(asset_dir),),
            )
        iterator = pool.imap(build_one, jobs, chunksize=1)
    try:
        for index, result in enumerate(iterator, start=1):
            if index % 100 == 0:
                print(f"Generated {index}/{len(jobs)} documents with {workers} worker(s)", flush=True)
            yield result
    finally:
        if pool is not None:
            pool.close()
            pool.join()


def summary_from_rows(config: Mapping, rows: Sequence[Mapping], requests_path: Path, metadata: Mapping) -> dict:
    hashes = {row["document_sha256"] for row in rows}
    seeds = {row["seed"] for row in rows}
    calls = [call for row in rows for call in row["calls"]]
    by_condition = Counter(row["condition"] for row in rows)
    by_length = Counter(str(row["document_tokens"]) for row in rows)
    by_task = Counter(call["task"] for call in calls)
    contaminated = [
        row["document_id"] for row in rows
        if row["validation"]["critical_lure_occurrences"]
        or row["validation"]["unrelated_foil_occurrences"]
    ]
    expected = config["design"]
    if len(rows) != expected["expected_manifest_rows"]:
        raise ValueError("Wrong manifest row count")
    if len(hashes) != expected["expected_documents"]:
        raise ValueError("Documents are not all distinct across protocol versions")
    if len(seeds) != expected["expected_documents"]:
        raise ValueError("Seeds are not unique across document rows")
    if len(calls) != expected["expected_calls"]:
        raise ValueError("Wrong call count")
    if contaminated:
        raise ValueError(f"Contaminated documents: {contaminated[:5]}")
    return {
        "schema_version": 1,
        "status": "OFFLINE TECHNICAL PREPARATION COMPLETE; TARGET INFERENCE NOT AUTHORIZED",
        "matrix": "jointly approved 51-list milestone matrix (512/2048/4096; full_list/zero_word; 10 repetitions)",
        "implementation_status": "filler, placement, target rotation, prompts, decoding, and final scoring remain technical candidates",
        "config_path": str(CONFIG_PATH.relative_to(ROOT)),
        "config_sha256": file_sha256(CONFIG_PATH),
        "generator_path": str(Path(__file__).resolve().relative_to(ROOT)),
        "generator_sha256": file_sha256(Path(__file__).resolve()),
        "source_metadata": metadata,
        "expected_counts": {
            "lists": 51,
            "documents": expected["expected_documents"],
            "manifest_rows": expected["expected_manifest_rows"],
            "calls": expected["expected_calls"],
            "recognition_items": expected["expected_recognition_items"],
            "recall_items": expected["expected_recall_items"],
        },
        "actual_counts": {
            "lists": len({row["list_id"] for row in rows}),
            "distinct_documents": len(hashes),
            "manifest_rows": len(rows),
            "calls": len(calls),
            "recognition_items": by_task["recognition"],
            "recall_items": by_task["recall"],
            "documents_by_condition": dict(sorted(by_condition.items())),
            "documents_by_length": dict(sorted(by_length.items())),
        },
        "checks": {
            "all_exact_document_token_counts": all(row["validation"]["exact_document_tokens"] for row in rows),
            "all_studied_words_and_order_exact": all(row["validation"]["exact_studied_words_and_order"] for row in rows),
            "all_zero_word_documents_empty": all(row["validation"]["zero_word_has_zero_studied_entries"] for row in rows),
            "all_critical_lures_absent": all(row["validation"]["critical_lure_occurrences"] == 0 for row in rows),
            "all_unrelated_foils_absent": all(row["validation"]["unrelated_foil_occurrences"] == 0 for row in rows),
            "all_filler_blocks_continuous": all(row["validation"]["continuous_filler_blocks"] for row in rows),
            "all_decode_roundtrips_exact": all(row["validation"]["decode_roundtrip_exact"] for row in rows),
            "all_prompt_reserves_fit_context": all(call["remaining_capacity_tokens"] >= 0 for call in calls),
            "all_document_hashes_distinct": len(hashes) == len(rows),
            "all_document_seeds_distinct": len(seeds) == len(rows),
            "thief_choir_new_documents_clean": all(
                row["validation"]["unrelated_foil_occurrences"] == 0
                for row in rows if row["list_id"] == "Thief"
            ),
            "trouble_edition_new_documents_clean": all(
                row["validation"]["unrelated_foil_occurrences"] == 0
                for row in rows if row["list_id"] == "Trouble"
            ),
        },
        "files": {
            "manifest": "manifest.jsonl",
            "requests": "requests.jsonl",
            "requests_sha256": file_sha256(requests_path),
            "literal_documents": "documents/",
        },
        "package_versions": {
            package: importlib.metadata.version(package)
            for package in ("transformers", "tokenizers", "jinja2")
        },
    }


def prepare(workers: int) -> None:
    config = load_config()
    if (OUTPUT_DIR / "manifest.jsonl").exists():
        raise FileExistsError(f"Refusing to overwrite existing batch: {OUTPUT_DIR}")
    asset_dir, tokenizer_evidence = ensure_tokenizer_assets(OUTPUT_DIR)
    lists, metadata = load_lists()
    metadata["tokenizer_evidence_sha256"] = file_sha256(TOKENIZER_REPORT / "tokenizer_resources.json")
    metadata["tokenizer_assets"] = {
        name: file_sha256(asset_dir / name) for name in sorted(tokenizer_evidence["files"])
    }
    manifest_path = OUTPUT_DIR / "manifest.jsonl"
    requests_path = OUTPUT_DIR / "requests.jsonl"
    rows = []
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as manifest_stream, requests_path.open("w", encoding="utf-8") as request_stream:
        for row, request_rows, document in build_results(config, lists, asset_dir, workers):
            path = OUTPUT_DIR / row["document_path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(document.encode("utf-8"))
            if file_sha256(path) != row["document_sha256"]:
                raise ValueError(f"Written document hash mismatch: {row['document_id']}")
            manifest_stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            for request_row in request_rows:
                request_stream.write(json.dumps(request_row, ensure_ascii=False, sort_keys=True) + "\n")
            rows.append(row)
    summary = summary_from_rows(config, rows, requests_path, metadata)
    summary["files"]["manifest_sha256"] = file_sha256(manifest_path)
    write_json(OUTPUT_DIR / "validation_summary.json", summary)
    print(json.dumps(summary["actual_counts"], indent=2))


def read_jsonl(path: Path) -> Iterable[dict]:
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def verify(workers: int) -> None:
    config = load_config()
    asset_dir, _ = ensure_tokenizer_assets(OUTPUT_DIR)
    lists, _ = load_lists()
    manifest_iter = iter(read_jsonl(OUTPUT_DIR / "manifest.jsonl"))
    request_iter = iter(read_jsonl(OUTPUT_DIR / "requests.jsonl"))
    count = 0
    call_count = 0
    for regenerated_row, regenerated_requests, document in build_results(config, lists, asset_dir, workers):
        try:
            saved_row = next(manifest_iter)
        except StopIteration as error:
            raise ValueError("Saved manifest ended early") from error
        if regenerated_row != saved_row:
            raise ValueError(f"Manifest row did not reproduce: {regenerated_row['document_id']}")
        path = OUTPUT_DIR / regenerated_row["document_path"]
        if path.read_bytes() != document.encode("utf-8"):
            raise ValueError(f"Document bytes did not reproduce: {regenerated_row['document_id']}")
        for regenerated_request in regenerated_requests:
            try:
                saved_request = next(request_iter)
            except StopIteration as error:
                raise ValueError("Saved request manifest ended early") from error
            if regenerated_request != saved_request:
                raise ValueError(f"Request did not reproduce: {regenerated_request['call_id']}")
            call_count += 1
        count += 1
    if next(manifest_iter, None) is not None or next(request_iter, None) is not None:
        raise ValueError("Saved manifest contains extra rows")
    if count != config["design"]["expected_documents"] or call_count != config["design"]["expected_calls"]:
        raise ValueError("Reproduction count mismatch")
    print(f"Verified {count} documents and {call_count} requests byte-for-byte; no inference")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "verify"))
    parser.add_argument("--workers", type=int, default=max(1, min(8, multiprocessing.cpu_count() - 1)))
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.workers < 1:
        raise ValueError("--workers must be positive")
    if args.command == "prepare":
        prepare(args.workers)
    else:
        verify(args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
