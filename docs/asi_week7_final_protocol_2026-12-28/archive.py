#!/usr/bin/env python3
"""Project a closed append-only raw v1 attempt ledger into analysis receipts."""
import argparse
import hashlib
import json
from pathlib import Path

from analyze import RELEASE, read_csv


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_bound_file(root, relative, expected):
    file = (root / relative).resolve()
    if root not in file.parents:
        raise ValueError("Archive reference leaves the run directory")
    body = file.read_bytes()
    if sha(body) != expected:
        raise ValueError(f"Archive checksum mismatch: {relative}")
    return body


def check_reply(raw, status, trial, model):
    if status != 200:
        return False, None, None
    try:
        body = json.loads(raw)
        choice, = body["choices"]
        text, finish = choice["message"]["content"], choice["finish_reason"]
        good = (body["model"] == model and
                body["usage"]["prompt_tokens"] == int(trial["prompt_tokens"]) and
                isinstance(text, str) and finish in ("stop", "length"))
    except (KeyError, ValueError, TypeError, UnicodeError):
        return False, None, None
    return good, finish, text


def project(root):
    root = root.resolve()
    configuration = json.loads((RELEASE / "frozen_configuration.json").read_text())
    trials = read_csv("trial_manifest.csv")
    ordered = {row["call_id"]: row for row in trials}
    policy = configuration["attempts"]
    receipts = {}
    active = None
    last_prior = None
    retries = 0
    last_index = 0
    with (root / "attempts.jsonl").open() as journal:
        for line in journal:
            row = json.loads(line)
            key = row["call_id"]
            trial = ordered.get(key)
            if trial is None:
                raise ValueError(f"Unknown call ID: {key}")
            payload = trial["payload_sha256"]
            if row["event"] == "start":
                index = int(trial["dispatch_index"])
                number = row["attempt"]
                if active is not None:
                    raise ValueError("Overlapping attempts or unresolved start")
                if number == 1:
                    if index != last_index + 1 or key in receipts:
                        raise ValueError("First attempts must follow frozen dispatch order")
                elif (number == 2 and last_prior == key and
                      retries < policy["max_total_retries"]):
                    retries += 1
                else:
                    raise ValueError(f"Unexpected retry: {key}")
                read_bound_file(root, row["request"], payload)
                active = key, number
                last_index = index
            elif row["event"] == "finish":
                if active != (key, row["attempt"]):
                    raise ValueError("Finish without matching start")
                body = (read_bound_file(root, row["response"], row["response_sha256"])
                        if row.get("response") else b"")
                status = row.get("http_status")
                valid, finish, reply = check_reply(body, status, trial, configuration["model"])
                transport = row.get("transport")
                eligible_retry = (transport in {"timeout", "connection"} or
                                  (transport is None and status in policy["retryable_http"]))
                if transport is not None:
                    valid = False
                last_prior = key if row["attempt"] == 1 and eligible_retry else None
                receipts[key] = dict(call_id=key, payload_sha256=payload, attempted=True,
                                     integrity_ok=valid, finish=finish, text=reply)
                active = None
            else:
                raise ValueError(f"Unknown journal event: {row['event']}")
    if active is not None:
        raise ValueError(f"Unresolved attempt {active}; reconcile before closing or resuming")
    return [receipts[row["call_id"]] for row in trials if row["call_id"] in receipts]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_run", type=Path)
    parser.add_argument("terminal_jsonl", type=Path)
    args = parser.parse_args()
    receipts = project(args.raw_run)
    with args.terminal_jsonl.open("x") as output:
        for record in receipts:
            output.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    main()
