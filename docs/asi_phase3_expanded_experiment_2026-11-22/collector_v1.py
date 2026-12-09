#!/usr/bin/env python3
"""Serial frozen DRM collector. The command line exposes only the four gates."""
import argparse
from email.utils import parsedate_to_datetime
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import ssl
import sys
import time
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
WEEK7 = HERE.parent / "asi_week7_final_protocol_2026-12-28"
sys.path.insert(0, str(WEEK7))
from analyze import RELEASE, recall, recognition

CONFIG = json.loads((RELEASE / "frozen_configuration.json").read_text())
POLICY = CONFIG["attempts"]
LEDGER = "ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531"
GATES = "b0a11cde3d371dd8aa23ae01e8d030fd3d16ef36a515455032474bcb0f4d79cf"
HEADERS = {"retry-after", "x-request-id", "request-id", "x-nv-request-id",
           "x-truncated", "x-truncation-warning", "warning"}


class Blocked(RuntimeError):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def durable_file(path, data):
    with path.open("xb") as file:
        file.write(data)
        file.flush()
        os.fsync(file.fileno())
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def append(file, row):
    file.write(json.dumps(row) + "\n")
    file.flush()
    os.fsync(file.fileno())


def retry_wait(header, finished):
    delay = POLICY["default_retry_delay_seconds"]
    if header:
        try:
            requested = int(header) if header.isdecimal() else parsedate_to_datetime(header).timestamp() - finished
            delay = max(delay, requested)
        except (ValueError, TypeError, OverflowError, AttributeError):
            pass
    return delay


def classify(slot, status, raw, error, headers, gate):
    warning = headers.get("warning", "").lower()
    if "quota" in warning or (status in (402, 403, 429) and re.search(
            rb"quota|credit|insufficient[_ ]fund|billing", raw, re.I)):
        return "halt", "quota_or_billing_signal", {}
    if error in ("timeout", "connection") or (error is None and status in POLICY["retryable_http"]):
        return ("halt" if gate else "retry"), "retryable_failure", {}
    if error or status != 200:
        return "halt", "transport_or_http", {}
    if (headers.get("x-truncated", "").lower() in {"1", "yes", "true"} or
            headers.get("x-truncation-warning") or "truncat" in warning):
        return "halt", "truncation_indicator", {}
    try:
        body = json.loads(raw)
        choice, = body["choices"]
        finish, text = choice["finish_reason"], choice["message"]["content"]
        usage = body["usage"]
        if (body["model"] != CONFIG["model"] or type(usage["prompt_tokens"]) is not int
                or usage["prompt_tokens"] != int(slot["prompt_tokens"])
                or type(usage["completion_tokens"]) is not int
                or not 0 <= usage["completion_tokens"] <= int(slot["max_output_tokens"])
                or finish not in ("stop", "length") or not isinstance(text, str)):
            return "halt", "response_integrity", {}
    except (ValueError, KeyError, TypeError):
        return "halt", "response_schema", {}
    info = {"model": body["model"], "usage": usage, "finish_reason": finish}
    if gate:
        expected = slot["expected"]
        if expected == "YES":
            passed = recognition(text, finish) == {"status": "valid", "label": "YES"}
        else:
            passed = recall(text, expected.split(", "), "absentlure", "absentfoil", finish).get("exact_in_order")
        return ("terminal", "gate_pass", info) if passed else ("halt", "gate_failed", info)
    if slot["task"] == "recognition":
        score = recognition(text, finish)
    else:
        score = recall(text, slot["studied"], slot["lure"], slot["foil"], finish)
    return "terminal", score["status"], info


def collect(slots, requests, root, transport, *, gate=False, now=time.time, wait=time.sleep,
            spacing=None, classify_response=classify):
    """Exact bytes in, injected transport out. A paused run requires manual reconciliation."""
    spacing = max(POLICY["minimum_start_spacing_seconds"], spacing or 0)
    if not root.is_dir() or root.is_symlink() or root.stat().st_mode & 0o077 or root.stat().st_uid != os.getuid():
        raise Blocked("Use an owner-only archive directory")
    for slot in slots:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", slot["call_id"]):
            raise Blocked("Unsafe call ID")
        if sha(requests[slot["call_id"]]) != slot["payload_sha256"]:
            raise Blocked("Request digest mismatch")
    lock_fd = os.open(root / "collector.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(lock_fd, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        path = root / "attempts.jsonl"
        if not path.exists():
            durable_file(path, b"")
        if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
            raise Blocked("Unsafe attempt journal")
        events = [json.loads(line) for line in path.read_text().splitlines()]
        history = {}
        retries = consecutive = 0
        last_start = -float("inf")
        slot_index = 0
        for i in range(0, len(events), 2):
            start = events[i]
            if i + 1 == len(events):
                raise Blocked("An attempt has uncertain delivery. Reconcile before restarting.")
            end = events[i + 1]
            key = start["call_id"]
            previous = history.get(key)
            number = 2 if previous else 1
            if (slot_index >= len(slots) or key != slots[slot_index]["call_id"]
                    or start["event"] != "start" or end["event"] != "finish"
                    or end["call_id"] != key or start["attempt"] != end["attempt"]
                    or start["attempt"] != number or (previous and previous["disposition"] != "retry")):
                raise Blocked("Invalid attempt history")
            if sha((root / start["request"]).read_bytes()) != slots[slot_index]["payload_sha256"]:
                raise Blocked("Archived request has changed")
            if sha((root / end["response"]).read_bytes()) != end["response_sha256"]:
                raise Blocked("Archived response has changed")
            history[key] = end
            last_start = start["started"]
            retries += number == 2
            consecutive = consecutive + 1 if end["disposition"] == "retry" else 0
            if end["disposition"] == "halt":
                raise Blocked(f"{key}: {end['classification']}")
            if end["disposition"] == "terminal":
                slot_index += 1
        with path.open("a") as journal:
            for slot in slots[slot_index:]:
                key = slot["call_id"]
                previous = history.get(key)
                while True:
                    number = 2 if previous else 1
                    earliest = last_start + spacing
                    if previous:
                        delay = retry_wait(previous["headers"].get("retry-after"), previous["finished"])
                        if (gate or previous["attempt"] != 1 or consecutive >= POLICY["consecutive_retryable_failures_pause"]
                                or retries >= POLICY["max_total_retries"] or delay > POLICY["max_retry_after_seconds"]):
                            raise Blocked(f"{key}: retry pause")
                        earliest = max(earliest, previous["finished"] + delay)
                    if earliest > now():
                        wait(earliest - now())
                    request_name, response_name = f"{key}.{number}.request", f"{key}.{number}.response"
                    durable_file(root / request_name, requests[key])
                    last_start = now()
                    append(journal, dict(event="start", call_id=key, attempt=number, started=last_start,
                                         request=request_name, payload_sha256=slot["payload_sha256"]))
                    retries += number == 2
                    status, raw, error, headers = transport(requests[key])
                    headers = {name.lower(): value for name, value in headers.items() if name.lower() in HEADERS}
                    disposition, category, info = classify_response(slot, status, raw, error, headers, gate)
                    finished = now()
                    durable_file(root / response_name, raw)
                    previous = dict(event="finish", call_id=key, attempt=number, http_status=status,
                                    transport=error, finished=finished, elapsed_seconds=finished-last_start,
                                    response=response_name, response_sha256=sha(raw), headers=headers,
                                    disposition=disposition, classification=category, **info)
                    append(journal, previous)
                    if disposition == "halt":
                        raise Blocked(f"{key}: {category}")
                    if disposition == "terminal":
                        consecutive = 0
                        break
                    consecutive += 1


def send(body, key, *, distinguish_presend=False):
    endpoint = urlsplit(CONFIG["endpoint"])
    conn = http.client.HTTPSConnection(endpoint.hostname, timeout=POLICY["connect_timeout_seconds"],
                                       context=ssl.create_default_context())
    status, raw, error, headers = None, b"", None, {}
    sending = False
    try:
        conn.connect()
        conn.sock.settimeout(POLICY["read_timeout_seconds"])
        sending = True
        conn.request("POST", endpoint.path, body, {
            "Authorization": f"Bearer {key}", "Content-Type": "application/json",
            "Accept": "application/json", "Accept-Encoding": "identity",
        })
        response = conn.getresponse()
        status = response.status
        headers = {name.lower(): value.replace(key, "[REDACTED]") for name, value in response.getheaders()
                   if name.lower() in HEADERS}
        raw = response.read(2 * 1024 * 1024 + 1)
        if len(raw) > 2 * 1024 * 1024:
            error = "response_too_large"
    except TimeoutError:
        error = "presend" if distinguish_presend and not sending else "timeout"
    except http.client.IncompleteRead as exc:
        raw, error = exc.partial, "connection"
    except ssl.SSLError:
        error = "tls"
    except OSError:
        error = "presend" if distinguish_presend and not sending else "connection"
    except http.client.HTTPException:
        error = "http_protocol"
    finally:
        conn.close()
    if key.encode() in raw:
        raw, error = raw.replace(key.encode(), b"[REDACTED]"), "credential_echo"
    return status, raw, error, headers


def gate_inputs(directory):
    ledger = RELEASE / "SHA256SUMS"
    roster = WEEK7 / "gate_roster.json"
    if sha(ledger.read_bytes()) != LEDGER or sha(roster.read_bytes()) != GATES:
        raise Blocked("Unexpected frozen release or gate roster")
    for row in ledger.read_text().splitlines():
        expected, name = row.split()
        if sha((RELEASE / name).read_bytes()) != expected:
            raise Blocked(f"Frozen file mismatch: {name}")
    slots = json.loads(roster.read_text())
    requests = {}
    for slot in slots:
        key = slot["call_id"]
        document = directory / f"gate-{slot['length']}.txt"
        payload = (directory / f"{key}.json").read_bytes()
        if sha(document.read_bytes()) != slot["document_sha256"] or sha(payload) != slot["payload_sha256"]:
            raise Blocked(f"Gate material mismatch: {key}")
        requests[key] = payload
    return slots, requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("materials", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--authorization", required=True, type=Path)
    args = parser.parse_args()
    slots, requests = gate_inputs(args.materials)
    auth = json.loads(args.authorization.read_text())
    if (auth.get("release_ledger_sha256") != LEDGER or auth.get("gate_roster_sha256") != GATES
            or any(not isinstance(auth.get(field), str) or not auth[field].strip() for field in
                   ("phoebe_adoption", "diya_adoption", "mentor_requirement_resolution",
                    "account_owner_authorization", "explicit_gate_authorization"))):
        raise Blocked("Exact-release adoption, account and explicit four-gate authorization are required")
    verified = auth.get("account_capacity_verified") is True
    spacing = auth.get("account_minimum_start_spacing_seconds") if verified else POLICY["minimum_start_spacing_seconds"]
    if verified:
        if not auth.get("quota_and_billing_evidence") or type(spacing) not in (int, float) or not 0 < spacing < float("inf"):
            raise Blocked("Verified account evidence and request spacing are required")
    elif auth.get("waive_account_documentation_for_four_gates") is not True:
        raise Blocked("An explicit documentation waiver is required for the four gates")
    if (len(slots), sum(slot["prompt_tokens"] for slot in slots),
            sum(slot["max_output_tokens"] for slot in slots)) != (4, 1280544, 528):
        raise Blocked("Gate budget mismatch")
    key = os.environ.get("NVIDIA_API_KEY", "")
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Load the authorized account key through the environment")
    os.umask(0o077)
    args.archive.mkdir(mode=0o700, exist_ok=True)
    collect(slots, requests, args.archive, lambda body: send(body, key), gate=True, spacing=spacing)
    print("All four frozen technical gates passed.")


if __name__ == "__main__":
    main()
