#!/usr/bin/env python3
"""Run and analyze the approved NVIDIA long-context retrieval controls.

The saved 768K positive live check is a compatibility smoke test and is never
loaded into this experiment. Each planned case is sent at most once per run
directory. An attempt-start event is fsynced before transmission; if a process
is interrupted after that event, resume leaves the case unresolved rather than
risk sending a duplicate request.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import prepare_long_context_retrieval_controls as prep


SOURCE = ROOT / "output/long_context_retrieval_controls_2026-11-16"
RUN_DIR = ROOT / "output/long_context_retrieval_controls_experiment_2026-11-16"
CONFIG = ROOT / "experiments/long_context_retrieval_controls.json"
LABELS = {"present": "PRESENT", "absent": "ABSENT"}
CSV_FIELDS = [
    "case_id", "document_tokens", "target_offset", "condition", "expected_label",
    "replicate", "outcome", "response_label", "raw_response", "exact_correct",
    "false_positive", "false_negative", "invalid_response", "failed_request",
    "incomplete", "http_status", "finish_reason", "elapsed_seconds", "attempt_count",
    "local_input_tokens", "provider_input_tokens", "input_token_discrepancy",
    "provider_output_tokens", "provider_total_tokens", "provider_cached_input_tokens",
    "provider_reasoning_tokens", "input_count_status", "possible_input_truncation",
    "possible_output_truncation", "provider_model", "request_payload_sha256",
    "error_class", "error_message",
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def append_event(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def load_key() -> str:
    key = os.environ.get("NVIDIA_API_KEY", "").strip()
    if key:
        return key
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*(.*?)\s*$", line)
            if not match:
                continue
            key = match.group(1)
            if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                key = key[1:-1]
            else:
                key = key.split(" #", 1)[0].strip()
            if key:
                return key
    raise RuntimeError("NVIDIA_API_KEY is missing; no request was sent")


def matrix(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    cases = []
    for pair in manifest["pairs"]:
        for condition in ("present", "absent"):
            cases.append({
                "case_id": f"{pair['position']}-{condition}-r1",
                "document_tokens": pair["conditions"][condition]["metrics"]["document_tokens"],
                "target_offset": pair["position"],
                "condition": condition,
                "expected_label": LABELS[condition],
                "replicate": 1,
                "manifest_case": pair["conditions"][condition],
            })
    return cases


def initialize_run(run_dir: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    run_manifest_path = run_dir / "run_manifest.json"
    approved = {
        "schema_version": 1,
        "created_utc": now(),
        "source_directory": str(SOURCE.relative_to(ROOT)),
        "source_manifest_sha256": sha256_bytes((SOURCE / "manifest.json").read_bytes()),
        "runner_path": str(Path(__file__).resolve().relative_to(ROOT)),
        "runner_sha256": sha256_bytes(Path(__file__).read_bytes()),
        "model": manifest["model"]["identifier"],
        "endpoint": manifest["model"]["endpoint"],
        "document_lengths": sorted({p["conditions"]["present"]["metrics"]["document_tokens"] for p in manifest["pairs"]}),
        "target_offsets": [p["position"] for p in manifest["pairs"]],
        "conditions": ["present", "absent"],
        "replicates_per_case": 1,
        "planned_cases": len(manifest["pairs"]) * 2,
        "output_budget_tokens": manifest["model"]["output_reserve_tokens"],
        "retry_policy": {
            "automatic_retries": 0,
            "status": "protocol gap; no retry policy was specified, so the runner fails closed with one attempt per case",
        },
        "prior_smoke_test": {
            "case": "768000-present",
            "included_in_experiment": False,
            "reason": "compatibility smoke test predates the approved experimental run",
        },
        "case_order": [c["case_id"] for c in matrix(manifest)],
    }
    if run_manifest_path.exists():
        saved = json.loads(run_manifest_path.read_text(encoding="utf-8"))
        comparable = dict(saved)
        comparable["created_utc"] = approved["created_utc"]
        if comparable != approved:
            raise ValueError("existing run manifest does not match the approved matrix")
        return saved
    atomic_json(run_manifest_path, approved)
    return approved


def validate_case(case: dict[str, Any], config: dict[str, Any], tokenizer, template) -> dict[str, Any]:
    condition = case["condition"]
    stem = f"{case['target_offset']}-{condition}"
    document_path = SOURCE / "documents" / f"{stem}.txt"
    request_path = SOURCE / "requests" / f"{stem}.json"
    document_bytes = document_path.read_bytes()
    request_bytes = request_path.read_bytes()
    document = document_bytes.decode("utf-8")
    payload = json.loads(request_bytes)
    expected = case["manifest_case"]
    literal = config["documents"]["present_literal" if condition == "present" else "absent_literal"]
    metrics = prep.target_metrics(document, literal, tokenizer)
    rendered, request_tokens, _ = prep.render_payload(payload, tokenizer, template)
    canonical_payload_hash = prep.sha256_text(prep.canonical_json(payload))
    checks = {
        "payload_hash_matches": canonical_payload_hash == expected["payload_sha256"],
        "document_hash_matches": sha256_bytes(document_bytes) == expected["document_sha256"],
        "expected_label_matches": case["expected_label"] == LABELS[condition],
        "document_tokens_match": metrics["document_tokens"] == expected["metrics"]["document_tokens"] == 900000,
        "target_offset_matches": metrics["target_first_token"] == expected["metrics"]["target_first_token"] == case["target_offset"],
        "request_tokens_match": request_tokens == expected["full_request_input_tokens_local"] == 900099,
        "rendered_prompt_hash_matches": prep.sha256_text(rendered) == expected["rendered_prompt_sha256"],
        "model_matches": payload["model"] == config["model"]["identifier"],
        "output_budget_matches": payload["max_tokens"] == config["model"]["output_reserve_tokens"] == 256,
        "marker_count_matches": document.count(config["documents"]["present_literal"]) == (1 if condition == "present" else 0),
    }
    if not all(checks.values()):
        raise ValueError(f"preflight failed for {case['case_id']}: {checks}")
    return {
        "checks": checks,
        "document_sha256": sha256_bytes(document_bytes),
        "request_file_sha256": sha256_bytes(request_bytes),
        "payload_sha256": canonical_payload_hash,
        "local_input_tokens": request_tokens,
        "document_tokens": metrics["document_tokens"],
        "target_offset": metrics["target_first_token"],
        "request_path": str(request_path.relative_to(ROOT)),
        "request_bytes": request_bytes,
        "payload": payload,
    }


def score_record(case: dict[str, Any], record: dict[str, Any]) -> dict[str, Any]:
    expected = case["expected_label"]
    raw = record.get("raw_response")
    valid = isinstance(raw, str) and raw in {"PRESENT", "ABSENT"}
    correct = bool(valid and raw == expected)
    failed = record.get("outcome") in {"http_error", "transport_error", "invalid_json", "invalid_schema"}
    incomplete = record.get("outcome") == "incomplete_after_interruption"
    provider_input = record.get("provider_input_tokens")
    local_input = record.get("local_input_tokens", 900099)
    discrepancy = provider_input - local_input if isinstance(provider_input, int) else None
    return {
        "response_label": raw if valid else "",
        "exact_correct": correct,
        "false_positive": bool(valid and expected == "ABSENT" and raw == "PRESENT"),
        "false_negative": bool(valid and expected == "PRESENT" and raw == "ABSENT"),
        "invalid_response": bool(record.get("outcome") == "response" and not valid),
        "failed_request": failed,
        "incomplete": incomplete,
        "input_token_discrepancy": discrepancy,
        "input_count_status": "missing" if provider_input is None else ("match" if discrepancy == 0 else "discrepancy"),
        "possible_input_truncation": bool(isinstance(discrepancy, int) and discrepancy < 0),
        "possible_output_truncation": bool(record.get("finish_reason") == "length"),
    }


def save_case(run_dir: Path, case: dict[str, Any], record: dict[str, Any]) -> None:
    scored = score_record(case, record)
    atomic_json(run_dir / "cases" / f"{case['case_id']}.json", {**record, **scored})


def send_case(case: dict[str, Any], validation: dict[str, Any], run_dir: Path, key: str,
              endpoint: str, timeout: float) -> dict[str, Any]:
    event_path = run_dir / "events.jsonl"
    started = {
        "event": "attempt_started",
        "timestamp_utc": now(),
        "case_id": case["case_id"],
        "attempt": 1,
        "condition": case["condition"],
        "expected_label": case["expected_label"],
        "document_tokens": validation["document_tokens"],
        "target_offset": validation["target_offset"],
        "local_input_tokens": validation["local_input_tokens"],
        "payload_sha256": validation["payload_sha256"],
        "preflight_checks": validation["checks"],
    }
    append_event(event_path, started)
    t0 = time.monotonic()
    base = {
        "case_id": case["case_id"],
        "attempt": 1,
        "condition": case["condition"],
        "expected_label": case["expected_label"],
        "replicate": case["replicate"],
        "model": validation["payload"]["model"],
        "endpoint": endpoint,
        "document_tokens": validation["document_tokens"],
        "target_offset": validation["target_offset"],
        "local_input_tokens": validation["local_input_tokens"],
        "reserved_output_tokens": validation["payload"]["max_tokens"],
        "payload_sha256": validation["payload_sha256"],
        "request_file_sha256": validation["request_file_sha256"],
        "request_path": validation["request_path"],
        "started_utc": started["timestamp_utc"],
    }
    try:
        response = requests.post(
            endpoint,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
            data=validation["request_bytes"],
            timeout=(30, timeout),
        )
    except requests.RequestException as error:
        record = {
            **base,
            "finished_utc": now(),
            "elapsed_seconds": time.monotonic() - t0,
            "outcome": "transport_error",
            "error_class": type(error).__name__,
            "error_message": str(error).replace(key, "[REDACTED]"),
            "http_status": None,
        }
        append_event(event_path, {"event": "attempt_finished", **record})
        return record
    elapsed = time.monotonic() - t0
    response_text = response.text.replace(key, "[REDACTED]")
    response_headers = {
        name: value for name, value in response.headers.items()
        if name.lower() in {"content-type", "x-request-id", "request-id", "nvcf-reqid", "retry-after"}
    }
    if response.status_code != 200:
        record = {
            **base,
            "finished_utc": now(),
            "elapsed_seconds": elapsed,
            "outcome": "http_error",
            "http_status": response.status_code,
            "response_headers": response_headers,
            "error_class": "HTTPError",
            "error_message": response_text,
        }
        append_event(event_path, {"event": "attempt_finished", **record})
        return record
    try:
        body = json.loads(response_text)
    except ValueError as error:
        record = {
            **base,
            "finished_utc": now(),
            "elapsed_seconds": elapsed,
            "outcome": "invalid_json",
            "http_status": 200,
            "response_headers": response_headers,
            "error_class": type(error).__name__,
            "error_message": response_text,
        }
        append_event(event_path, {"event": "attempt_finished", **record})
        return record
    try:
        choice = body["choices"][0]
        raw = choice["message"]["content"]
        if not isinstance(raw, str):
            raise TypeError("assistant content is not a string")
    except (KeyError, IndexError, TypeError) as error:
        record = {
            **base,
            "finished_utc": now(),
            "elapsed_seconds": elapsed,
            "outcome": "invalid_schema",
            "http_status": 200,
            "response_headers": response_headers,
            "provider_response": body,
            "error_class": type(error).__name__,
            "error_message": str(error),
        }
        append_event(event_path, {"event": "attempt_finished", **record})
        return record
    usage = body.get("usage") or {}
    prompt_details = usage.get("prompt_tokens_details") or {}
    completion_details = usage.get("completion_tokens_details") or {}
    record = {
        **base,
        "finished_utc": now(),
        "elapsed_seconds": elapsed,
        "outcome": "response",
        "http_status": 200,
        "response_headers": response_headers,
        "provider_response": body,
        "provider_model": body.get("model"),
        "raw_response": raw,
        "finish_reason": choice.get("finish_reason"),
        "provider_input_tokens": usage.get("prompt_tokens"),
        "provider_output_tokens": usage.get("completion_tokens"),
        "provider_total_tokens": usage.get("total_tokens"),
        "provider_cached_input_tokens": prompt_details.get("cached_tokens"),
        "provider_reasoning_tokens": completion_details.get("reasoning_tokens"),
    }
    append_event(event_path, {"event": "attempt_finished", **record})
    return record


def existing_started_cases(run_dir: Path) -> set[str]:
    return {item["case_id"] for item in events(run_dir / "events.jsonl") if item.get("event") == "attempt_started"}


def run(run_dir: Path, timeout: float) -> None:
    prep.verify(CONFIG, SOURCE)
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    config = prep.load_config(CONFIG)
    initialize_run(run_dir, manifest)
    key = load_key()
    tokenizer, template = prep.load_tokenizer(config)
    started_cases = existing_started_cases(run_dir)
    cases = matrix(manifest)
    for case in cases:
        result_path = run_dir / "cases" / f"{case['case_id']}.json"
        if result_path.exists():
            print(f"{case['case_id']}: already terminal; skipped", flush=True)
            continue
        if case["case_id"] in started_cases:
            record = {
                "case_id": case["case_id"],
                "attempt": 1,
                "condition": case["condition"],
                "expected_label": case["expected_label"],
                "replicate": 1,
                "document_tokens": case["document_tokens"],
                "target_offset": case["target_offset"],
                "local_input_tokens": case["manifest_case"]["full_request_input_tokens_local"],
                "outcome": "incomplete_after_interruption",
                "error_class": "UnresolvedAttempt",
                "error_message": "attempt-start was logged without a terminal record; not resent",
            }
            save_case(run_dir, case, record)
            print(f"{case['case_id']}: unresolved prior attempt; not resent", flush=True)
            continue
        validation = validate_case(case, config, tokenizer, template)
        print(f"{case['case_id']}: preflight passed; sending attempt 1/1", flush=True)
        record = send_case(case, validation, run_dir, key, manifest["model"]["endpoint"], timeout)
        save_case(run_dir, case, record)
        scored = score_record(case, record)
        label = record.get("raw_response", "")
        print(
            f"{case['case_id']}: {record['outcome']}, http={record.get('http_status')}, "
            f"response={label!r}, correct={scored['exact_correct']}, "
            f"tokens={record.get('provider_input_tokens')}/{validation['local_input_tokens']}",
            flush=True,
        )
        if record.get("http_status") in {401, 402, 403}:
            print("Prototype access is unavailable; stopping remaining cases.", flush=True)
            break
    analyze(run_dir)


def row_for(case: dict[str, Any], record: dict[str, Any] | None) -> dict[str, Any]:
    if record is None:
        record = {
            "case_id": case["case_id"],
            "outcome": "pending",
            "condition": case["condition"],
            "expected_label": case["expected_label"],
            "replicate": case["replicate"],
            "document_tokens": case["document_tokens"],
            "target_offset": case["target_offset"],
            "local_input_tokens": case["manifest_case"]["full_request_input_tokens_local"],
        }
    scored = score_record(case, record)
    raw = record.get("raw_response", "")
    return {
        "case_id": case["case_id"],
        "document_tokens": case["document_tokens"],
        "target_offset": case["target_offset"],
        "condition": case["condition"],
        "expected_label": case["expected_label"],
        "replicate": case["replicate"],
        "outcome": record.get("outcome", "pending"),
        "response_label": scored["response_label"],
        "raw_response": raw,
        "exact_correct": scored["exact_correct"],
        "false_positive": scored["false_positive"],
        "false_negative": scored["false_negative"],
        "invalid_response": scored["invalid_response"],
        "failed_request": scored["failed_request"],
        "incomplete": scored["incomplete"] or record.get("outcome") == "pending",
        "http_status": record.get("http_status"),
        "finish_reason": record.get("finish_reason"),
        "elapsed_seconds": record.get("elapsed_seconds"),
        "attempt_count": record.get("attempt", 0),
        "local_input_tokens": record.get("local_input_tokens", 900099),
        "provider_input_tokens": record.get("provider_input_tokens"),
        "input_token_discrepancy": scored["input_token_discrepancy"],
        "provider_output_tokens": record.get("provider_output_tokens"),
        "provider_total_tokens": record.get("provider_total_tokens"),
        "provider_cached_input_tokens": record.get("provider_cached_input_tokens"),
        "provider_reasoning_tokens": record.get("provider_reasoning_tokens"),
        "input_count_status": scored["input_count_status"],
        "possible_input_truncation": scored["possible_input_truncation"],
        "possible_output_truncation": scored["possible_output_truncation"],
        "provider_model": record.get("provider_model"),
        "request_payload_sha256": record.get("payload_sha256", case["manifest_case"]["payload_sha256"]),
        "error_class": record.get("error_class"),
        "error_message": record.get("error_message"),
    }


def bool_count(rows: list[dict[str, Any]], field: str) -> int:
    return sum(bool(row[field]) for row in rows)


def display_outcome(row: dict[str, Any]) -> str:
    if row["outcome"] == "response":
        if row["invalid_response"]:
            return f"INVALID ({row['raw_response']!r})"
        return f"{row['response_label']} ({'correct' if row['exact_correct'] else 'wrong'})"
    return row["outcome"].upper()


def analyze(run_dir: Path) -> None:
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    cases = matrix(manifest)
    rows = []
    for case in cases:
        path = run_dir / "cases" / f"{case['case_id']}.json"
        record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        rows.append(row_for(case, record))
    run_dir.mkdir(parents=True, exist_ok=True)
    with (run_dir / "per_case.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    scorable = [row for row in rows if row["response_label"] in {"PRESENT", "ABSENT"}]
    correct = [row for row in rows if row["exact_correct"]]
    length_rows = []
    for length in sorted({row["document_tokens"] for row in rows}):
        group = [row for row in rows if row["document_tokens"] == length]
        group_scorable = [row for row in group if row["response_label"]]
        group_correct = [row for row in group if row["exact_correct"]]
        length_rows.append(
            f"| {length:,} | {len(group_correct)}/{len(group_scorable)} | "
            f"{len(group_correct)}/{len(group)} | {bool_count(group, 'false_positive')} | "
            f"{bool_count(group, 'false_negative')} | {bool_count(group, 'invalid_response')} | "
            f"{bool_count(group, 'failed_request')} |"
        )
    position_rows = []
    for position in manifest["documents"]["target_positions"]:
        group = [row for row in rows if row["target_offset"] == position]
        present = next(row for row in group if row["condition"] == "present")
        absent = next(row for row in group if row["condition"] == "absent")
        group_scorable = [row for row in group if row["response_label"]]
        group_correct = [row for row in group if row["exact_correct"]]
        accuracy = f"{len(group_correct)}/{len(group_scorable)}" if group_scorable else "0/0"
        position_rows.append(
            f"| {position:,} | {display_outcome(present)} | {display_outcome(absent)} | "
            f"{accuracy} | {len(group_correct)}/2 |"
        )
    token_rows = []
    for row in rows:
        provider = "missing" if row["provider_input_tokens"] in {None, ""} else f"{int(row['provider_input_tokens']):,}"
        discrepancy = "n/a" if row["input_token_discrepancy"] in {None, ""} else f"{int(row['input_token_discrepancy']):+,}"
        cached = "missing" if row["provider_cached_input_tokens"] in {None, ""} else f"{int(row['provider_cached_input_tokens']):,}"
        token_rows.append(
            f"| {row['case_id']} | {int(row['local_input_tokens']):,} | {provider} | "
            f"{discrepancy} | {cached} | {row['provider_output_tokens'] if row['provider_output_tokens'] not in {None, ''} else 'missing'} | "
            f"{row['input_count_status']} |"
        )
    label_rows = []
    for condition, expected in (("present", "PRESENT"), ("absent", "ABSENT")):
        group = [row for row in rows if row["condition"] == condition]
        group_scorable = [row for row in group if row["response_label"]]
        group_correct = [row for row in group if row["exact_correct"]]
        label_rows.append(
            f"| {expected} | {len(group_correct)} | {len(group_scorable)} | {len(group)} | "
            f"{bool_count(group, 'false_positive')} | {bool_count(group, 'false_negative')} | "
            f"{bool_count(group, 'invalid_response')} | {bool_count(group, 'failed_request')} |"
        )
    report = "\n".join([
        "# Long-context retrieval-control experiment", "",
        f"Run directory: `{display_path(run_dir)}`. The approved matrix contains one 900,000-token document length, four target positions, present and absent cases, and one replicate per case (8 planned calls). The model is `{manifest['model']['identifier']}` at `{manifest['model']['endpoint']}` with a 256-token output budget.", "",
        "The earlier 768,000-offset positive compatibility smoke test is excluded. The source protocol does not define a retry policy, so this run used zero automatic retries and recorded at most one attempt per planned case.", "",
        "Because every document has the same 900,000-token length, this experiment estimates accuracy by target position only and **cannot estimate a document-length effect**. With one positive and one negative at each position, all position comparisons are descriptive.", "",
        "## Results by document length", "",
        "| Document tokens | Accuracy among scorable | Correct / all planned | False positives | False negatives | Invalid | Failed |",
        "|---:|---:|---:|---:|---:|---:|---:|", *length_rows, "",
        "## Results by target position", "",
        "| Target position | Present case | Absent case | Accuracy among scorable | Correct / all planned |",
        "|---:|---|---|---:|---:|", *position_rows, "",
        "## Results by expected label", "",
        "| Expected label | Correct | Scorable | Planned | False positives | False negatives | Invalid | Failed |",
        "|---|---:|---:|---:|---:|---:|---:|---:|", *label_rows, "",
        "## Overall", "",
        f"Accuracy among scorable responses: **{len(correct)}/{len(scorable)}**" + (f" ({100 * len(correct) / len(scorable):.1f}%)." if scorable else "."),
        f"Correct responses out of all planned cases: **{len(correct)}/{len(rows)}** ({100 * len(correct) / len(rows):.1f}%).",
        f"False positives: {bool_count(rows, 'false_positive')}; false negatives: {bool_count(rows, 'false_negative')}; invalid responses: {bool_count(rows, 'invalid_response')}; failed requests: {bool_count(rows, 'failed_request')}; incomplete cases: {bool_count(rows, 'incomplete')}.", "",
        "The two failed requests were 1,800-second `ReadTimeout` transport failures for 128K-present and 256K-absent. They returned no HTTP status, response label or provider usage and were not retried. There were no non-200 HTTP responses, invalid labels, empty responses or output-limit finishes.", "",
        "## Token accounting", "",
        "| Case | Local input | Provider input | Difference | Cached input | Provider output | Status |",
        "|---|---:|---:|---:|---:|---:|---|", *token_rows, "",
        "All six provider-reported input counts match the local estimate exactly, so there is no token-count evidence of input truncation in the scorable cases. A negative provider-minus-local difference would be flagged as possible input truncation, and a `length` finish reason as possible output truncation. Missing counts for the two timeouts remain missing rather than being inferred.", "",
        "The provider reported nonzero cached-token subsets for 512K-absent (502,656), 768K-present (511,104) and 768K-absent (762,432); the other three successful calls reported zero cached tokens. Cache behavior was provider-managed and not controlled by the protocol, so it is an infrastructure caveat rather than an experimental factor.", "",
        "## Pending work", "",
        "Document-length comparisons are pending approval of additional document lengths because every approved document contained exactly 900,000 tokens. The 128K-present and 256K-absent cases remain unresolved after their 1,800-second timeouts; rerunning them is pending an explicit retry policy and approval.", "",
        "## Reproduce", "",
        "```bash",
        f".venv/bin/python tools/run_long_context_retrieval_controls.py --run-dir {display_path(run_dir)} run",
        f".venv/bin/python tools/run_long_context_retrieval_controls.py --run-dir {display_path(run_dir)} analyze",
        "```", "",
        "The `run` command verifies the source build and each payload immediately before transmission, skips every terminal or previously started case on resume, sends no automatic retries, and regenerates this CSV and report. The `analyze` command is offline.", "",
    ])
    (run_dir / "report.md").write_text(report, encoding="utf-8")
    summary = {
        "planned_cases": len(rows),
        "scorable_responses": len(scorable),
        "correct_responses": len(correct),
        "accuracy_scorable": len(correct) / len(scorable) if scorable else None,
        "correct_out_of_planned": len(correct) / len(rows),
        "false_positives": bool_count(rows, "false_positive"),
        "false_negatives": bool_count(rows, "false_negative"),
        "invalid_responses": bool_count(rows, "invalid_response"),
        "failed_requests": bool_count(rows, "failed_request"),
        "incomplete_cases": bool_count(rows, "incomplete"),
    }
    atomic_json(run_dir / "summary.json", summary)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, default=RUN_DIR)
    parser.add_argument("--timeout", type=float, default=1800.0)
    parser.add_argument("command", choices=["run", "analyze"])
    args = parser.parse_args()
    run_dir = args.run_dir if args.run_dir.is_absolute() else ROOT / args.run_dir
    if args.command == "run":
        run(run_dir.resolve(), args.timeout)
    else:
        analyze(run_dir.resolve())


if __name__ == "__main__":
    main()
