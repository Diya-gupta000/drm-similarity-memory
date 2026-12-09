#!/usr/bin/env python3
"""Offline-qualified bounded collection of the frozen v0.1.1 suffix."""
import argparse
import asyncio
from collections import Counter, defaultdict, deque
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import time

from controlled_restart import ENDPOINT, FrozenPayloads, PROTECTED, ROOT, Blocked, durable_file, sha, validate, write, send
from next_500 import BATCH, FIRST, LIMIT, prepare as verify_prefix
from summarize_controlled_restart import summary
from initial_batch import MANIFEST_SHA, RELEASE, rows
from resume_experiment import scoring_slots
from collector_v1 import retry_wait, POLICY

ARCHIVE = PROTECTED / "raw_responses/51-v011-parallel"
ANCHOR = 586
HISTORICAL_USAGE = (140096168, 5106)
FIELDS = ("attempts", "input", "output")
ALIAS = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}")


def credentials(path, env=os.environ):
    if path.exists() or path.is_symlink():
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd) as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
                raise Blocked("auth.json must be an owner-only regular file")
            try:
                record = json.load(source)
                keys = record["NVIDIA_API_KEYS"]
            except (ValueError, KeyError, TypeError):
                raise Blocked("Malformed credential configuration") from None
    elif env.get("NVIDIA_API_KEYS"):
        try:
            keys = json.loads(env["NVIDIA_API_KEYS"])
        except ValueError:
            raise Blocked("Malformed credential environment") from None
    else:
        keys = [env["NVIDIA_API_KEY"]] if env.get("NVIDIA_API_KEY") else []
    if type(keys) is not list or any(type(key) is not str or not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key) for key in keys):
        raise Blocked("Invalid credential configuration")
    if len(set(keys)) != len(keys):
        raise Blocked("Duplicate credential configuration")
    return keys


def plan(record, count):
    if (record.get("manifest_sha256"), record.get("checkpoint"), record.get("endpoint")) != (MANIFEST_SHA, ANCHOR, ENDPOINT):
        raise Blocked("Authorization must bind the release, endpoint and checkpoint")
    if record.get("live_authorized") is not True or record.get("billing_risk_accepted") is not True:
        raise Blocked("Explicit full-run and billing-risk authorization required")
    concurrency = record.get("concurrency", 2)
    if type(concurrency) is not int or not 1 <= concurrency <= 4:
        raise Blocked("Concurrency must be 1–4")
    assignments = record.get("credentials")
    accounts = record.get("accounts")
    if not isinstance(assignments, list) or not isinstance(accounts, dict) or count != len(assignments) or not count:
        raise Blocked("Each credential requires a documented account assignment")
    aliases = set()
    for item in assignments:
        if not isinstance(item, dict):
            raise Blocked("Invalid credential assignment")
        alias, account = item.get("alias"), item.get("account")
        if (not isinstance(alias, str) or not ALIAS.fullmatch(alias) or alias in aliases
                or not isinstance(account, str) or account not in accounts or item.get("authorized") is not True or item.get("not_exposed") is not True):
            raise Blocked("Invalid or unauthorized credential assignment")
        if item.get("source") not in ("operator", "collaborator"):
            raise Blocked("Credential source must be documented")
        if item["source"] == "collaborator" and item.get("active_replacement_securely_shared") is not True:
            raise Blocked("Collaborator credential confirmation required")
        aliases.add(alias)
    verified = record.get("verified_account_limits") is True
    if (len(accounts) > 1 or concurrency > 2) and not verified:
        raise Blocked("Multiple account allocations and concurrency above two require verified limits")
    if concurrency > 2 and record.get("parallel_performance_reviewed") is not True:
        raise Blocked("Review observed parallel performance before authorizing more than two workers")
    if not verified and set(accounts) != {"shared"}:
        raise Blocked("Unverified credentials must share one account allocation")
    if set(accounts) != {item["account"] for item in assignments}:
        raise Blocked("Unused account allocation")
    for policy in [record, *accounts.values()]:
        if any(type(policy.get(field)) is not int or policy[field] < 0 for field in FIELDS):
            raise Blocked("Attempt and token ceilings must be nonnegative integers")
        for field in ("requests_per_minute", "tokens_per_minute"):
            if field in policy and (type(policy[field]) is not int or policy[field] < 1):
                raise Blocked("Rate ceilings must be positive integers")
        spacing = policy.get("spacing_seconds", 5)
        if type(spacing) not in (int, float) or not (POLICY["minimum_start_spacing_seconds"] if verified else 5) <= spacing < float("inf"):
            raise Blocked("Invalid dispatch spacing")
    for account, policy in accounts.items():
        if account == "global" or not ALIAS.fullmatch(account) or type(policy.get("concurrency", 2)) is not int or not 1 <= policy.get("concurrency", 2) <= concurrency:
            raise Blocked("Invalid account concurrency")
    if verified and (not isinstance(record.get("limit_evidence"), str) or not record["limit_evidence"].strip()):
        raise Blocked("Document the source of verified limits")
    warning = record.get("estimated_cost_warning_usd", 100)
    if type(warning) not in (int, float) or not 0 <= warning < float("inf"):
        raise Blocked("Invalid illustrative cost warning threshold")
    retries = record.get("retries", 0)
    if type(retries) is not int or not 0 <= retries <= 11:
        raise Blocked("Remaining frozen recovery allowance is 11")
    return assignments, accounts, concurrency


def read(path):
    return json.loads(path.read_bytes())


def redacted(reply, keys):
    status, raw, error, headers = reply
    for key in keys:
        secret = key.encode()
        if secret in raw:
            raw = raw.replace(secret, b"[REDACTED]")
            error = "credential_echo"
        headers = {name: value.replace(key, "[REDACTED]") for name, value in headers.items()}
    return status, raw, error, headers


class Collection:
    def __init__(self, slots, directory, record, keys, transport):
        self.slots = {slot["call_id"]: slot for slot in slots}
        self.payloads = FrozenPayloads(slots)
        self.directory = directory
        self.record = record
        self.assignments, self.accounts, self.concurrency = plan(record, len(keys))
        self.keys = keys
        self.transport = transport
        self.stimuli = {row["list_id"]: row for row in rows(RELEASE / "stimuli.csv")}
        self.reserved = defaultdict(Counter)
        self.last = defaultdict(float)
        self.pacing = defaultdict(list)
        self.usage = Counter()
        self.aliases = defaultdict(Counter)
        self.lengths = defaultdict(Counter)
        self.completed = {}
        self.active = {}
        self.unresolved = set()
        self.retries = 0
        self.pause_until = 0
        self.stopped = None
        self.started = time.time()
        self.prior_response_count = 0
        self.round_robin = 0

    def files(self, identity):
        return {name: self.directory / f"{identity}.{name}" for name in
                ("request", "start.json", "response", "transport.json", "finish.json")}

    def reserve(self, start, slot):
        account = start["account"]
        for bucket in ("global", account):
            self.reserved[bucket].update(attempts=1, input=int(slot["prompt_tokens"]),
                                         output=int(slot["max_output_tokens"]))
            self.last[bucket] = max(start["started"], self.last[bucket])
            self.pacing[bucket].append((start["started"], int(slot["prompt_tokens"])+int(slot["max_output_tokens"])))
        self.aliases[start["alias"]]["attempts"] += 1
        self.retries += start["attempt"] == 2

    def accept(self, start, slot, result, received, raw):
        alias = self.aliases[start["alias"]]
        for counters in (alias, self.lengths[slot["document_tokens"]]):
            counters["responses"] += 1
            counters["latency_seconds"] += received["latency_seconds"]
            counters["http_429"] += received["http_status"] == 429
            counters["errors"] += result["classification"] != "valid"
        try:
            usage = json.loads(raw).get("usage", {})
        except (ValueError, AttributeError):
            usage = {}
        if isinstance(usage, dict):
            self.usage.update({k: usage[k] for k in ("prompt_tokens", "completion_tokens")
                               if type(usage.get(k)) is int and usage[k] >= 0})
        if received["transport_error"] in ("timeout", "connection", "tls", "http_protocol") or received["http_status"] is None:
            self.unresolved.add(start["attempt_id"])
            self.stopped = "Ambiguous response or transport failure requires reconciliation"
            return None
        if result["classification"] == "valid":
            choice = json.loads(raw)["choices"][0]
            self.completed[start["trial_id"]] = dict(
                call_id=start["trial_id"], payload_sha256=start["payload_sha256"],
                attempted=True, integrity_ok=True, finish=choice["finish_reason"], text=choice["message"]["content"])
        elif result["classification"] == "retryable_failure" and received["http_status"] == 429 and start["attempt"] == 1:
            delay = retry_wait(received["headers"].get("retry-after"), received["ended"])
            if (not received["headers"].get("retry-after") or delay > POLICY["max_retry_after_seconds"]
                    or not self.record.get("retries") or sum(a["http_429"] for a in self.aliases.values()) >= 3):
                self.stopped = "Rate-limited; review provider response before continuing"
            else:
                self.pause_until = max(self.pause_until, received["ended"] + max(delay, 2 ** start["attempt"]))
                return start["alias"]
        else:
            self.stopped = f"{start['attempt_id']}: {result['classification']}"
        return None

    def replay(self):
        history = defaultdict(list)
        for path in self.directory.glob("*.start.json"):
            start = read(path)
            call = start["trial_id"]
            if call not in self.slots:
                raise Blocked("Archived dispatch outside the authorized suffix")
            history[call].append(start)
        queue = deque()
        for call, slot in self.slots.items():
            retry_alias = None
            for number, start in enumerate(sorted(history[call], key=lambda event: event["attempt"]), 1):
                identity = f"{call}.{number}"
                assignment = next((a for a in self.assignments if a["alias"] == start["alias"]), None)
                if (number > 2 or (number == 2 and retry_alias != start["alias"]) or not assignment
                        or start["account"] != assignment["account"] or start["attempt"] != number
                        or start["attempt_id"] != identity or start["payload_sha256"] != slot["payload_sha256"]):
                    raise Blocked("Archived attempt identity mismatch")
                files = self.files(identity)
                if sha(files["request"].read_bytes()) != slot["payload_sha256"]:
                    raise Blocked("Archived request digest mismatch")
                self.reserve(start, slot)
                if not all(files[name].exists() for name in ("response", "transport.json", "finish.json")):
                    self.unresolved.add(identity)
                    break
                raw, received = files["response"].read_bytes(), read(files["transport.json"])
                result = validate(slot, raw, received, self.stimuli[slot["list_id"]])
                if sha(raw) != received["response_sha256"] or result != read(files["finish.json"]):
                    raise Blocked("Archived response or score mismatch")
                retry_alias = self.accept(start, slot, result, received, raw)
            if not history[call] or retry_alias:
                queue.append((call, len(history[call])+1, retry_alias))
        if self.unresolved:
            self.stopped = "Unresolved dispatch requires reconciliation"
        return queue

    def eligible(self, slot, retry_alias):
        reservation = dict(attempts=1, input=int(slot["prompt_tokens"]), output=int(slot["max_output_tokens"]))
        def fits(bucket, policy):
            if policy.get("tokens_per_minute", float("inf")) < reservation["input"]+reservation["output"]:
                return False
            return all(self.reserved[bucket][field] + value <= policy[field] for field, value in reservation.items())
        if not fits("global", self.record):
            return []
        return [(i, a) for i, a in enumerate(self.assignments)
                if (retry_alias is None or retry_alias == a["alias"]) and fits(a["account"], self.accounts[a["account"]])]

    def rate_ready(self, bucket, policy, slot, now):
        records = sorted((t, n) for t,n in self.pacing[bucket] if t+60 > now)
        # Keep the full on-disk journal, while pruning the in-memory rate window.
        self.pacing[bucket] = records
        used = sum(n for _,n in records)
        need = int(slot["prompt_tokens"])+int(slot["max_output_tokens"])
        ready = now
        for i, (timestamp, tokens) in enumerate(records):
            if (len(records)-i < policy.get("requests_per_minute", float("inf"))
                    and used+need <= policy.get("tokens_per_minute", float("inf"))):
                break
            used -= tokens
            ready = timestamp+60
        return ready

    def progress(self, remaining):
        elapsed = max(time.time()-self.started, 1)
        speed = 60 * (sum(x["responses"] for x in self.aliases.values())-self.prior_response_count) / elapsed
        estimated = (self.reserved["global"]["input"]*.07+self.reserved["global"]["output"]*.20)/1e6
        status = dict(completed=ANCHOR+len(self.completed), total=4284, remaining=remaining,
                      active=[f"{call}.{attempt}" for call, attempt, _ in self.active.values()], concurrency=self.concurrency, aliases=self.aliases,
                      by_length=self.lengths, attempts_per_minute=speed,
                      average_latency=(sum(x["latency_seconds"] for x in self.aliases.values()) /
                                       max(1, sum(x["responses"] for x in self.aliases.values()))),
                      eta_minutes=remaining/speed if speed else None, provider_reported_tokens=self.usage,
                      combined_reported_tokens=dict(input=HISTORICAL_USAGE[0]+self.usage["prompt_tokens"],
                                                    output=HISTORICAL_USAGE[1]+self.usage["completion_tokens"]),
                      illustrative_partner_usd=estimated,
                      estimated_cost_warning=estimated >= self.record.get("estimated_cost_warning_usd", 100),
                      account_reservations={k:self.reserved[k] for k in self.accounts},
                      authorization_remaining={k:self.record[k]-self.reserved["global"][k] for k in FIELDS},
                      unresolved=sorted(self.unresolved), stopped=self.stopped)
        temporary = self.directory / "status.tmp"
        if temporary.exists():
            temporary.unlink()
        write(temporary, status)
        temporary.replace(self.directory / "status.json")
        fd = os.open(self.directory, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        print(json.dumps(status), flush=True)

    async def request(self, slot, start, files, payload, key):
        try:
            answer = await self.transport(payload, key)
            status, raw, error, headers = redacted(answer, self.keys)
            ended = time.time()
            durable_file(files["response"], raw)
            received = dict(http_status=status, transport_error=error, headers=headers,
                            latency_seconds=ended-start["started"], ended=ended, response_sha256=sha(raw))
            write(files["transport.json"], received)
            result = validate(slot, raw, received, self.stimuli[slot["list_id"]])
            write(files["finish.json"], result)
            return self.accept(start, slot, result, received, raw)
        except (Exception, asyncio.CancelledError):
            self.unresolved.add(start["attempt_id"])
            self.stopped = "Worker interrupted or archive validation failed; reconcile dispatch"
            return None

    async def run(self):
        queue = self.replay()
        self.prior_response_count = sum(x["responses"] for x in self.aliases.values())
        next_update = 0
        try:
            while queue or self.active:
                if time.time() >= next_update:
                    self.progress(len(self.slots)-len(self.completed))
                    next_update = time.time()+15
                for task, (call, attempt, _) in list(self.active.items()):
                    if task.done():
                        del self.active[task]
                        alias = task.result()
                        if alias:
                            queue.appendleft((call, attempt+1, alias))
                        self.progress(len(self.slots)-len(self.completed))
                if self.stopped or not queue:
                    if not self.active:
                        break
                    await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                    continue
                call, attempt, retry_alias = queue[0]
                slot = self.slots[call]
                choices = self.eligible(slot, retry_alias)
                if not choices or (attempt == 2 and self.retries >= self.record.get("retries", 0)):
                    self.stopped = "Authorized or account budget has been exhausted"
                    continue
                active = Counter(a for _, _, a in self.active.values())
                choices = [(index, a) for index, a in choices if active[a["account"]] < self.accounts[a["account"]].get("concurrency", 2)]
                if len(self.active) >= self.concurrency or not choices:
                    await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                    continue
                now = time.time()
                # A throttled request waits globally and retains its original alias.
                earliest = max(self.pause_until, self.last["global"]+self.record.get("spacing_seconds", 5),
                               self.rate_ready("global", self.record, slot, now))
                available = [(max(earliest, self.last[a["account"]]+self.accounts[a["account"]].get("spacing_seconds", 5),
                                  self.rate_ready(a["account"], self.accounts[a["account"]], slot, now)),
                              (index-self.round_robin) % len(self.keys), index, a) for index, a in choices]
                when, _, index, assignment = min(available)
                if when > now:
                    if self.active:
                        await asyncio.wait(self.active, timeout=min(15,when-now), return_when=asyncio.FIRST_COMPLETED)
                    else:
                        await asyncio.sleep(min(15,when-now))
                    continue
                identity = f"{call}.{attempt}"
                files = self.files(identity)
                payload = self.payloads[call]
                if files["request"].exists():
                    if files["request"].read_bytes() != payload or any(p.exists() for n,p in files.items() if n!="request"):
                        raise Blocked("Unreconciled partial archive")
                else:
                    durable_file(files["request"], payload)
                start = dict(attempt_id=identity, attempt=attempt, trial_id=call, started=time.time(),
                             alias=assignment["alias"], account=assignment["account"],
                             payload_sha256=slot["payload_sha256"], manifest_sha256=MANIFEST_SHA,
                             manifest_version=slot["version"], document_id=slot["document_id"],
                             document_tokens=slot["document_tokens"], list_id=slot["list_id"],
                             seed=slot["filler_seed"], model=json.loads(payload)["model"],
                             document_sha256=slot["document_sha256"], prompt_sha256=slot["rendered_prompt_sha256"])
                write(files["start.json"], start)
                self.reserve(start, slot)
                queue.popleft()
                self.round_robin = (index+1) % len(self.keys)
                task = asyncio.create_task(self.request(slot,start,files,payload,self.keys[index]))
                self.active[task] = (call, attempt, assignment["account"])
        finally:
            if self.active:
                await asyncio.gather(*self.active, return_exceptions=True)
                self.active.clear()
            self.progress(len(self.slots)-len(self.completed))
        return self.completed


def prior_archive():
    from controlled_restart import DEST, SUFFIX, inventory, checked_prefix
    all_slots, _, initial = inventory()
    checked_prefix(all_slots)
    verify_prefix(additional_archives=(ARCHIVE,))
    batch = summary(BATCH, FIRST, LIMIT)
    if batch["attempts"] != 500 or batch["results"] != {"valid": 500} or batch["usage"] != {
        "prompt_tokens": 124724408, "completion_tokens": 4254
    }:
        raise Blocked("The 586-trial checkpoint has changed")
    historical = list(initial)
    for i, slot in enumerate(all_slots[:ANCHOR-27]):
        folder = SUFFIX if i < 8 else DEST if i < 59 else BATCH
        attempt = 2 if i == 8 else 1
        response = read(folder / f"{slot['call_id']}.{attempt}.response")
        choice = response["choices"][0]
        historical.append(dict(call_id=slot["call_id"], payload_sha256=slot["payload_sha256"],
                               attempted=True, integrity_ok=True, finish=choice["finish_reason"],
                               text=choice["message"]["content"]))
    if len({row["call_id"] for row in historical}) != ANCHOR:
        raise Blocked("Duplicate historical trial")
    return historical, scoring_slots(all_slots[ANCHOR-27:])


def finish_analysis(historical, completed, directory):
    import subprocess
    import sys
    roster = [r["call_id"] for r in rows(RELEASE / "trial_manifest.csv")]
    receipts = {r["call_id"]: r for r in historical}
    if set(receipts) & completed.keys() or set(receipts) | completed.keys() != set(roster):
        raise Blocked("Completion analysis requires 4,284 unique verified receipts")
    receipts.update(completed)
    source = directory / "all_receipts.jsonl"
    data = "".join(json.dumps(receipts[key]) + "\n" for key in roster).encode()
    if not source.exists():
        durable_file(source, data)
    elif source.read_bytes() != data:
        raise Blocked("Completion receipt changed")
    output = directory / "frozen-analysis"
    if not output.exists():
        with tempfile.TemporaryDirectory(prefix="analysis-", dir=directory) as temporary:
            staged = Path(temporary) / "frozen"
            subprocess.run([sys.executable, str(RELEASE / "analyze.py"), str(source), str(staged)], check=True)
            staged.rename(output)
    if not all((output / item).is_file() for item in ("trial_scores.csv", "list_cells.csv", "estimates.json", "seven_length_outcomes.png")):
        raise Blocked("Incomplete frozen analysis output")
    if not (output / "completion_diagnostics.json").exists():
        subprocess.run([sys.executable, str(Path(__file__).with_name("parallel_diagnostics.py")), str(output)], check=True)


async def live_transport(payload, key):
    return await asyncio.to_thread(send, payload, key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    if args.authorization:
        from subprocess import run
        if run(["git", "-C", str(ROOT), "check-ignore", "--", str(ROOT / "auth.json")],
               capture_output=True).returncode != 0:
            raise Blocked("Credential file must be excluded from Git")
    os.umask(0o077)
    historical, slots = prior_archive()
    keys = credentials(ROOT / "auth.json")
    if not args.authorization:
        payloads = FrozenPayloads(slots)
        for slot in slots:
            payloads[slot["call_id"]]
        print(json.dumps(dict(verified=len(historical), remaining=len(slots), next_trial=slots[0]["call_id"],
                              configured_credentials=len(keys),
                              planned_input=sum(int(s["prompt_tokens"]) for s in slots),
                              reserved_output=sum(int(s["max_output_tokens"]) for s in slots))))
        return
    from controlled_restart import CONFIG
    if CONFIG["endpoint"] != ENDPOINT:
        raise Blocked("Endpoint mismatch")
    record = read(args.authorization)
    plan(record, len(keys))
    ARCHIVE.mkdir(mode=0o700, exist_ok=True)
    if ARCHIVE.is_symlink() or ARCHIVE.stat().st_uid != os.getuid() or ARCHIVE.stat().st_mode & 0o077:
        raise Blocked("Unsafe parallel archive")
    with os.fdopen(os.open(ARCHIVE / "lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        binding = ARCHIVE / "authorization.sha256"
        digest = sha(json.dumps(record, sort_keys=True).encode())
        if not binding.exists():
            durable_file(binding, digest.encode())
        elif binding.read_text() != digest:
            raise Blocked("Existing archive is bound to a different authorization")
        collector = Collection(slots, ARCHIVE, record, keys, live_transport)
        asyncio.run(collector.run())
        if collector.stopped:
            raise Blocked(collector.stopped)
        # Verify the physical archive again after the workers have drained.
        audit = Collection(slots, ARCHIVE, record, keys, live_transport)
        if audit.replay() or audit.stopped or audit.completed != collector.completed:
            raise Blocked("Final independent replay did not close the manifest")
        finish_analysis(historical, audit.completed, ARCHIVE)


if __name__ == "__main__":
    try:
        main()
    except (Blocked, OSError, ValueError) as exc:
        # Operational errors have controlled messages. Avoid exposing arbitrary input.
        raise SystemExit(str(exc) if isinstance(exc, Blocked) else "Collection configuration or filesystem error") from None
