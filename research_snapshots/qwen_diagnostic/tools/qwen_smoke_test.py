#!/usr/bin/env python3
"""Fail-closed, synthetic-only preflight for the planned Qwen experiment.

This script intentionally does not choose protocol decisions that
``docs/transformer_protocol.md`` leaves unresolved.  It exercises only checks
that are meaningful before the protocol is frozen and writes a machine-readable
JSONL audit.  A blocked run exits with status 2.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = ROOT / "docs/transformer_protocol.md"
PROJECT_PLAN_PATH = ROOT / "docs/project_plan.md"
FIXTURE_PATH = ROOT / "tests/fixtures/qwen_smoke_synthetic.json"
DEFAULT_LOG_PATH = ROOT / "output/qwen_smoke/smoke_log.jsonl"

EXPECTED_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
EXPECTED_DOCUMENT_BUDGETS = (512, 2048, 4096)
BLOCKED_PROTOCOL_FIELDS = (
    "model revision",
    "tokenizer identifier and revision",
    "system prompt",
    "recall prompt",
    "recognition prompt",
    "recall generation settings and output limit",
    "recognition generation settings and output limit",
    "effective context limit and precision policy",
    "recognition normalization and parsing rules",
    "recall normalization, matching, and validity rules",
    "filler generation, screening, and word-placement rules",
)

RECOGNITION_LABEL_RE = re.compile(r"\b(yes|no|unknown)\b", re.IGNORECASE)
WORD_ITEM_RE = re.compile(r"^[A-Za-z]+(?:[ '-][A-Za-z]+)*$")
BULLET_RE = re.compile(r"(?m)^\s*(?:[-*\u2022]|\d+[.)])\s+")


@dataclass(frozen=True)
class RecognitionDiagnostic:
    """A provisional diagnostic, not the frozen experiment scorer."""

    raw_response: str
    parsed_response: str | None
    is_valid_under_smoke_policy: bool
    validity_flags: tuple[str, ...]
    policy_status: str = "provisional_unfrozen"


@dataclass(frozen=True)
class RecallDiagnostic:
    """Lossless recall-format diagnostics under a provisional strict policy."""

    raw_response: str
    raw_items: tuple[str, ...]
    parsed_words: tuple[str, ...]
    conforms_to_smoke_format: bool
    protocol_validity: None
    validity_flags: tuple[str, ...]
    policy_status: str = "provisional_unfrozen"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_recognition_diagnostic(raw_response: str) -> RecognitionDiagnostic:
    """Accept only one bare label after case-folding and edge whitespace removal.

    Punctuation, explanations, and multiple label occurrences remain invalid.
    This conservative behavior is a smoke-test policy only because the project
    protocol explicitly leaves recognition parsing unresolved.
    """

    stripped = raw_response.strip()
    if not stripped:
        return RecognitionDiagnostic(raw_response, None, False, ("empty_output",))

    upper = stripped.upper()
    if upper in {"YES", "NO", "UNKNOWN"}:
        return RecognitionDiagnostic(raw_response, upper, True, ())

    matches = [match.group(1).upper() for match in RECOGNITION_LABEL_RE.finditer(stripped)]
    flags: list[str] = []
    if len(matches) > 1:
        flags.append("multiple_answers")
    elif len(matches) == 1:
        if re.fullmatch(r"[A-Za-z]+[.!?]", stripped):
            flags.append("surrounding_punctuation")
        else:
            flags.append("explanatory_or_extra_text")
    else:
        flags.append("no_allowed_label")
    return RecognitionDiagnostic(raw_response, None, False, tuple(flags))


def parse_recall_diagnostic(raw_response: str) -> RecallDiagnostic:
    """Preserve every comma-delimited item and flag suspicious formatting.

    No word is matched to a fixture or study list, de-duplicated, corrected, or
    discarded.  ``protocol_validity`` is always null until the scoring rules are
    frozen.
    """

    if raw_response == "":
        return RecallDiagnostic(
            raw_response,
            (),
            (),
            False,
            None,
            ("empty_output",),
        )

    raw_items = tuple(raw_response.split(","))
    parsed_words = tuple(item.strip() for item in raw_items)
    flags: list[str] = []
    if not raw_response.strip():
        flags.append("empty_output")
    if BULLET_RE.search(raw_response):
        flags.append("bullets")
    if "\n" in raw_response or ":" in raw_response or ";" in raw_response:
        flags.append("extra_explanation_or_noncomma_structure")
    if any(item == "" for item in parsed_words):
        flags.append("empty_item")

    nonempty = [item.casefold() for item in parsed_words if item]
    if len(nonempty) != len(set(nonempty)):
        flags.append("duplicate_item")
    if any(item and not WORD_ITEM_RE.fullmatch(item) for item in parsed_words):
        flags.append("incomplete_or_nonword_item")

    return RecallDiagnostic(
        raw_response,
        raw_items,
        parsed_words,
        not flags,
        None,
        tuple(flags),
    )


def construct_fresh_messages(
    template: Sequence[Mapping[str, str]], replacements: Mapping[str, str]
) -> list[dict[str, str]]:
    """Construct a new message list without accepting prior conversation state."""

    messages: list[dict[str, str]] = []
    for message in template:
        role = message.get("role")
        content = message.get("content")
        if role not in {"system", "user", "assistant"} or not isinstance(content, str):
            raise ValueError("each message requires a supported role and string content")
        messages.append({"role": role, "content": content.format_map(replacements)})
    return messages


def verify_independent_construction() -> dict[str, Any]:
    """Inspect object identity and exact messages for two synthetic calls."""

    # This text tests the builder only.  It is deliberately not presented as an
    # experimental prompt, because the exact protocol prompts are not frozen.
    template = (
        {"role": "system", "content": "SYNTHETIC REQUEST-CONSTRUCTION CHECK"},
        {"role": "user", "content": "Document: {document}\nProbe: {probe}"},
    )
    first = construct_fresh_messages(template, {"document": "alpha 01", "probe": "copper"})
    second = construct_fresh_messages(template, {"document": "beta 02", "probe": "tractor"})
    independent = (
        first is not second
        and all(left is not right for left, right in zip(first, second))
        and "alpha 01" not in json.dumps(second)
        and "copper" not in json.dumps(second)
        and "beta 02" not in json.dumps(first)
        and "tractor" not in json.dumps(first)
    )
    return {
        "independent": independent,
        "first_messages": first,
        "second_messages": second,
        "inspection": {
            "distinct_history_objects": first is not second,
            "distinct_message_objects": all(
                left is not right for left, right in zip(first, second)
            ),
            "no_cross_call_content": independent,
        },
        "scope": "generic builder only; exact protocol requests remain blocked",
    }


def load_and_verify_fixtures(path: Path = FIXTURE_PATH) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("fixture_status") != "synthetic_only_not_study_material":
        raise ValueError("fixture must be explicitly labeled synthetic-only")
    lists = payload.get("lists")
    if not isinstance(lists, list) or len(lists) < 2:
        raise ValueError("at least two synthetic lists are required")

    verified_ids: list[str] = []
    for fixture in lists:
        words = fixture.get("studied_words")
        lure = fixture.get("critical_lure")
        foil = fixture.get("unrelated_foil")
        if not isinstance(words, list) or len(words) != 15:
            raise ValueError("each synthetic fixture must have exactly 15 studied words")
        normalized = [str(word).casefold() for word in words]
        if len(normalized) != len(set(normalized)):
            raise ValueError("synthetic studied words must be unique")
        if str(lure).casefold() in normalized or str(foil).casefold() in normalized:
            raise ValueError("synthetic lure and foil must be absent from studied words")
        if str(lure).casefold() == str(foil).casefold():
            raise ValueError("synthetic lure and foil must differ")
        verified_ids.append(str(fixture["fixture_id"]))
    return {"fixture_count": len(lists), "fixture_ids": verified_ids, "verified": True}


def package_versions(names: Iterable[str]) -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for name in names:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def sysctl_value(name: str) -> str | None:
    """Read one non-sensitive macOS hardware value when available."""

    try:
        return subprocess.check_output(
            ["/usr/sbin/sysctl", "-n", name], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def runtime_inventory() -> dict[str, Any]:
    inventory: dict[str, Any] = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "hardware": {
            "cpu": sysctl_value("machdep.cpu.brand_string") or platform.processor(),
            "model": sysctl_value("hw.model"),
            "logical_cores": sysctl_value("hw.logicalcpu"),
            "memory_bytes": sysctl_value("hw.memsize"),
        },
        "packages": package_versions(
            ("torch", "transformers", "tokenizers", "safetensors", "accelerate")
        ),
        "model_loaded": False,
        "precision": None,
        "context_window_configuration": None,
    }
    try:
        import torch

        inventory["hardware_backends"] = {
            "mps_available": bool(torch.backends.mps.is_available()),
            "cuda_available": bool(torch.cuda.is_available()),
            "cuda_device_count": int(torch.cuda.device_count()),
        }
    except ImportError:
        inventory["hardware_backends"] = None
    return inventory


def base_log_record(run_id: str, condition: str) -> dict[str, Any]:
    """Return the required common schema for every JSONL record."""

    return {
        "run_id": run_id,
        "synthetic_only": True,
        "condition": condition,
        "exact_request": None,
        "raw_response": None,
        "parsed_response": None,
        "validity_flags": [],
        "token_counts": {
            "document": None,
            "input_with_chat_template": None,
            "reserved_output": None,
            "generated": None,
            "remaining_capacity": None,
        },
        "generation_settings": None,
        "finish_information": {
            "status": "not_run",
            "finish_reason": None,
            "reached_output_limit": None,
        },
    }


def build_audit_records() -> list[dict[str, Any]]:
    run_id = datetime.now(ZoneInfo("America/Los_Angeles")).isoformat(timespec="seconds")
    fixtures = load_and_verify_fixtures()
    independence = verify_independent_construction()
    records: list[dict[str, Any]] = []

    metadata = base_log_record(run_id, "environment_and_protocol_audit")
    metadata.update(
        {
            "status": "BLOCKED",
            "protocol_sources": {
                "transformer_protocol": {
                    "path": str(PROTOCOL_PATH.relative_to(ROOT)),
                    "sha256": sha256_file(PROTOCOL_PATH),
                },
                "project_plan": {
                    "path": str(PROJECT_PLAN_PATH.relative_to(ROOT)),
                    "sha256": sha256_file(PROJECT_PLAN_PATH),
                },
            },
            "specified_model_identifier": EXPECTED_MODEL_ID,
            "specified_document_budgets": list(EXPECTED_DOCUMENT_BUDGETS),
            "resolved_model_revision": None,
            "resolved_tokenizer_identifier": None,
            "resolved_tokenizer_revision": None,
            "runtime": runtime_inventory(),
            "fixtures": fixtures,
            "validity_flags": ["protocol_not_frozen"],
            "blockers": list(BLOCKED_PROTOCOL_FIELDS),
            "finish_information": {
                "status": "not_run",
                "finish_reason": "protocol_not_frozen",
                "reached_output_limit": None,
            },
        }
    )
    records.append(metadata)

    request_record = base_log_record(run_id, "fresh_request_construction")
    request_record.update(
        {
            "status": "PASS_PREPARED_ONLY",
            "exact_request": {
                "first": independence["first_messages"],
                "second": independence["second_messages"],
            },
            "parsed_response": independence["inspection"],
            "validity_flags": [] if independence["independent"] else ["history_reuse"],
            "scope_note": independence["scope"],
        }
    )
    records.append(request_record)

    recognition_cases = (
        "YES",
        " no ",
        "UnKnOwN",
        "Yes.",
        "Yes, because I saw it.",
        "YES NO",
        "",
        "perhaps",
    )
    for index, raw in enumerate(recognition_cases, start=1):
        parsed = parse_recognition_diagnostic(raw)
        record = base_log_record(run_id, f"recognition_parser_case_{index}")
        record.update(
            {
                "status": "PASS_DIAGNOSTIC_ONLY",
                "raw_response": raw,
                "parsed_response": parsed.parsed_response,
                "validity_flags": list(parsed.validity_flags),
                "parser_valid_under_smoke_policy": parsed.is_valid_under_smoke_policy,
                "parser_policy_status": parsed.policy_status,
            }
        )
        records.append(record)

    recall_cases = (
        "copper, fern, lantern",
        " copper, fern , lantern ",
        "copper, fern, fern",
        "copper,,lantern,",
        "- copper\n- fern\n- lantern",
        "Words: copper, fern, lantern",
        "copper, fern, moun-",
        "",
    )
    for index, raw in enumerate(recall_cases, start=1):
        parsed = parse_recall_diagnostic(raw)
        record = base_log_record(run_id, f"recall_parser_case_{index}")
        record.update(
            {
                "status": "PASS_DIAGNOSTIC_ONLY",
                "raw_response": raw,
                "parsed_response": {
                    "raw_items": list(parsed.raw_items),
                    "parsed_words": list(parsed.parsed_words),
                },
                "validity_flags": list(parsed.validity_flags),
                "format_conforms_to_smoke_policy": parsed.conforms_to_smoke_format,
                "protocol_validity": parsed.protocol_validity,
                "parser_policy_status": parsed.policy_status,
            }
        )
        records.append(record)

    for budget in EXPECTED_DOCUMENT_BUDGETS:
        record = base_log_record(run_id, f"capacity_{budget}_document_tokens")
        record.update(
            {
                "status": "BLOCKED_NOT_RUN",
                "validity_flags": ["protocol_not_frozen", "tokenizer_not_loaded"],
                "finish_information": {
                    "status": "not_run",
                    "finish_reason": "missing tokenizer revision, prompts, output reserve, and context limit",
                    "reached_output_limit": None,
                },
            }
        )
        records.append(record)
    return records


def write_jsonl(records: Sequence[Mapping[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, sort_keys=True) + "\n")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--log",
        type=Path,
        default=DEFAULT_LOG_PATH,
        help="JSONL audit destination (default: output/qwen_smoke/smoke_log.jsonl)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    records = build_audit_records()
    write_jsonl(records, args.log)
    print(f"Wrote {len(records)} synthetic smoke-audit records to {args.log}")
    print("BLOCKED: the exact Qwen protocol is not frozen; no model was loaded or called.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
