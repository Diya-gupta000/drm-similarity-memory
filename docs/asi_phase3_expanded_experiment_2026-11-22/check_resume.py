#!/usr/bin/env python3
"""Reconcile the first protected target batch and emit the exact undispatched suffix."""
import argparse
import csv
import json
from pathlib import Path

from replay import independent
from collector_v1 import HERE, RELEASE, sha
from analyze import read_csv


def checkpoint(root, output):
    for line in (RELEASE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        if sha((RELEASE / name).read_bytes()) != expected:
            raise ValueError(f"Frozen release mismatch: {name}")
    trials = read_csv("trial_manifest.csv")
    if len(trials) != 288 or len({row["call_id"] for row in trials}) != 288:
        raise ValueError("Unexpected target roster")
    historical = root / "gate_receipts/v1-first-authorized-run"
    old = (historical / "validation_receipt.json").read_bytes()
    if (sha(old) != "943f4a9843bddd9f03f52b914a2dc3b633263c6455add84d8dfac06d5db4e1e9"
            or json.loads(old)["gates"][0]["status"] != "failed_exact_recall"):
        raise ValueError("Historical gate receipt mismatch")
    live = root / "gate_receipts/v1.0.1-authorized-continuation"
    gate = json.loads((live / "validation_receipt.json").read_bytes())
    gate_slots = gate["remaining_gates"]
    if (sha((live / "attempts.jsonl").read_bytes()) != gate["journal_sha256"]
            or len(gate_slots) != 3 or gate["historical_verdict"] != "FAILED"
            or any(len(row["events"]) != 2 or row["events"][1]["classification"] != "technical_gate_pass"
                   for row in gate_slots)):
        raise ValueError("Incomplete technical continuation")
    raw_root = root / "raw_responses"
    expected_dirs = {"initial-prefix-prepared", "v1-initial-four-authorized"}
    if {entry.name for entry in raw_root.iterdir()} != expected_dirs:
        raise ValueError("Additional target archive entries exist; reconcile them before preparing a suffix")
    raw = raw_root / "v1-initial-four-authorized"
    receipt = json.loads((raw / "validation_receipt.json").read_text())
    journal = (raw / "attempts.jsonl").read_bytes()
    events = [json.loads(line) for line in journal.splitlines()]
    if len(events) != 8 or len(receipt["trials"]) != 4 or sha(journal) != receipt["journal_sha256"]:
        raise ValueError("Initial ledger mismatch")
    stimulus = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    for index, row in enumerate(trials[:4]):
        start, finish = events[2 * index:2 * index + 2]
        accepted = receipt["trials"][index]
        if (start["event"], finish["event"], start["attempt"], finish["attempt"]) != ("start", "finish", 1, 1):
            raise ValueError("Initial attempt sequence mismatch")
        request = (raw / start["request"]).read_bytes()
        response = (raw / finish["response"]).read_bytes()
        if (not all(entry["call_id"] == row["call_id"] for entry in (start, finish, accepted))
                or not sha(request) == row["payload_sha256"] == start["payload_sha256"] == accepted["request_sha256"]
                or not sha(response) == finish["response_sha256"] == accepted["response_sha256"]
                or finish["disposition"] != "terminal" or not accepted["technical_pass"]):
            raise ValueError(f"Initial archive mismatch: {row['call_id']}")
        message, = json.loads(response)["choices"]
        score = independent(row, dict(attempted=True, integrity_ok=True, finish=message["finish_reason"],
                                      text=message["message"]["content"]), stimulus[row["list_id"]])
        if any(accepted["diagnostics"].get(k) != value for k, value in score.items()):
            raise ValueError(f"Independent score mismatch: {row['call_id']}")
    remaining = trials[4:]
    if [int(row["dispatch_index"]) for row in remaining] != list(range(5, 289)):
        raise ValueError("Unexpected suffix indices")
    with output.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(trials[0]))
        writer.writeheader()
        writer.writerows(remaining)
    return dict(completed=4, remaining=len(remaining), next_call=remaining[0]["call_id"],
                base_input_tokens=sum(int(row["prompt_tokens"]) for row in remaining),
                base_reserved_output_tokens=sum(int(row["max_output_tokens"]) for row in remaining),
                max_retry_input_tokens=sum(sorted((int(row["prompt_tokens"]) for row in remaining), reverse=True)[:12]),
                max_retry_output_tokens=sum(sorted((int(row["max_output_tokens"]) for row in remaining), reverse=True)[:12]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = HERE.parents[1] / "results/asi_nvidia_12_list_v1"
    print(json.dumps(checkpoint(root, args.output)))
