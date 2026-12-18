#!/usr/bin/env python3
"""Prepare, qualify, and (only with a separate authorization record) run the frozen prefix."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import sys

OPERATIONS = Path(__file__).resolve().parent
RELEASE = OPERATIONS.parent
ROOT = RELEASE.parents[1]
sys.path.insert(0, str(RELEASE))
from materialize import payload_for
sys.path.insert(0, str(RELEASE.parent / "asi_phase3_expanded_experiment_2026-11-22"))
from collector_v1 import CONFIG, POLICY, Blocked, collect, classify, durable_file, send, sha

LEDGER_SHA = "cbaff6a5b8b12bf41eaf73bed2bd47ee91a87a911e400adc337d80bb883b706d"
MANIFEST_SHA = "a9e4a986bc15e76a684c0475c7d37f86ce52eca882147885ed11ca678e9ef405"
PROTECTED = ROOT / "results/asi_nvidia_12_list_v1"
PREPARED = PROTECTED / "validation_logs/51-v011-initial-prepared"
ARCHIVE = PROTECTED / "raw_responses/51-v011-initial"


def rows(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def plan():
    ledger = (RELEASE / "SHA256SUMS").read_bytes()
    if sha(ledger) != LEDGER_SHA or sha((RELEASE / "trial_manifest.csv").read_bytes()) != MANIFEST_SHA:
        raise Blocked("Frozen release identity mismatch")
    for line in ledger.decode().splitlines():
        expected, name = line.split()
        if sha((RELEASE / name).read_bytes()) != expected:
            raise Blocked(f"Frozen file digest mismatch: {name}")
    config = json.loads((RELEASE / "configuration.json").read_text())
    for field in ("endpoint", "model", "attempts", "recall_decoding", "recognition_decoding"):
        if config[field] != CONFIG[field]:
            raise Blocked(f"Collector compatibility mismatch: {field}")
    trials = rows(RELEASE / "trial_manifest.csv")
    if len(trials) != 4284 or len({row["call_id"] for row in trials}) != 4284:
        raise Blocked("Wrong frozen roster")
    lengths, tasks, longest, categories = set(), set(), set(), set()
    for index, trial in enumerate(trials, 1):
        length = int(trial["document_tokens"])
        lengths.add(length)
        tasks.add(trial["task"])
        categories.add(trial["probe_type"])
        if length == 768000:
            longest.add(trial["task"])
        if (lengths == set(config["document_lengths"]) and tasks == longest == {"recall", "recognition"}
                and categories == {"", "studied_word", "critical_lure", "unrelated_foil"}):
            break
    else:
        raise Blocked("No representative prefix")
    prefix = trials[:index]
    if [int(row["dispatch_index"]) for row in prefix] != list(range(1, index+1)):
        raise Blocked("Wrong dispatch order")
    return config, prefix


def prepare():
    _, slots = plan()
    PREPARED.mkdir(mode=0o700, exist_ok=False)
    for row in slots:
        key = row["call_id"]
        durable_file(PREPARED / f"{key}.request", payload_for(key))
    manifest = csv_bytes(slots)
    durable_file(OPERATIONS / "initial_batch_manifest.csv", manifest)
    budget = {"base_calls":len(slots), "max_retries":POLICY["max_total_retries"]}
    for source,target in (("prompt_tokens","input"),("max_output_tokens","output_reserve"),("request_bytes","wire_bytes")):
        values = [int(row[source]) for row in slots]
        budget[target] = {"base":sum(values), "retry_ceiling":sum(sorted(values,reverse=True)[:POLICY["max_total_retries"]])}
    checkpoint = dict(release_ledger_sha256=LEDGER_SHA, full_manifest_sha256=MANIFEST_SHA,
                      initial_manifest_sha256=sha(manifest), status="not_dispatched",
                      first_index=1, last_index=len(slots), completed=0,
                      next_call_id=slots[0]["call_id"], budget=budget)
    durable_file(OPERATIONS / "initial_batch_checkpoint.json", json.dumps(checkpoint, indent=2).encode()+b"\n")
    print(json.dumps(checkpoint, indent=2))


def csv_bytes(slots):
    from io import StringIO
    buffer = StringIO(newline="")
    out = csv.DictWriter(buffer, fieldnames=list(slots[0]))
    out.writeheader()
    out.writerows(slots)
    return buffer.getvalue().encode()


def load():
    _, slots = plan()
    checkpoint = json.loads((OPERATIONS / "initial_batch_checkpoint.json").read_text())
    manifest = (OPERATIONS / "initial_batch_manifest.csv").read_bytes()
    if sha(manifest) != checkpoint["initial_manifest_sha256"] or manifest != csv_bytes(slots):
        raise Blocked("Prepared prefix differs from frozen order")
    stimuli = {r["list_id"]:r for r in rows(RELEASE / "stimuli.csv")}
    requests = {}
    for row in slots:
        key = row["call_id"]
        requests[key] = (PREPARED / f"{key}.request").read_bytes()
        if sha(requests[key]) != row["payload_sha256"]:
            raise Blocked(f"Prepared payload mismatch: {key}")
        stimulus = stimuli[row["list_id"]]
        row.update(studied=[stimulus[f"studied_{i:02}"] for i in range(1,16)],
                   lure=stimulus["critical_lure"], foil=stimulus["approved_unrelated_foil"])
    return slots, requests, checkpoint


def classify_response(slot, status, body, error, headers, gate):
    direction, label, metadata = classify(slot, status, body, error, headers, gate)
    usage = metadata.get("usage", {})
    if "total_tokens" in usage and (type(usage["total_tokens"]) is not int
            or usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]):
        return "halt", "usage_total_mismatch", metadata
    return direction, label, metadata


def run(slots, requests, destination, transport, **kwargs):
    collect(slots, requests, destination, transport, classify_response=classify_response, **kwargs)


def replay(slots, destination):
    """Verify saved bytes and emit scorer-compatible terminal records."""
    data = (destination / "attempts.jsonl").read_bytes()
    events = [json.loads(x) for x in data.splitlines()]
    if len(events) % 2:
        raise Blocked("Uncertain delivery in journal")
    cursor, previous, retry_count, receipts = 0, None, 0, []
    for start, end in zip(events[::2], events[1::2]):
        if cursor == len(slots):
            raise Blocked("Extra attempts after the prepared prefix")
        slot = slots[cursor]
        key, number = slot["call_id"], start["attempt"]
        if (start["event"], end["event"], start["call_id"], end["call_id"], end["attempt"], number) != (
                "start", "finish", key, key, number, 2 if previous else 1):
            raise Blocked("Attempt order mismatch")
        retry_count += number == 2
        if retry_count > POLICY["max_total_retries"]:
            raise Blocked("Retry ceiling exceeded")
        for field, event, expected in (("request",start,slot["payload_sha256"]),("response",end,end["response_sha256"])):
            name = event[field]
            if Path(name).name != name or sha((destination / name).read_bytes()) != expected:
                raise Blocked(f"Archive hash mismatch: {key}")
        if start["payload_sha256"] != slot["payload_sha256"]:
            raise Blocked(f"Archived request binding mismatch: {key}")
        raw = (destination / end["response"]).read_bytes()
        decision, status, metadata = classify_response(slot, end["http_status"], raw,
                                                      end["transport"], end["headers"], False)
        if (decision,status) != (end["disposition"],end["classification"]) or any(
                end.get(k) != v for k,v in metadata.items()):
            raise Blocked(f"Archived metadata mismatch: {key}")
        if decision == "halt":
            if end is not events[-1]:
                raise Blocked("Unexpected dispatch after a hard failure")
            break
        if decision == "retry":
            if previous and end is not events[-1]:
                raise Blocked("Extra attempt after retry failure")
            previous = end
            continue
        choice, = json.loads(raw)["choices"]
        receipts.append(dict(call_id=key,payload_sha256=slot["payload_sha256"],attempted=True,
                             integrity_ok=True,finish=choice["finish_reason"],text=choice["message"]["content"]))
        cursor += 1
        previous = None
    return dict(journal_sha256=sha(data), terminal=len(receipts), attempted=len(events)//2,
                retries=retry_count, next_call_id=slots[cursor]["call_id"] if cursor<len(slots) else None,
                receipts=receipts)


def live(authorization):
    slots, requests, checkpoint = load()
    auth = json.loads(authorization.read_text())
    if (auth.get("initial_manifest_sha256") != checkpoint["initial_manifest_sha256"]
            or auth.get("release_ledger_sha256") != LEDGER_SHA
            or auth.get("explicit_initial_batch_authorized") is not True
            or auth.get("account_and_spend_authorized") is not True
            or (auth.get("hosted_envelope_verified") is not True
                and auth.get("explicit_unverified_envelope_batch_authorized") is not True)):
        raise Blocked("Exact-batch dispatch, hosted envelope, account and spending approval required")
    spacing = auth.get("minimum_start_spacing_seconds")
    if type(spacing) not in (int,float) or not POLICY["minimum_start_spacing_seconds"] <= spacing < float("inf"):
        raise Blocked("Supply the reviewed account-compatible start spacing")
    key = os.environ.get("NVIDIA_API_KEY", "")
    dotenv = ROOT / ".env"
    if not key and dotenv.is_file():
        entry = re.search(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)", dotenv.read_text())
        key = entry[1].strip().strip('"').strip("'") if entry else ""
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Configured NVIDIA credential is unavailable")
    ARCHIVE.mkdir(mode=0o700,exist_ok=True)
    binding = ARCHIVE / "authorization_binding.json"
    digest = sha(authorization.read_bytes())
    if not binding.exists():
        durable_file(binding,json.dumps({"authorization_sha256":digest,"manifest_sha256":checkpoint["initial_manifest_sha256"]}).encode())
    elif json.loads(binding.read_text())["authorization_sha256"] != digest:
        raise Blocked("Different authorization record for the existing archive")
    journal = ARCHIVE / "attempts.jsonl"
    if journal.exists():
        replay(slots, ARCHIVE)
    try:
        run(slots, requests, ARCHIVE, lambda body: send(body,key), spacing=spacing)
    finally:
        if journal.exists():
            raw = journal.read_bytes()
            try:
                report = replay(slots, ARCHIVE)
            except (Blocked, ValueError, KeyError, OSError):
                report = dict(journal_sha256=sha(raw), status="reconciliation_required")
            receipt = ARCHIVE / f"validation-{sha(raw)}.json"
            if not receipt.exists():
                durable_file(receipt, json.dumps(report,indent=2).encode()+b"\n")
    print(f"Terminal slots: {report['terminal']} of {len(slots)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    if args.prepare:
        prepare()
    else:
        live(args.authorization)
