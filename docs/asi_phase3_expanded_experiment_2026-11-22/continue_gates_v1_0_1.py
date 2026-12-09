#!/usr/bin/env python3
"""Continue exactly the three undispatched gates after explicit authorization."""
import argparse
import json
import os
from pathlib import Path
import re

from collector_v1 import Blocked, POLICY, collect, durable_file, gate_inputs, send, sha
from prepare_gates_v1_0_1 import AMENDMENT_SHA, assess, prepare


def classify_response(slot, status, raw, error, headers, gate):
    if not gate:
        raise Blocked("This continuation cannot dispatch target trials")
    try:
        body = json.loads(raw)
        choice, = body["choices"]
        info = dict(model=body["model"], usage=body["usage"], finish_reason=choice["finish_reason"])
        finish = dict(http_status=status, transport=error, headers=headers, **info)
        diagnostics = assess(slot, raw, finish)
    except (ValueError, TypeError, KeyError, AttributeError):
        return "halt", "technical_gate_failed", {}
    return "terminal", "technical_gate_pass", dict(**info, diagnostics=diagnostics)


def run_remaining(slots, payloads, archive, transport, **clock):
    if [slot["call_id"] for slot in slots] != [
            "gate-128000-studied_word", "gate-512000-recall", "gate-512000-studied_word"]:
        raise Blocked("Unexpected continuation slots")
    if (sum(slot["prompt_tokens"] for slot in slots),
            sum(slot["max_output_tokens"] for slot in slots)) != (1152409, 272):
        raise Blocked("Continuation budget mismatch")
    collect(slots, payloads, archive, transport, gate=True,
            classify_response=classify_response, **clock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("materials", type=Path)
    parser.add_argument("original_archive", type=Path)
    parser.add_argument("new_archive", type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    args = parser.parse_args()
    if args.new_archive.resolve() == args.original_archive.resolve():
        raise Blocked("Use a separate protected archive for the continuation")
    auth_bytes = args.authorization.read_bytes()
    auth = json.loads(auth_bytes)
    if (auth.get("amendment_sha256") != AMENDMENT_SHA
            or auth.get("authorized_calls") != 3
            or any(not isinstance(auth.get(field), str) or not auth[field].strip()
                   for field in ("account_permission", "explicit_live_authorization"))):
        raise Blocked("Exact-amendment account permission and live authorization for three gates required")
    spacing = auth.get("minimum_start_spacing_seconds", POLICY["minimum_start_spacing_seconds"])
    if type(spacing) not in (int, float) or not 0 < spacing < float("inf"):
        raise Blocked("Invalid request spacing")
    assessment = prepare(args.materials, args.original_archive)
    slots, payloads = gate_inputs(args.materials)
    key = os.environ.get("NVIDIA_API_KEY", "")
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Load the authorized NVIDIA key through the environment")
    os.umask(0o077)
    args.new_archive.mkdir(mode=0o700, exist_ok=False)
    binding = dict(historical_assessment=assessment, authorization_sha256=sha(auth_bytes))
    durable_file(args.new_archive / "authorization.json", auth_bytes)
    durable_file(args.new_archive / "continuation_binding.json", json.dumps(binding, indent=2).encode())
    try:
        run_remaining(slots[1:], payloads, args.new_archive, lambda payload: send(payload, key), spacing=spacing)
    finally:
        journal = args.new_archive / "attempts.jsonl"
        if journal.is_file():
            events = [json.loads(line) for line in journal.read_text().splitlines()]
            receipt = dict(
                amendment_sha256=AMENDMENT_SHA,
                journal_sha256=sha(journal.read_bytes()),
                historical_verdict="FAILED",
                target_attempts=0,
                remaining_gates=[dict(call_id=slot["call_id"], events=[
                    event for event in events if event["call_id"] == slot["call_id"]]) for slot in slots[1:]],
            )
            durable_file(args.new_archive / "validation_receipt.json", json.dumps(receipt, indent=2).encode())
    print("All three remaining technical gates passed.")


if __name__ == "__main__":
    main()
