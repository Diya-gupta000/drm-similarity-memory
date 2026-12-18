"""Run the one authorized replacement and at most 50 subsequent slots, without retries."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import tempfile
import time

from initial_batch import CONFIG, classify_response, durable_file, replay, sha
from resume_experiment import ROOT, RELEASE, SUFFIX, PROTECTED, Blocked, FrozenPayloads, inventory, rows, scoring_slots, send
from replay import independent

SOURCE_SHA = "60a0adeaa08949875ba38b021a0353b7c2c5bc6e62725374cbb4f767d3abc0a7"
DEST = PROTECTED / "raw_responses/51-v011-controlled-restart"
AUTH = PROTECTED / "validation_logs/51-v011-controlled-restart-authorization.json"
LIMIT = 51
ENDPOINT = "https://integrate.api.nvidia.com/v1/chat/completions"


def write(path, record):
    durable_file(path, (json.dumps(record, indent=2) + "\n").encode())


def checked_prefix(slots):
    raw = (SUFFIX / "attempts.jsonl").read_bytes()
    if sha(raw) != SOURCE_SHA:
        raise Blocked("Historical suffix journal changed")
    lines = raw.splitlines(keepends=True)
    start = json.loads(lines[-1])
    if (start["call_id"], start["attempt"]) != (slots[8]["call_id"], 1):
        raise Blocked("Replacement binding mismatch")
    if sha((SUFFIX / start["request"]).read_bytes()) != slots[8]["payload_sha256"]:
        raise Blocked("Original request hash mismatch")
    if list(SUFFIX.glob(f"{start['call_id']}.2*")):
        raise Blocked("An existing replacement record was found in the historical archive")
    with tempfile.TemporaryDirectory() as scratch:
        temporary = Path(scratch)
        (temporary / "attempts.jsonl").write_bytes(b"".join(lines[:-1]))
        for line in lines[:-1]:
            event = json.loads(line)
            name = event.get("request", event.get("response"))
            (temporary / name).symlink_to(SUFFIX / name)
        if replay(scoring_slots(slots[:8]), temporary)["terminal"] != 8:
            raise Blocked("Historical suffix completions changed")


def validate(slot, raw, transport, stimulus):
    status = transport["http_status"]
    headers = transport["headers"]
    warning = headers.get("warning", "").lower()
    if status == 402 or any(word in warning for word in ("billing", "payment", "overage", "credit", "quota", "charge")):
        return {"classification": "billing_or_quota_warning"}
    _, label, meta = classify_response(slot, status, raw, transport["transport_error"], headers, False)
    result = dict(classification=label, **meta)
    if label == "valid":
        choice = json.loads(raw)["choices"][0]
        text = choice["message"]["content"]
        finish = choice["finish_reason"]
        score = independent(slot, dict(attempted=True, integrity_ok=True, finish=finish, text=text), stimulus)
        from collector_v1 import recall, recognition
        frozen = recall(text, slot["studied"], slot["lure"], slot["foil"], finish) if slot["task"] == "recall" else recognition(text, finish)
        if score != frozen:
            raise Blocked("Independent score differs from frozen scoring")
        result["score"] = score
    return result


def execute(slots, payloads, directory, transport, *, clock=time.time, sleep=time.sleep, first=36, limit=LIMIT):
    if not 1 <= len(slots) <= limit or int(slots[0]["dispatch_index"]) != first:
        raise Blocked("Incorrect controlled restart scope")
    if [int(s["dispatch_index"]) for s in slots] != list(range(first, first + len(slots))):
        raise Blocked("Incorrect controlled restart order")
    stimuli = {r["list_id"]: r for r in rows(RELEASE / "stimuli.csv")}
    with os.fdopen(os.open(directory / "lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        last_start = 0
        for i, slot in enumerate(slots):
            call = slot["call_id"]
            replacement = first == 36 and i == 0
            attempt = 2 if replacement else 1
            identity = f"{call}.{attempt}"
            start_path = directory / f"{identity}.start.json"
            raw_path = directory / f"{identity}.response"
            transport_path = directory / f"{identity}.transport.json"
            finish_path = directory / f"{identity}.finish.json"
            request_path = directory / f"{identity}.request"
            payload = payloads[call]
            if sha(payload) != slot["payload_sha256"]:
                raise Blocked(f"Frozen payload mismatch: {call}")
            if start_path.exists():
                start = json.loads(start_path.read_bytes())
                if (start["attempt_id"], start["payload_sha256"], sha(request_path.read_bytes())) != (
                    identity, slot["payload_sha256"], slot["payload_sha256"]
                ):
                    raise Blocked(f"Archived request mismatch: {identity}")
                last_start = start["started"]
                if not (finish_path.exists() and raw_path.exists() and transport_path.exists()):
                    raise Blocked(f"Attempt requires reconciliation: {identity}")
                received = json.loads(transport_path.read_bytes())
                raw = raw_path.read_bytes()
                if received["response_sha256"] != sha(raw):
                    raise Blocked(f"Archived response mismatch: {identity}")
                result = validate(slot, raw, received, stimuli[slot["list_id"]])
                if result != json.loads(finish_path.read_bytes()):
                    raise Blocked(f"Validation receipt mismatch: {identity}")
            else:
                if any(p.exists() for p in (raw_path, transport_path, finish_path)):
                    raise Blocked(f"Unexpected archived response: {identity}")
                if request_path.exists():
                    if request_path.read_bytes() != payload:
                        raise Blocked(f"Prepared payload mismatch: {identity}")
                else:
                    durable_file(request_path, payload)
                sleep(max(0, last_start + 5 - clock()))
                last_start = clock()
                write(start_path, dict(attempt_id=identity, trial_id=call, started=last_start,
                                       payload_sha256=slot["payload_sha256"], replacement=replacement,
                                       replaces=f"{call}.1" if replacement else None))
                status, raw, error, headers = transport(payload)
                ended = clock()
                durable_file(raw_path, raw)
                received = dict(http_status=status, transport_error=error, headers=headers,
                                latency_seconds=ended-last_start, ended=ended, response_sha256=sha(raw))
                write(transport_path, received)
                result = validate(slot, raw, received, stimuli[slot["list_id"]])
                write(finish_path, result)
                print(f"{identity} HTTP {status} {result['classification']}", flush=True)
            if result["classification"] != "valid":
                raise Blocked(f"{identity}: {result['classification']}")


def configured_key():
    key = os.environ.get("NVIDIA_API_KEY", "")
    dotenv = ROOT / ".env"
    if not key and dotenv.is_file():
        entry = re.search(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)", dotenv.read_text())
        key = entry[1].strip().strip("\"'") if entry else ""
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Configured NVIDIA credential unavailable")
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    slots, _, initial = inventory()
    checked_prefix(slots)
    slots = scoring_slots(slots[8:8+LIMIT])
    payloads = FrozenPayloads(slots)
    for slot in slots:
        payloads[slot["call_id"]]
    if CONFIG["endpoint"] != ENDPOINT:
        raise Blocked("Unexpected NVIDIA endpoint")
    if not args.live:
        print(f"Verified {len(initial)+8} historical trials and {len(slots)} controlled payloads")
        return
    record = json.loads(AUTH.read_bytes())
    if record != dict(source_journal_sha256=SOURCE_SHA, attempts=LIMIT, billing_uncertainty_accepted=True,
                      endpoint=ENDPOINT, replacement="black-256000-s2-recall.2"):
        raise Blocked("Controlled restart authorization does not match")
    key = configured_key()
    DEST.mkdir(mode=0o700, exist_ok=True)
    if DEST.is_symlink() or DEST.stat().st_uid != os.getuid() or DEST.stat().st_mode & 0o077:
        raise Blocked("Unsafe archive")
    execute(slots, payloads, DEST, lambda body: send(body, key))


if __name__ == "__main__":
    main()
