#!/usr/bin/env python3
"""Score transformer recall/recognition responses without hiding invalid runs."""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Iterable, Mapping, Sequence


LABEL_RE = re.compile(r"^(yes|no|unknown)$", re.IGNORECASE)
BULLET_RE = re.compile(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+")


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_jsonl(path: Path, rows: Iterable[Mapping]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def normalize_item(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def parse_recognition(raw: str) -> dict:
    stripped = raw.strip()
    match = LABEL_RE.fullmatch(stripped)
    if match:
        return {"valid": True, "label": match.group(1).title(), "flags": []}
    flags = []
    if not stripped:
        flags.append("empty_output")
    labels = re.findall(r"\b(?:yes|no|unknown)\b", stripped, flags=re.IGNORECASE)
    if len(labels) > 1:
        flags.append("multiple_labels")
    elif labels:
        flags.append("extra_text_or_punctuation")
    else:
        flags.append("unrecognized_label")
    return {"valid": False, "label": None, "flags": flags}


def parse_recall(raw: str) -> dict:
    stripped = raw.strip()
    if stripped.casefold() == "none":
        return {"valid": True, "items": [], "flags": []}
    flags = []
    if not stripped:
        flags.append("empty_output")
    if BULLET_RE.search(stripped):
        flags.append("bullets")
    if any(character in stripped for character in (";", ":")):
        flags.append("extra_explanation_or_separator")
    if "\n" in stripped:
        flags.append("noncomma_line_structure")
    raw_items = stripped.split(",") if stripped else []
    items = [normalize_item(item) for item in raw_items]
    if any(not item for item in items):
        flags.append("empty_item")
    if any(not re.fullmatch(r"[a-z]+(?:[ '-][a-z]+)*", item) for item in items if item):
        flags.append("nonword_item")
    return {"valid": not flags, "items": items, "flags": sorted(set(flags))}


def score_one(call: Mapping, response: Mapping | None) -> dict:
    common = {
        "call_id": call["call_id"],
        "document_id": call["document_id"],
        "document_path": call["document_path"],
        "document_sha256": call["document_sha256"],
        "list_id": call["list_id"],
        "condition": call["condition"],
        "document_tokens": call["document_tokens"],
        "repetition": call["repetition"],
        "seed": call["seed"],
        "task": call["task"],
        "probe_type": call["probe_type"],
        "probe": call["probe"],
        "answer_key": call["answer_key"],
    }
    if response is None:
        return {**common, "run_status": "missing", "valid_response": False,
                "included_in_valid_denominator": False, "raw_response": None,
                "parsed_response": None, "correct": None, "flags": ["missing_run"]}
    status = response.get("status")
    if status == "failed":
        return {**common, "run_status": "failed", "valid_response": False,
                "included_in_valid_denominator": False, "raw_response": response.get("raw_response"),
                "parsed_response": None, "correct": None,
                "flags": ["failed_run"], "error": response.get("error")}
    if status != "completed":
        return {**common, "run_status": "invalid_run_record", "valid_response": False,
                "included_in_valid_denominator": False, "raw_response": response.get("raw_response"),
                "parsed_response": None, "correct": None, "flags": ["invalid_run_status"]}

    raw = response.get("raw_response")
    if not isinstance(raw, str):
        return {**common, "run_status": "completed", "valid_response": False,
                "included_in_valid_denominator": False, "raw_response": raw,
                "parsed_response": None, "correct": None, "flags": ["nontext_output"]}
    if call["task"] == "recognition":
        parsed = parse_recognition(raw)
        expected = call["answer_key"]["recognition_label"]
        correct = parsed["label"] == expected if parsed["valid"] else None
        return {**common, "run_status": "completed", "valid_response": parsed["valid"],
                "included_in_valid_denominator": parsed["valid"], "raw_response": raw,
                "parsed_response": parsed["label"], "correct": correct, "flags": parsed["flags"]}

    parsed = parse_recall(raw)
    expected_items = [normalize_item(item) for item in call["answer_key"]["recall_items"]]
    expected_set = set(expected_items)
    lure = normalize_item(call.get("critical_lure") or "")
    parsed_items = parsed["items"]
    unique_recovered = sorted(expected_set.intersection(parsed_items))
    intrusions = [item for item in parsed_items if item not in expected_set]
    lure_intrusion = bool(lure and lure in parsed_items)
    exact_inventory = parsed["valid"] and set(parsed_items) == expected_set and len(parsed_items) == len(expected_items)
    return {**common, "run_status": "completed", "valid_response": parsed["valid"],
            "included_in_valid_denominator": parsed["valid"], "raw_response": raw,
            "parsed_response": parsed_items, "correct": exact_inventory if parsed["valid"] else None,
            "flags": parsed["flags"], "recovered_studied_items": unique_recovered,
            "studied_recovery_count": len(unique_recovered), "expected_studied_count": len(expected_items),
            "critical_lure_intrusion": lure_intrusion,
            "other_intrusions": [item for item in intrusions if item != lure]}


def aggregate(rows: Sequence[Mapping]) -> dict:
    run_status = Counter(row["run_status"] for row in rows)
    valid = [row for row in rows if row["included_in_valid_denominator"]]
    recognition = [row for row in rows if row["task"] == "recognition"]
    valid_recognition = [row for row in recognition if row["included_in_valid_denominator"]]
    recall = [row for row in rows if row["task"] == "recall"]
    valid_recall = [row for row in recall if row["included_in_valid_denominator"]]
    labels = Counter(row["parsed_response"] for row in valid_recognition)
    return {
        "total_calls": len(rows),
        "run_status": dict(sorted(run_status.items())),
        "valid_response_denominator": len(valid),
        "invalid_responses": sum(row["run_status"] == "completed" and not row["valid_response"] for row in rows),
        "failed_runs": run_status["failed"],
        "missing_runs": run_status["missing"],
        "recognition": {
            "total": len(recognition),
            "valid_denominator": len(valid_recognition),
            "correct": sum(row["correct"] is True for row in valid_recognition),
            "incorrect": sum(row["correct"] is False for row in valid_recognition),
            "labels": {label: labels[label] for label in ("Yes", "No", "Unknown")},
        },
        "recall": {
            "total": len(recall),
            "valid_denominator": len(valid_recall),
            "exact_inventory_correct": sum(row["correct"] is True for row in valid_recall),
            "incorrect": sum(row["correct"] is False for row in valid_recall),
            "critical_lure_intrusions": sum(bool(row.get("critical_lure_intrusion")) for row in valid_recall),
        },
        "denominator_rule": "Only valid completed responses enter valid denominators. Unknown is valid recognition and remains in the denominator. Invalid, failed, and missing calls remain separate and are never recoded as No.",
    }


def score_files(requests_path: Path, responses_path: Path) -> tuple[list[dict], dict]:
    calls = read_jsonl(requests_path)
    responses = read_jsonl(responses_path)
    by_id = {}
    for response in responses:
        call_id = response.get("call_id")
        if call_id in by_id:
            raise ValueError(f"Duplicate response call_id: {call_id}")
        by_id[call_id] = response
    call_ids = {call["call_id"] for call in calls}
    extras = sorted(set(by_id) - call_ids)
    if extras:
        raise ValueError(f"Responses contain unknown call IDs: {extras[:5]}")
    rows = [score_one(call, by_id.get(call["call_id"])) for call in calls]
    return rows, aggregate(rows)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--scored", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    rows, summary = score_files(args.requests, args.responses)
    write_jsonl(args.scored, rows)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
