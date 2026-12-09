"""Strictly sequential NVIDIA transport for the approved ASI requests."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict
from email.utils import parsedate_to_datetime
import fcntl
from hashlib import sha256
import http.client
import json
import math
import os
from pathlib import Path
import re
import signal
import sqlite3
import ssl
import sys
import tempfile
import time
from urllib.parse import urlsplit

PROTOCOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROTOCOL / "pre_collection_2026-11-18"))
from collector import Attempt, Outcome, Trial, payload_hash, probe_issues, read_rows, reconcile
from prepare_requests import ENDPOINT, MODEL, baseline_requests, build_probes

ROOT = PROTOCOL.parents[1]
HEADERS = {"retry-after", "x-request-id", "request-id", "x-nv-request-id", "date",
           "content-type", "x-truncated", "x-truncation-warning", "warning"}


class Blocked(Exception):
    """A preflight or collection condition requires attention."""


def credential(environment, dotenv):
    key = environment.get("NVIDIA_API_KEY")
    if key is None and dotenv.is_file():
        entries = re.findall(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)",
                             dotenv.read_text())
        if len(entries) == 1:
            key = entries[0].strip()
            if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                key = key[1:-1]
    if key is None or not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("NVIDIA credential is missing or fails the local nvapi format check")
    return key


def check_limits(config, largest_body):
    if not all(isinstance(config.get(name), str) and config[name].strip()
               for name in ("account_evidence", "reviewed_by")):
        raise Blocked("Account evidence and reviewer are required")
    minimums = {"max_request_bytes": largest_body, "max_context_tokens": 512109,
                "authorized_requests": 62, "authorized_input_tokens": 19846262,
                "authorized_output_tokens": 496}
    for field, minimum in minimums.items():
        if type(config.get(field)) is not int or config[field] < minimum:
            raise Blocked(f"Account evidence or approved retry allowance is insufficient for {field}")
    for field in ("minimum_start_interval_seconds", "timeout_seconds"):
        value = config.get(field)
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise Blocked(f"Set an account-reviewed {field}")


@contextmanager
def request_deadline(seconds):
    def expire(_signum, _frame):
        raise TimeoutError
    previous = signal.signal(signal.SIGALRM, expire)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def send(request, key, timeout):
    """Verify TLS, use the fixed endpoint, and send the original bytes once."""
    endpoint = urlsplit(ENDPOINT)
    connection = http.client.HTTPSConnection(endpoint.hostname, timeout=timeout,
                                             context=ssl.create_default_context())
    metadata, raw, status, error = {}, b"", None, None
    try:
        with request_deadline(timeout):
            connection.request("POST", endpoint.path, body=request,
                               headers={"Authorization": f"Bearer {key}",
                                        "Content-Type": "application/json", "Accept": "application/json",
                                        "Accept-Encoding": "identity"})
            response = connection.getresponse()
            status = response.status
            metadata = {name.lower(): value for name, value in response.getheaders()
                        if name.lower() in HEADERS}
            # The frozen request permits eight output tokens. Bound unexpected bodies.
            raw = response.read(2 * 1024 * 1024 + 1)
            if len(raw) > 2 * 1024 * 1024:
                error = "response_too_large"
    except TimeoutError:
        error = "timeout"
    except http.client.IncompleteRead as exc:
        raw, error = exc.partial, "transient_network"
    except ssl.SSLError:
        error = "tls_error"
    except (OSError, http.client.RemoteDisconnected):
        error = "transient_network"
    except http.client.HTTPException:
        error = "http_protocol_error"
    finally:
        connection.close()
    raw, metadata = sanitize(raw, metadata, key)
    return status, raw, error, metadata


def sanitize(raw, metadata, key):
    secret = key.encode()
    if secret in raw:
        raw = raw.replace(secret, b"[REDACTED]")
        metadata["credential_redacted"] = True
    for name in metadata:
        if isinstance(metadata[name], str):
            metadata[name] = metadata[name].replace(key, "[REDACTED]")
    return raw, metadata


def retry_deadline(metadata, finished, initial_interval):
    value = metadata.get("retry-after")
    deadline = finished + initial_interval
    if value:
        try:
            retry_at = (finished + int(value) if value.isdecimal()
                        else parsedate_to_datetime(value).timestamp())
        except (ValueError, TypeError, OverflowError):
            raise Blocked("Invalid Retry-After needs review before another send") from None
        deadline = max(deadline, retry_at)
    return deadline


@contextmanager
def archive(path):
    path = path.resolve()
    if path.is_relative_to(ROOT):
        raise Blocked("Choose a private archive directory outside the repository")
    path.mkdir(mode=0o700, parents=False, exist_ok=True)
    if path.stat().st_mode & 0o077 or path.stat().st_uid != os.getuid():
        raise Blocked("The archive directory must be owner-only")
    old_mask = os.umask(0o077)
    try:
        for name in ("collector.lock", "collection.sqlite3", "collection.sqlite3-journal",
                     "collection.sqlite3-wal", "collection.sqlite3-shm"):
            member = path / name
            if member.is_symlink() or (member.exists() and (
                not member.is_file() or member.stat().st_uid != os.getuid() or member.stat().st_mode & 0o077
            )):
                raise Blocked("The archive database and lock must be owner-only regular files")
        with (path / "collector.lock").open("a+") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Blocked("An archive writer is already active") from None
            db = sqlite3.connect(path / "collection.sqlite3")
            try:
                db.execute("PRAGMA synchronous=FULL")
                db.executescript("""
                    CREATE TABLE IF NOT EXISTS attempts (
                        trial TEXT NOT NULL, number INTEGER NOT NULL, hash TEXT NOT NULL,
                        request BLOB NOT NULL, started REAL NOT NULL, finished REAL,
                        input_tokens INTEGER NOT NULL, output_reserve INTEGER NOT NULL,
                        status INTEGER, response BLOB, error TEXT, metadata TEXT,
                        PRIMARY KEY (trial, number)
                    );
                    CREATE TABLE IF NOT EXISTS quarantine (
                        trial TEXT NOT NULL, number INTEGER NOT NULL, received REAL NOT NULL,
                        status INTEGER, response BLOB, error TEXT, metadata TEXT
                    );
                    CREATE TABLE IF NOT EXISTS outcomes (
                        trial TEXT PRIMARY KEY, receipt TEXT NOT NULL
                    );
                """)
                yield db
            finally:
                db.close()
    finally:
        os.umask(old_mask)


def finish_attempt(db, trial_id, number, status, raw, error, metadata, finished):
    with db:
        updated = db.execute("""UPDATE attempts SET finished=?, status=?, response=?, error=?, metadata=?
            WHERE trial=? AND number=? AND finished IS NULL""",
                             (finished, status, raw, error, json.dumps(metadata), trial_id, number))
        if updated.rowcount == 0:
            db.execute("INSERT INTO quarantine VALUES (?,?,?,?,?,?,?)",
                       (trial_id, number, finished, status, raw, error, json.dumps(metadata)))


def archived_attempts(db, trial):
    events = []
    for number, digest, request, finished, status, raw, error, metadata in db.execute(
        """SELECT number, hash, request, finished, status, response, error, metadata
           FROM attempts WHERE trial=? ORDER BY number""", (trial.trial_id,)
    ):
        if finished is None:
            raise Blocked(f"{trial.trial_id} attempt {number} has unknown delivery after interruption. "
                          "Reconcile against provider records before resuming")
        if sha256(request).hexdigest() != digest or trial.payload_hash != digest:
            raise Blocked(f"Archived request hash mismatch for {trial.trial_id}")
        try:
            body = json.loads(raw)
        except (ValueError, UnicodeError, TypeError):
            body = None
        headers = json.loads(metadata)
        if headers.get("x-truncated", "").lower() in {"true", "1", "yes"} or headers.get(
            "x-truncation-warning"
        ) or "truncat" in headers.get("warning", "").lower():
            headers["truncation_warning"] = True
        events.append(Attempt(number, digest, status, body, error, headers))
    return events


def run_trial(db, trial, payload, config, transport, *, probe=False, now=time.time, wait=time.sleep):
    if payload_hash(payload) != trial.payload_hash:
        raise Blocked(f"Frozen payload hash mismatch: {trial.trial_id}")
    request = json.dumps(payload, sort_keys=True).encode()
    events = archived_attempts(db, trial)
    result = reconcile(trial, events)
    while result["outcome"] is None:
        deadline = now()
        last_start = db.execute("SELECT MAX(started) FROM attempts").fetchone()[0]
        interval = config["minimum_start_interval_seconds"]
        if last_start is not None:
            deadline = max(deadline, last_start + interval)
        if events:
            finished = db.execute("SELECT finished FROM attempts WHERE trial=? AND number=1",
                                  (trial.trial_id,)).fetchone()[0]
            deadline = max(deadline, retry_deadline(events[-1].metadata, finished, interval))
        wait(max(0, deadline - now()))
        number = len(events) + 1
        with db:
            totals = db.execute("""SELECT COUNT(*), COALESCE(SUM(input_tokens),0),
                                   COALESCE(SUM(output_reserve),0) FROM attempts""").fetchone()
            limits = (config["authorized_requests"], config["authorized_input_tokens"],
                      config["authorized_output_tokens"])
            if any(used + extra > limit for used, extra, limit in
                   zip(totals, (1, trial.prompt_tokens, trial.max_tokens), limits, strict=True)):
                raise Blocked("Authorized run budget exhausted before dispatch")
            db.execute("""INSERT INTO attempts
                          (trial, number, hash, request, started, input_tokens, output_reserve)
                          VALUES (?,?,?,?,?,?,?)""", (trial.trial_id, number, trial.payload_hash,
                                                      request, now(), trial.prompt_tokens, trial.max_tokens))
        status, raw, error, metadata = transport(request, config["timeout_seconds"])
        finish_attempt(db, trial.trial_id, number, status, raw, error, metadata, now())
        events = archived_attempts(db, trial)
        result = reconcile(trial, events)
    outcome = result["outcome"]
    issues = probe_issues(trial, events[-1]) if probe else []
    if not probe and "TRUNCATION INDICATOR" in probe_issues(trial, events[-1]):
        outcome = Outcome("TRUNCATION INDICATOR", pause=True)
    receipt = {"trial": trial.trial_id, "outcome": asdict(outcome), "issues": issues,
               "attempts": len(events), "probe_passed": (not issues if probe else None)}
    with db:
        db.execute("INSERT OR IGNORE INTO outcomes VALUES (?,?)", (trial.trial_id, json.dumps(receipt)))
    if issues or outcome.pause:
        raise Blocked(f"{trial.trial_id}: {', '.join(issues) or outcome.category}")
    return receipt


def prepare(documents, scratch):
    expected = next(row["code"] for row in read_rows("candidates.csv") if row["candidate_id"] == "RC-07")
    probes = []
    for size, spec in zip((128000, 512000), build_probes(scratch), strict=True):
        trial = Trial(spec["probe_id"], "present", expected, expected, MODEL, spec["prompt_tokens"],
                      8, spec["payload_sha256"], size, 50, 901)
        probes.append((trial, json.loads((scratch / f"{trial.trial_id}.json").read_bytes())))
    return probes, list(baseline_requests(documents))


def run_collection(db, probes, baseline, config, transport, *, include_baseline):
    for trial, payload in probes:
        run_trial(db, trial, payload, config, transport, probe=True)
    if include_baseline:
        for trial, payload in baseline:
            run_trial(db, trial, payload, config, transport)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("account_limits", type=Path)
    parser.add_argument("--include-baseline", action="store_true", help="Proceed only after both probes pass")
    args = parser.parse_args()
    try:
        key = credential(os.environ, ROOT / ".env")
        with tempfile.TemporaryDirectory() as scratch:
            probes, baseline = prepare(args.documents, Path(scratch) / "probes")
            config = json.loads(args.account_limits.read_bytes())
            largest = max(len(json.dumps(payload, sort_keys=True).encode()) for _, payload in probes + baseline)
            check_limits(config, largest)
            with archive(args.archive) as db:
                transport = lambda request, seconds: send(request, key, seconds)
                run_collection(db, probes, baseline, config, transport,
                               include_baseline=args.include_baseline)
    except (Blocked, OSError, ValueError, sqlite3.Error) as exc:
        # Transport never returns an exception string that could contain credentials.
        parser.exit(1, f"Collection paused: {exc if isinstance(exc, Blocked) else type(exc).__name__}\n")


if __name__ == "__main__":
    main()
