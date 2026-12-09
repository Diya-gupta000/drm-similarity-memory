#!/usr/bin/env python3
"""Resume the authorized target suffix without touching the initial four trials."""
import json
import os
from pathlib import Path
import re

from collector_v1 import CONFIG, HERE, RELEASE, Blocked, classify, collect, durable_file, send, sha
from analyze import items, read_csv

ROOT = HERE.parents[1]
RESULTS = ROOT / "results/asi_nvidia_12_list_v1"
ARCHIVE = RESULTS / "raw_responses/v1-authorized-suffix"


def validate_response(slot, status, raw, error, headers, gate):
    action, category, metadata = classify(slot, status, raw, error, headers, gate)
    usage = metadata.get("usage", {})
    if "total_tokens" in usage and usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]:
        return "halt", "usage_total_mismatch", metadata
    return action, category, metadata


def write_checkpoint(slots):
    journal = ARCHIVE / "attempts.jsonl"
    if not journal.exists():
        return
    data = journal.read_bytes()
    events = [json.loads(line) for line in data.splitlines()]
    statuses = {event["call_id"]: event for event in events}
    pending = []
    for row in slots:
        key = row["call_id"]
        last = statuses.get(key)
        if last and last.get("disposition") == "terminal":
            continue
        state = "undispatched" if last is None else (
            "uncertain_delivery" if last["event"] == "start" else last["classification"])
        pending.append({**row, "checkpoint_status": state})
    destination = ARCHIVE / f"checkpoint-{sha(data)}.json"
    if not destination.exists():
        durable_file(destination, json.dumps(dict(journal_sha256=sha(data),
            suffix_terminal=len(slots)-len(pending), remaining_slots=pending), indent=2).encode())


def main():
    for line in (RELEASE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if sha((RELEASE / name).read_bytes()) != digest:
            raise Blocked(f"Frozen release mismatch: {name}")
    prepared = RESULTS / "validation_logs/remaining-payloads"
    receipt = json.loads((prepared / "preparation_receipt.json").read_text())
    if receipt["manifest_sha256"] != sha((HERE / "remaining_target_trials.csv").read_bytes()):
        raise Blocked("Prepared manifest digest mismatch")
    initial = RESULTS / "raw_responses/v1-initial-four-authorized"
    initial_receipt = json.loads((initial / "validation_receipt.json").read_text())
    if sha((initial / "attempts.jsonl").read_bytes()) != initial_receipt["journal_sha256"]:
        raise Blocked("Initial attempt ledger mismatch")
    trials = read_csv("trial_manifest.csv")
    if (len(trials) != 288 or initial_receipt["technical_passes"] != 4
            or [x["call_id"] for x in initial_receipt["trials"]] != [x["call_id"] for x in trials[:4]]):
        raise Blocked("Initial prefix mismatch")
    slots = trials[4:]
    if [int(row["dispatch_index"]) for row in slots] != list(range(5, 289)):
        raise Blocked("Unexpected suffix")
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    requests = {}
    for slot in slots:
        key = slot["call_id"]
        requests[key] = (prepared / f"{key}.request").read_bytes()
        stimulus = stimuli[slot["list_id"]]
        slot.update(studied=items(stimulus), lure=stimulus["critical_lure"],
                    foil=stimulus["approved_unrelated_foil"])
    key = os.environ.get("NVIDIA_API_KEY", "")
    if not key:
        entry = re.search(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)", (ROOT / ".env").read_text())
        key = entry[1].strip().strip('"').strip("'") if entry else ""
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Configured NVIDIA credential unavailable")
    os.umask(0o077)
    ARCHIVE.mkdir(mode=0o700, exist_ok=True)
    auth = ARCHIVE / "authorization.json"
    content = dict(date="2026-11-22", first_index=5, last_index=288, release=CONFIG["version"],
                   prepared_manifest_sha256=receipt["manifest_sha256"], initial_journal_sha256=initial_receipt["journal_sha256"],
                   authorization="Phoebe Song explicitly authorized the remaining 284 frozen targets under existing billing, accepting unverified potential charges. No account changes; frozen retry policy.")
    if not auth.exists():
        durable_file(auth, json.dumps(content, indent=2).encode())
    elif json.loads(auth.read_text()) != content:
        raise Blocked("Continuation authorization mismatch")
    try:
        collect(slots, requests, ARCHIVE, lambda payload: send(payload, key),
                classify_response=validate_response)
    finally:
        write_checkpoint(slots)
    print("All remaining slots reached terminal states.")


if __name__ == "__main__":
    main()
