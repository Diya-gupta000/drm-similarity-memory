#!/usr/bin/env python3
"""Offline-qualified bounded collection of the frozen v0.1.1 suffix."""
import argparse
import asyncio
from collections import Counter, defaultdict, deque
import fcntl
import json
import os
from pathlib import Path
from email.utils import parsedate_to_datetime
import re
import stat
import subprocess
import time

from controlled_restart import ENDPOINT, FrozenPayloads, PROTECTED, ROOT, Blocked, durable_file, sha, validate, write, send
from next_500 import BATCH, FIRST, LIMIT, prepare as verify_prefix
from summarize_controlled_restart import summary
from initial_batch import MANIFEST_SHA, RELEASE, rows
from resume_experiment import scoring_slots
from collector_v1 import retry_wait, POLICY

ARCHIVE = PROTECTED / "raw_responses/51-v011-parallel"
ANCHOR = 586
RECOVERY_TRIAL = "flag-16000-s2-critical_lure"
CONNECTION_RECOVERY_TRIALS = ("whistle-512000-s1-studied_word", "lamp-512000-s3-studied_word")
OVERNIGHT_TRIAL = "river-256000-s3-studied_word"
RATE_LIMIT_TRIAL = "soft-16000-s2-unrelated_foil"
OVERNIGHT_CAPS = {"attempts": 2, "input": 1537000, "output": 512,
                  "failure_limit": 3, "max_backoff_seconds": 120}

HISTORICAL_USAGE = (140096168, 5106)
FIELDS = ("attempts", "input", "output")
ALIAS = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}")


BATTERY_PAUSE_PERCENT = 20
BATTERY_RESUME_PERCENT = 30
POWER_CHECK_INTERVAL = 15
RATE_LIMIT_BACKOFF_CAP = 1800
RATE_LIMIT_RESET_SUCCESSES = 5
RATE_LIMIT_STOP_COUNT = 3
RATE_LIMIT_MANUAL_STOP = "Three HTTP 429 responses without sustained recovery; manual review required"
MANUAL_429_ATTEMPT = "flag-16000-s3-recall.1"
REPLACEMENT_SLOTS = (1493, 1494, 1633, 1634, 3205, 4143, 4180, 4244)
REPLACEMENT_REVIEW = PROTECTED / "validation_logs/51-v011-pre-send-replacement-review-2026-12-07"


def mac_power_status():
    try:
        result = subprocess.run(
            ["/usr/sbin/ioreg", "-r", "-c", "AppleSmartBattery", "-w0"],
            capture_output=True, text=True, check=True, timeout=3)
        external, = re.findall(r'^\s*"ExternalConnected" = (Yes|No)$', result.stdout, re.M)
        current, = re.findall(r'^\s*"CurrentCapacity" = (\d+)$', result.stdout, re.M)
        maximum, = re.findall(r'^\s*"MaxCapacity" = (\d+)$', result.stdout, re.M)
        current, maximum = int(current), int(maximum)
        if 0 <= current <= maximum and maximum > 0:
            return external == "Yes", 100 * current / maximum
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None



def rate_limit_wait(initial, streak, start):
    interval = min(RATE_LIMIT_BACKOFF_CAP, initial * 2 ** (streak - 1))
    # Seed jitter from immutable attempt data so replay reconstructs the deadline.
    sample = sha(f"{start['attempt_id']}:{start['started']}".encode())[:8]
    jitter = int(sample, 16) % (min(30, interval // 10) + 1)
    return min(RATE_LIMIT_BACKOFF_CAP, interval + jitter)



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


def validate_exposure_exception(record, assignments, accounts, concurrency, keys):
    exception = record["credential_exposure_exception"]
    if (not isinstance(exception, dict)
            or not isinstance(exception.get("account_owner"), str)
            or not exception["account_owner"].strip()
            or exception.get("ownership_basis") != "self_attested"
            or exception.get("owner_authorizes_use") is not True
            or exception.get("owner_accepts_exposure_risk") is not True):
        raise Blocked("Local account-owner authorization and exposure-risk attestation required")
    if (set(accounts) != {"shared"} or concurrency != 2
            or record.get("verified_account_limits") is not False
            or record.get("retries") != 11
            or record.get("estimated_cost_warning_usd", 100) != 100):
        raise Blocked("Exposure exception requires the approved shared account and collection limits")
    for limits in (record, accounts["shared"]):
        if (tuple(limits.get(field) for field in FIELDS) != (3709, 955851576, 261304)
                or limits.get("spacing_seconds") != 5 or limits.get("concurrency") != 2):
            raise Blocked("Exposure exception requires the approved shared account and collection limits")
    if not any(item.get("not_exposed") is False for item in assignments):
        raise Blocked("Exposure exception requires a reported exposed credential")
    if not keys or exception.get("ordered_credential_sha256") != [sha(key.encode()) for key in keys]:
        raise Blocked("Exposure attestation must bind the configured credentials in assignment order")


def recovery_key():
    path = ROOT / ".env"
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
            raise Blocked("Recovery credential source must be an owner-only 0600 regular file")
        entries = re.findall(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)", source.read())
    if len(entries) != 1:
        raise Blocked("Recovery requires exactly one credential in .env")
    key = entries[0].strip().strip("\"'")
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Invalid recovery credential configuration")
    return [key]


def plan(record, count, *, keys=None):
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
    recovery = record.get("slot_587_recovery")
    if "slot_587_recovery" in record:
        if (not isinstance(recovery, dict) or count != 1 or not keys or len(keys) != 1
                or recovery.get("credential_sha256") != sha(keys[0].encode())
                or recovery.get("owner_authorization_basis") != "reported_specific_owner_confirmation"
                or recovery.get("credential_source") != "repository_dotenv"
                or recovery.get("exposure_status") != "unverified"
                or "credential_exposure_exception" in record
                or set(accounts) != {"shared"} or record.get("verified_account_limits") is not False
                or concurrency != 2 or record.get("retries") != 11
                or record.get("estimated_cost_warning_usd") != 100):
            raise Blocked("Invalid one-time slot 587 recovery authorization")
        for limits in (record, accounts["shared"]):
            if (tuple(limits.get(field) for field in FIELDS) != (3709, 955851576, 261304)
                    or limits.get("concurrency") != 2 or limits.get("spacing_seconds") != 5):
                raise Blocked("Slot 587 recovery must preserve the original shared limits")
    if "connection_recovery" in record:
        connection = record["connection_recovery"]
        if (not recovery or not isinstance(connection, dict)
                or connection.get("duplicate_usage_and_billing_accepted") is not True
                or connection.get("replacement_attempts_authorized") is not True
                or not isinstance(connection.get("original_artifact_sha256"), dict)
                or set(connection["original_artifact_sha256"]) != set(CONNECTION_RECOVERY_TRIALS)):
            raise Blocked("Explicit one-time authorization for both connection recoveries required")
    if "overnight_recovery" in record:
        overnight = record["overnight_recovery"]
        if (not record.get("connection_recovery") or not isinstance(overnight, dict)
                or overnight.get("slot_903_replacement_authorized") is not True
                or overnight.get("slot_903_duplicate_usage_accepted") is not True
                or not isinstance(overnight.get("slot_903_artifacts"), dict)):
            raise Blocked("Slot 903 requires separate owner authorization for duplicate usage")
        if "automatic" in overnight:
            auto = overnight["automatic"]
            if (not isinstance(auto, dict) or auto.get("owner_authorized") is not True
                    or type(auto.get("duplicate_usage_accepted")) is not bool
                    or any(type(auto.get(k)) is not int or not 1 <= auto[k] <= cap
                           for k, cap in OVERNIGHT_CAPS.items())):
                raise Blocked("Invalid or unauthorized automatic recovery budget")
    if "skip_revisit" in record:
        skip = record["skip_revisit"]
        if (not record.get("connection_recovery") or "overnight_recovery" in record
                or not isinstance(skip, dict) or skip.get("unattempted_only_authorized") is not True
                or not isinstance(skip.get("slot_903_artifacts"), dict)):
            raise Blocked("Skip-and-revisit needs a bound authorization for unattempted slots only")
    if "network_clearance" in record:
        clearance = record["network_clearance"]
        if (not record.get("skip_revisit") or not isinstance(clearance, dict)
                or clearance.get("unattempted_only") is not True
                or set(clearance.get("incident_attempts", {})) != {
                    "pen-64000-s2-unrelated_foil.1", "thief-256000-s1-critical_lure.1",
                    "bread-128000-s1-unrelated_foil.1", "spider-32000-s1-studied_word.1"}
                or not isinstance(clearance.get("stop_status_sha256"), str)):
            raise Blocked("Network clearance must bind the original four-attempt incident")
    for field in ("provider_clearance", "subsequent_provider_clearance"):
        if field not in record:
            continue
        clearance = record[field]
        if (not record.get("network_clearance") or not isinstance(clearance, dict)
                or not (clearance.get("access_confirmed") is True
                        or (clearance.get("access_confirmed") is False
                            and clearance.get("reported_support_resume") is True))
                or clearance.get("unattempted_only_authorized") is not True
                or not isinstance(clearance.get("evidence"), str) or not clearance["evidence"].strip()
                or clearance.get("concurrency") != 1
                or type(clearance.get("spacing_seconds")) is not int
                or clearance["spacing_seconds"] < (30 if field == "subsequent_provider_clearance" else 15)
                or type(clearance.get("not_before_unix")) is not int
                or not isinstance(clearance.get("attempt_artifacts"), dict)
                or not isinstance(clearance.get("stop_status_sha256"), str)):
            raise Blocked("Provider access and the unattempted-only rate-limit clearance must be confirmed")
        for field in ("requests_per_minute", "tokens_per_minute"):
            if field in clearance and (type(clearance[field]) is not int or clearance[field] < 1):
                raise Blocked("Invalid provider pace ceiling")
    if "subsequent_provider_clearance" in record:
        attempt = record["subsequent_provider_clearance"].get("attempt_id")
        if (not record.get("provider_clearance") or not record.get("reachability_resume")
                or not isinstance(attempt, str)
                or not re.fullmatch(r"[a-z0-9_.-]+\.1", attempt)
                or attempt == RATE_LIMIT_TRIAL + ".1"):
            raise Blocked("Subsequent clearance must bind one distinct first-pass rejection")
    if "bounded_429" in record:
        cooldown = record["bounded_429"]
        if (not record.get("provider_clearance") or not isinstance(cooldown, dict)
                or cooldown.get("owner_authorized") is not True
                or type(cooldown.get("minimum_seconds")) is not int or cooldown["minimum_seconds"] < 120
                or (cooldown.get("one_cooldown_only") is not True
                    and not (record.get("subsequent_provider_clearance") and count == 1
                             and cooldown.get("one_cooldown_only") is not True
                             and cooldown.get("exponential_backoff") is True
                             and cooldown.get("future_recovery_permitted") is True
                             and isinstance(cooldown.get("evidence"), str) and cooldown["evidence"].strip()
                             and cooldown["minimum_seconds"] <= RATE_LIMIT_BACKOFF_CAP))):
            raise Blocked("Bounded 429 cooldown requires explicit operational approval")
        if cooldown.get("exponential_backoff") is True:
            initial = cooldown.get("initial_stop")
            if (cooldown.get("one_cooldown_only") is True or not isinstance(initial, dict)
                    or initial.get("attempt_id") != "doctor-32000-s3-critical_lure.1"
                    or type(initial.get("not_before_unix")) is not int
                    or not isinstance(initial.get("attempt_artifacts"), dict)
                    or not isinstance(initial.get("stop_status_sha256"), str)):
                raise Blocked("Automatic recovery requires clearance for the December 5 stop")
    if "replacement_batch" in record:
        batch = record["replacement_batch"]
        if (not record.get("manual_429_clearance") or count != 1
                or not isinstance(batch, dict) or batch.get("authorized") is not True
                or batch.get("slots") != list(REPLACEMENT_SLOTS)
                or not isinstance(batch.get("pending_batch_sha256"), str)):
            raise Blocked("Invalid approval for the eight staged pre-send replacements")
    if "manual_429_clearance" in record:
        manual = record["manual_429_clearance"]
        if (not record.get("bounded_429", {}).get("exponential_backoff")
                or not isinstance(manual, dict)
                or manual.get("attempt_id") != MANUAL_429_ATTEMPT
                or manual.get("reported_support_resume") is not True
                or manual.get("unattempted_only_authorized") is not True
                or not isinstance(manual.get("evidence"), str) or not manual["evidence"].strip()
                or type(manual.get("spacing_seconds")) is not int or manual["spacing_seconds"] < 90
                or type(manual.get("minimum_seconds")) is not int
                or not 600 <= manual["minimum_seconds"] <= RATE_LIMIT_BACKOFF_CAP
                or type(manual.get("not_before_unix")) is not int
                or not isinstance(manual.get("attempt_artifacts"), dict)
                or not isinstance(manual.get("stop_status_sha256"), str)):
            raise Blocked("Invalid one-time clearance for the three-429 stop")
    if "reachability_resume" in record or "reachability_resume" in record.get("bounded_429", {}):
        cooldown = record.get("bounded_429", {})
        resume = record.get("reachability_resume", cooldown.get("reachability_resume"))
        if (not record.get("provider_clearance") or not record.get("network_clearance")
                or ("reachability_resume" in record and "reachability_resume" in cooldown)
                or not isinstance(resume, dict) or resume.get("unattempted_only_authorized") is not True
                or not isinstance(resume.get("stop_status_sha256"), str)
                or not isinstance(resume.get("probe_sha256"), dict)
                or len(resume["probe_sha256"]) != 6):
            raise Blocked("Network-stop clearance requires the original six probe records")
    aliases = set()
    has_exception = "credential_exposure_exception" in record
    for item in assignments:
        if not isinstance(item, dict):
            raise Blocked("Invalid credential assignment")
        alias, account = item.get("alias"), item.get("account")
        if (not isinstance(alias, str) or not ALIAS.fullmatch(alias) or alias in aliases
                or not isinstance(account, str) or account not in accounts or item.get("authorized") is not True):
            raise Blocked("Invalid or unauthorized credential assignment")
        exposed_under_exception = has_exception and item.get("not_exposed") is False
        if recovery and (alias != "legacy" or item.get("not_exposed", False) is not None
                         or item.get("source") != "historical_local_configuration"):
            raise Blocked("Invalid legacy credential assignment")
        if recovery:
            aliases.add(alias)
            continue
        if item.get("not_exposed") is not True and not exposed_under_exception:
            raise Blocked("Invalid or unauthorized credential assignment")
        if item.get("source") not in ("operator", "collaborator"):
            raise Blocked("Credential source must be documented")
        if (item["source"] == "collaborator" and not exposed_under_exception
                and item.get("active_replacement_securely_shared") is not True):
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
    if has_exception:
        validate_exposure_exception(record, assignments, accounts, concurrency, keys)
    return assignments, accounts, concurrency


def read_authorization(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise Blocked("Authorization must be a regular file")
        record = json.load(source)
        if (("credential_exposure_exception" in record or "slot_587_recovery" in record)
                and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600)):
            raise Blocked("Exposure attestation must use an owner-only 0600 authorization file")
    return record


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


def probe_nvidia():
    """Unauthenticated HTTPS to the same origin, without redirects or inference."""
    try:
        result = subprocess.run(
            ["/usr/bin/curl", "--disable", "--noproxy", "*", "--max-time", "8",
             "--connect-timeout", "5", "--head", "--silent", "--output", "/dev/null",
             "--write-out", "%{http_code} %{time_namelookup} %{time_connect} %{time_appconnect}",
             "https://integrate.api.nvidia.com/"],
            capture_output=True, text=True, timeout=10, check=False)
        status, dns, tcp, tls = result.stdout.split()
        status = int(status)
        return dict(http_status=status if result.returncode == 0 and 200 <= status <= 599 else None,
                    curl_exit=result.returncode, dns_seconds=float(dns), tcp_seconds=float(tcp),
                    tls_seconds=float(tls))
    except subprocess.TimeoutExpired:
        return dict(http_status=None, probe_error="subprocess_timeout")
    except (OSError, ValueError):
        return dict(http_status=None, probe_error="probe_execution_or_output")


class Collection:
    def __init__(self, slots, directory, record, keys, transport, *, network_probe=None, power_probe=None):
        self.slots = {slot["call_id"]: slot for slot in slots}
        self.payloads = FrozenPayloads(slots)
        self.directory = directory
        self.manual_429_clearance = record.get("manual_429_clearance")
        self.replacement_batch = record.get("replacement_batch")
        self.replacement_attempts = {}
        self.record = {k: v for k, v in record.items() if k not in
                       ("manual_429_clearance", "replacement_batch")}
        self.assignments, self.accounts, self.concurrency = plan(record, len(keys), keys=keys)
        self.recovery = record.get("slot_587_recovery")
        self.connection_recovery = record.get("connection_recovery")
        self.overnight = record.get("overnight_recovery", {})
        self.automatic = self.overnight.get("automatic")
        self.skip_revisit = record.get("skip_revisit")
        self.network_clearance = record.get("network_clearance")
        self.provider_clearance = record.get("provider_clearance")
        self.subsequent_clearance = record.get("subsequent_provider_clearance")
        self.bounded_429 = record.get("bounded_429")
        self.rate_limit_interval = None
        self.manually_cleared_429 = None
        self.cooldown_attempt = None
        self.cooldown_failures = set()
        self.rate_limit_streak = 0
        self.rate_limit_successes = 0
        self.cooldown_resumed_attempt = None
        self.provider_cooldown_until = None
        self.probe_start_index = 0
        self.dispatch_policy = record
        for clearance in filter(None, (self.provider_clearance, self.subsequent_clearance,
                                       self.manual_429_clearance)):
            self.concurrency = 1
            self.dispatch_policy = dict(self.dispatch_policy)
            spacing = clearance["spacing_seconds"]
            self.dispatch_policy["spacing_seconds"] = max(self.dispatch_policy["spacing_seconds"], spacing)
            shared = dict(self.accounts["shared"], concurrency=1)
            shared["spacing_seconds"] = max(shared["spacing_seconds"], spacing)
            for field in ("requests_per_minute", "tokens_per_minute"):
                if field in clearance:
                    ceiling = clearance[field]
                    self.dispatch_policy[field] = min(self.dispatch_policy.get(field, ceiling), ceiling)
                    shared[field] = min(shared.get(field, ceiling), ceiling)
            self.accounts = {"shared": shared}
        self.power_probe = power_probe
        status = directory / "status.json"
        self.battery_paused = bool(power_probe and status.is_file()
                                   and read(status).get("battery_paused") is True)
        self.power_wait_reason = None
        self.power_status = None
        self.network_probe = network_probe or probe_nvidia
        self.network_pending = set()
        self.probe_history = []
        self.network_backoff_until = None
        self.started_slots = set()
        self.first_pass_results = {}
        self.deferred = {}
        self.automatic_reserved = Counter()
        self.transient_failures = 0
        self.unknown_outcomes = set()
        self.last_success = None
        self.retry_reasons = {}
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
        self.started_slots.add(start["trial_id"])
        account = start["account"]
        for bucket in ("global", account):
            self.reserved[bucket].update(attempts=1, input=int(slot["prompt_tokens"]),
                                         output=int(slot["max_output_tokens"]))
            self.last[bucket] = max(start["started"], self.last[bucket])
            self.pacing[bucket].append((start["started"], int(slot["prompt_tokens"])+int(slot["max_output_tokens"])))
        self.aliases[start["alias"]]["attempts"] += 1
        self.retries += start["attempt"] == 2
        if start.get("automatic_recovery"):
            self.automatic_reserved.update(attempts=1, input=int(slot["prompt_tokens"]),
                                           output=int(slot["max_output_tokens"]))

    def automatic_retry(self, start, result, received, raw):
        status, error = received["http_status"], received["transport_error"]
        ambiguous = error in ("connection", "timeout", "tls", "http_protocol") or status in (500, 502, 503, 504)
        if ambiguous:
            self.unknown_outcomes.add(start["attempt_id"])
        if (not self.automatic or not start.get("overnight_policy")
                or status is not None and 400 <= status < 500 and status != 429):
            return None
        if not (error == "presend" or status == 429 and not error or ambiguous):
            return None
        self.transient_failures += 1
        if (start["attempt"] != 1 or error in ("tls", "http_protocol", "credential_echo")
                or ambiguous and not self.automatic["duplicate_usage_accepted"]
                or re.search(rb"quota|billing|payment|overage|insufficient[_ ]fund|credit.limit",
                             raw + received["headers"].get("warning", "").encode(), re.I)
                or result["classification"] in ("billing_or_quota_warning", "quota_or_billing_signal")):
            return None
        header = received["headers"].get("retry-after")
        if status == 429 and not header:
            return None
        try:
            provider_delay = (int(header) if header.isdecimal()
                              else parsedate_to_datetime(header).timestamp() - received["ended"]) if header else 0
        except (ValueError, OverflowError, TypeError, AttributeError):
            return None
        seconds = max(provider_delay, 10 * 2 ** (start["attempt"] - 1)
                      + int(sha(start["attempt_id"].encode())[:4], 16) % 6)
        if seconds > self.automatic["max_backoff_seconds"]:
            return None
        self.pause_until = max(self.pause_until, received["ended"] + seconds)
        self.retry_reasons[start["trial_id"]] = True
        return start["alias"]

    def record_first_pass(self, start, *, ended, failed):
        self.first_pass_results[start["attempt_id"]] = (ended, failed)

    def widespread_first_pass_failure(self):
        recent = deque(maxlen=10)
        incident = self.network_clearance["incident_attempts"] if self.network_clearance else {}
        observed_outages = {attempt for probe in self.probe_history if probe["http_status"] is None
                            for attempt in probe["attempts"]}
        outcomes = (value for identity, value in self.first_pass_results.items()
                    if identity not in incident and identity not in observed_outages
                    and identity not in self.cooldown_failures)
        for _, failed in sorted(outcomes):
            recent.append(failed)
            if sum(recent) >= 3:
                return True
        return False

    def defer_first_pass(self, start, received, classification, *, unknown):
        identity = start["attempt_id"]
        self.unresolved.add(identity)
        if unknown:
            self.unknown_outcomes.add(identity)
        self.deferred[identity] = dict(
            trial_id=start["trial_id"], attempt_id=identity, payload_sha256=start["payload_sha256"],
            provider_outcome=("unknown" if unknown else "not_sent" if received["transport_error"] == "presend"
                              else "response_received" if received["http_status"] == 200 else "rejected"),
            http_status=received["http_status"], transport_error=received["transport_error"],
            classification=classification)
        if start.get("skip_revisit"):
            new_presend = self.network_clearance and start.get("network_recovery") and received["transport_error"] == "presend"
            if self.network_clearance and start.get("network_recovery") and received["transport_error"] in (
                    "presend", "connection", "timeout"):
                self.network_pending.add(identity)
            if not new_presend:
                self.record_first_pass(start, ended=received["ended"], failed=True)

    def load_network_probes(self):
        self.probe_history = []
        for index, path in enumerate(sorted(self.directory.glob("network-probe-*.json")), 1):
            event = read(path)
            if (path.name != f"network-probe-{index:06d}.json" or event.get("sequence") != index
                    or type(event.get("tested_unix")) not in (int, float)
                    or type(event.get("reachable")) is not bool
                    or not isinstance(event.get("attempts"), list)
                    or not all(isinstance(attempt, str) for attempt in event["attempts"])):
                raise Blocked("Network probe journal is inconsistent")
            self.probe_history.append(event)

    async def check_network(self):
        current_probes = self.probe_history[self.probe_start_index:]
        if current_probes and current_probes[-1].get("http_status") in (429, 503):
            self.stopped = "Archived probe restriction requires provider review"
            return False
        failed = 0
        for event in reversed(current_probes):
            if event["reachable"]:
                break
            failed += 1
        now = time.time()
        recovered_incidents = sum(e["reachable"] and bool(e["attempts"]) and e["tested_unix"] >= now-3600
                                  for e in self.probe_history)
        if recovered_incidents >= 6 and self.network_pending:
            self.stopped = "Repeated network interruptions require review"
            return False
        while failed < 6:
            if failed:
                delay = min(60, 5 * 2 ** (failed-1))
                since = self.probe_history[-1]["tested_unix"]
                self.network_backoff_until = since + delay
                self.progress(len(self.slots)-len(self.completed))
                await asyncio.sleep(max(0, self.network_backoff_until-time.time()))
            result = await asyncio.to_thread(self.network_probe)
            probe = result if isinstance(result, dict) else {"http_status": result}
            status = probe["http_status"]
            index = len(self.probe_history) + 1
            reachable = status is not None and 200 <= status < 500 and status != 429
            event = dict(sequence=index, tested_unix=time.time(), reachable=reachable,
                         http_status=status, attempts=sorted(self.network_pending),
                         diagnostics={k: v for k,v in probe.items() if k != "http_status"})
            write(self.directory / f"network-probe-{index:06d}.json", event)
            self.probe_history.append(event)
            self.network_backoff_until = None
            if status in (429, 503):
                self.stopped = f"NVIDIA reachability probe returned HTTP {status}; review provider limits or availability"
                return False
            if reachable:
                self.network_pending.clear()
                if self.widespread_first_pass_failure():
                    self.stopped = "Three first-pass failures among ten outcomes"
                    return False
                return True
            failed += 1
        self.stopped = "NVIDIA HTTPS reachability did not recover within six probes"
        return False

    def cooldown_429(self, start, result, received, raw):
        if not (start.get("bounded_429") and self.bounded_429 and received["http_status"] == 429):
            return False
        if (received["transport_error"] is not None or result["classification"] != "retryable_failure"
                or re.search(rb"quota|billing|payment|overage|insufficient[_ ]fund|credit.limit",
                             raw + received["headers"].get("warning", "").encode(), re.I)):
            return False
        exponential = self.bounded_429.get("exponential_backoff") is True
        if not exponential and self.cooldown_attempt is not None:
            self.stopped = "Repeated HTTP 429 after one bounded cooldown"
            self.defer_first_pass(start, received, result["classification"], unknown=False)
            return True
        header = received["headers"].get("retry-after")
        try:
            if header is None:
                delay = 0
            elif header.isascii() and header.isdecimal():
                delay = int(header)
            else:
                delay = parsedate_to_datetime(header).timestamp() - received["ended"]
        except (ValueError, TypeError, OverflowError, AttributeError):
            self.stopped = "Unusable provider Retry-After; review before dispatch"
            self.defer_first_pass(start, received, result["classification"], unknown=False)
            return True
        self.cooldown_attempt = start["attempt_id"]
        self.cooldown_failures.add(self.cooldown_attempt)
        interval = self.rate_limit_interval or self.bounded_429["minimum_seconds"]
        if exponential:
            self.rate_limit_streak += 1
            self.rate_limit_successes = 0
            if self.rate_limit_streak >= RATE_LIMIT_STOP_COUNT:
                self.stopped = RATE_LIMIT_MANUAL_STOP
                self.defer_first_pass(start, received, result["classification"], unknown=False)
                return True
            interval = rate_limit_wait(interval, self.rate_limit_streak, start)
        self.provider_cooldown_until = received["ended"] + max(interval, delay)
        self.pause_until = max(self.pause_until, self.provider_cooldown_until)
        # Keep the failure archived and deferred. It is accounted for by the
        # dedicated provider limit, not the independent-failure threshold.
        self.defer_first_pass(start, received, result["classification"], unknown=False)
        return True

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
        if start.get("bounded_429") and self.bounded_429 and self.bounded_429.get("exponential_backoff"):
            if (self.cooldown_attempt and self.provider_cooldown_until is not None
                    and start["started"] >= self.provider_cooldown_until):
                self.cooldown_resumed_attempt = self.cooldown_attempt
            if result["classification"] == "valid":
                self.rate_limit_successes += 1
                if self.rate_limit_successes >= RATE_LIMIT_RESET_SUCCESSES:
                    self.rate_limit_streak = 0
            else:
                self.rate_limit_successes = 0
        if self.cooldown_429(start, result, received, raw):
            return None
        if start.get("skip_revisit"):
            status, error = received["http_status"], received["transport_error"]
            can_skip = ((status is None and error in ("presend", "connection", "timeout"))
                        or (error is None and status in (408, 500, 502, 503, 504))
                        or (error is None and status == 200
                            and result["classification"] in ("invalid_format", "output_limited")))
            restricted = (result["classification"] in ("billing_or_quota_warning", "quota_or_billing_signal")
                          or re.search(rb"quota|billing|payment|overage|insufficient[_ ]fund|credit.limit",
                                       raw + received["headers"].get("warning", "").encode(), re.I))
            if can_skip and not restricted:
                self.defer_first_pass(start, received, result["classification"],
                                      unknown=status != 200 and error != "presend")
                return None
            if result["classification"] != "valid":
                self.stopped = f"{start['attempt_id']}: {result['classification']}"
                self.defer_first_pass(start, received, result["classification"],
                                      unknown=status is None or status == 202 or status >= 500)
                return None
            self.record_first_pass(start, ended=received["ended"], failed=False)
        retry = self.automatic_retry(start, result, received, raw)
        if retry:
            return retry
        if received["transport_error"] in ("timeout", "connection", "tls", "http_protocol") or (
                received["http_status"] is None and received["transport_error"] != "presend"):
            self.unresolved.add(start["attempt_id"])
            self.stopped = "Ambiguous response or transport failure requires reconciliation"
            return None
        if result["classification"] == "valid":
            self.last_success = max(self.last_success or 0, received["ended"])
            choice = json.loads(raw)["choices"][0]
            self.completed[start["trial_id"]] = dict(
                call_id=start["trial_id"], payload_sha256=start["payload_sha256"],
                attempted=True, integrity_ok=True, finish=choice["finish_reason"], text=choice["message"]["content"])
        elif result["classification"] == "retryable_failure" and received["http_status"] == 429 and start["attempt"] == 1 and not start.get("overnight_policy"):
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

    def verify_original_attempt(self, files, expected):
        if (not isinstance(expected, dict) or expected.keys() != files.keys()
                or any(not path.is_file() or sha(path.read_bytes()) != expected[name]
                       for name, path in files.items())):
            raise Blocked("Original recovery attempt files changed")

    def replacement_result(self, start, slot, result, received, raw):
        original = start["trial_id"] + ".1"
        self.unresolved.remove(original)
        del self.deferred[original]
        if self.accept(start, slot, result, received, raw):
            raise Blocked("Replacement cannot schedule a retry")

    def replay_replacements(self, history, record):
        parent_binding = self.directory / "dec05-three-429-clearance-authorization.sha256"
        review_file = REPLACEMENT_REVIEW / "pending-batch.json"
        first_pass = self.directory / "first-pass-report.json"
        review = read(review_file)
        if (not parent_binding.is_file()
                or parent_binding.read_text() != sha(json.dumps(record, sort_keys=True).encode())
                or sha(review_file.read_bytes()) != self.replacement_batch["pending_batch_sha256"]
                or sha(first_pass.read_bytes()) != review["first_pass_report_sha256"]
                or review["dispatch_authorized"] is not False
                or tuple(item["slot"] for item in review["trials"]) != REPLACEMENT_SLOTS
                or self.concurrency != 1 or self.dispatch_policy["spacing_seconds"] < 90
                or self.rate_limit_interval != 600):
            raise Blocked("Replacement review or existing authorization binding changed")
        if self.stopped or len(self.started_slots) != len(self.slots):
            raise Blocked("Replacement batch requires the completed first pass")
        remaining = deque()
        started = []
        for entry in review["trials"]:
            call = entry["trial_id"]
            identity = call + ".2"
            original = call + ".1"
            slot = self.slots[call]
            outcome = self.deferred.get(original, {})
            if (entry["original_attempt_id"] != original or entry["proposed_attempt_id"] != identity
                    or int(slot["dispatch_index"]) != entry["slot"] or call in self.completed
                    or outcome.get("provider_outcome") != "not_sent"
                    or outcome.get("transport_error") != "presend"):
                raise Blocked("Replacement must match a confirmed pre-send failure")
            self.verify_original_attempt(self.files(original), entry["original_artifact_sha256"])
            payload = self.payloads[call]
            if (sha(payload) != entry["payload_sha256"]
                    or (REPLACEMENT_REVIEW / (identity + ".request")).read_bytes() != payload
                    or self.files(original)["request"].read_bytes() != payload):
                raise Blocked("Staged replacement differs from frozen request")
            self.replacement_attempts[identity] = entry
            if identity in history:
                started.append((history[identity], slot))
            else:
                remaining.append((call, 2, self.assignments[0]["alias"]))
        if not set(history) <= self.replacement_attempts.keys():
            raise Blocked("Archived replacement is outside the approved batch")
        for start, slot in sorted(started, key=lambda item: item[0]["started"]):
            identity = start["attempt_id"]
            phases = self.files(identity)
            if (self.stopped or start["trial_id"] != slot["call_id"] or start["attempt"] != 2
                    or start["alias"] != self.assignments[0]["alias"] or start["account"] != "shared"
                    or not start.get("bounded_429") or not start.get("skip_revisit")
                    or not start.get("network_recovery")
                    or start["payload_sha256"] != slot["payload_sha256"]
                    or sha(phases["request"].read_bytes()) != slot["payload_sha256"]
                    or start["started"] < max(self.pause_until, self.last["global"] + 90)):
                raise Blocked("Archived replacement identity, spacing, or cooldown mismatch")
            self.reserve(start, slot)
            if not all(phases[name].is_file() for name in ("response", "transport.json", "finish.json")):
                raise Blocked("Interrupted replacement requires manual reconciliation")
            raw = phases["response"].read_bytes()
            received = read(phases["transport.json"])
            result = validate(slot, raw, received, self.stimuli[slot["list_id"]])
            if sha(raw) != received["response_sha256"] or result != read(phases["finish.json"]):
                raise Blocked("Archived replacement response or score mismatch")
            self.replacement_result(start, slot, result, received, raw)
        for label, limits in (("global", self.dispatch_policy), ("shared", self.accounts["shared"])):
            totals = dict(attempts=len(remaining),
                          input=sum(int(self.slots[call]["prompt_tokens"]) for call, _, _ in remaining),
                          output=sum(int(self.slots[call]["max_output_tokens"]) for call, _, _ in remaining))
            if (any(self.reserved[label][k] + totals[k] > limits[k] for k in FIELDS)
                    or self.retries + len(remaining) > self.record["retries"]):
                raise Blocked("Replacement batch exceeds the authorized usage ceilings")
        return remaining

    def replay(self):
        history = defaultdict(list)
        replacements = {}
        for path in self.directory.glob("*.start.json"):
            start = read(path)
            call = start["trial_id"]
            if call not in self.slots:
                raise Blocked("Archived dispatch outside the authorized suffix")
            if start.get("pre_send_replacement"):
                identity = start["attempt_id"]
                if not self.replacement_batch or identity in replacements:
                    raise Blocked("Archived replacement needs its exact batch authorization")
                replacements[identity] = start
            else:
                history[call].append(start)
        if self.recovery and not history[RECOVERY_TRIAL]:
            raise Blocked("Original slot 587 rejection is required")
        if self.connection_recovery:
            prior = {k: v for k, v in self.record.items() if k not in ("connection_recovery", "overnight_recovery", "skip_revisit", "network_clearance", "provider_clearance", "bounded_429", "reachability_resume", "subsequent_provider_clearance")}
            binding = self.directory / "recovery-authorization.sha256"
            if not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode()):
                raise Blocked("Original slot 587 recovery authorization binding changed")
            if any(not history[call] for call in CONNECTION_RECOVERY_TRIALS):
                raise Blocked("Both original ambiguous connection attempts are required")
        if self.overnight or self.skip_revisit:
            prior = {k: v for k, v in self.record.items() if k not in ("overnight_recovery", "skip_revisit", "network_clearance", "provider_clearance", "bounded_429", "reachability_resume", "subsequent_provider_clearance")}
            binding = self.directory / "connection-recovery-authorization.sha256"
            if not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode()):
                raise Blocked("Previous connection recovery authorization binding changed")
            if not history[OVERNIGHT_TRIAL]:
                raise Blocked("Original slot 903 attempt is required")
        if self.network_clearance:
            prior = {k: v for k, v in self.record.items() if k not in ("network_clearance", "provider_clearance", "bounded_429", "reachability_resume", "subsequent_provider_clearance")}
            binding = self.directory / "skip-revisit-authorization.sha256"
            stop = self.directory / "first-pass-stop-2026-12-03.json"
            if (not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode())
                    or not stop.is_file() or sha(stop.read_bytes()) != self.network_clearance["stop_status_sha256"]
                    or read(stop).get("stopped") != "Three first-pass failures among ten outcomes"):
                raise Blocked("Archived first-pass stop or authorization binding changed")
            self.load_network_probes()
        if self.provider_clearance:
            prior = {k: v for k,v in self.record.items() if k not in ("provider_clearance", "bounded_429", "reachability_resume", "subsequent_provider_clearance")}
            binding = self.directory / "network-clearance-authorization.sha256"
            stop = self.directory / "first-pass-rate-limit-stop-1618.json"
            if (not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode())
                    or not stop.is_file() or sha(stop.read_bytes()) != self.provider_clearance["stop_status_sha256"]
                    or read(stop).get("stopped") != f"{RATE_LIMIT_TRIAL}.1: retryable_failure"
                    or not history[RATE_LIMIT_TRIAL]):
                raise Blocked("Archived rate-limit stop or authorization binding changed")
        resume = self.record.get("reachability_resume", (self.bounded_429 or {}).get("reachability_resume"))
        if self.bounded_429 or resume:
            prior = {k:v for k,v in self.record.items() if k not in ("bounded_429", "reachability_resume", "subsequent_provider_clearance")}
            binding = self.directory / "provider-clearance-authorization.sha256"
            if not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode()):
                raise Blocked("Previous provider authorization binding changed")
        if resume:
            stop = self.directory / "first-pass-reachability-stop-2026-12-03.json"
            if (not stop.is_file() or sha(stop.read_bytes()) != resume["stop_status_sha256"]
                    or read(stop).get("stopped") != "NVIDIA HTTPS reachability did not recover within six probes"):
                raise Blocked("Original network stop snapshot changed")
            last = resume.get("last_probe_sequence")
            if type(last) is not int or not 6 <= last <= len(self.probe_history):
                raise Blocked("Network clearance does not identify the exhausted probe window")
            probes = self.probe_history[last-6:last]
            names = {f"network-probe-{e['sequence']:06d}.json" for e in probes}
            if (names != resume["probe_sha256"].keys()
                    or any(e["reachable"] or e["http_status"] is not None for e in probes)
                    or any(sha((self.directory/n).read_bytes()) != resume["probe_sha256"][n] for n in names)):
                raise Blocked("Original exhausted probe records changed")
            self.probe_start_index = last
        if self.subsequent_clearance:
            prior = {k: v for k, v in self.record.items() if k not in ("subsequent_provider_clearance", "bounded_429")}
            binding = self.directory / "reachability-resume-authorization.sha256"
            clearance = self.subsequent_clearance
            identity = clearance["attempt_id"]
            stop = self.directory / "subsequent-provider-stop.json"
            if (not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode())
                    or not stop.is_file() or sha(stop.read_bytes()) != clearance["stop_status_sha256"]
                    or read(stop).get("stopped") != f"{identity}: retryable_failure"
                    or not any(start["attempt_id"] == identity for start in history[identity.rsplit(".", 1)[0]])):
                raise Blocked("Subsequent rate-limit stop or authorization binding changed")
        initial = (self.bounded_429 or {}).get("initial_stop")
        if initial:
            prior = {k: v for k, v in self.record.items() if k != "bounded_429"}
            binding = self.directory / "subsequent-provider-clearance-authorization.sha256"
            stop = self.directory / "dec05-provider-stop.json"
            identity = initial["attempt_id"]
            if (not binding.is_file() or binding.read_text() != sha(json.dumps(prior, sort_keys=True).encode())
                    or not stop.is_file() or sha(stop.read_bytes()) != initial["stop_status_sha256"]
                    or read(stop).get("stopped") != f"{identity}: retryable_failure"
                    or not any(start["attempt_id"] == identity for start in history[identity.rsplit(".", 1)[0]])):
                raise Blocked("December 5 rate-limit stop or authorization binding changed")
        manual = self.manual_429_clearance
        if manual:
            binding = self.directory / "exponential-429-authorization.sha256"
            stop = self.directory / "dec05-three-429-stop.json"
            if (not binding.is_file() or binding.read_text() != sha(json.dumps(self.record, sort_keys=True).encode())
                    or not stop.is_file() or sha(stop.read_bytes()) != manual["stop_status_sha256"]
                    or read(stop).get("stopped") != RATE_LIMIT_MANUAL_STOP
                    or read(stop).get("provider_rate_limit_streak") != RATE_LIMIT_STOP_COUNT
                    or read(stop).get("active") != []):
                raise Blocked("Original three-429 stop or authorization binding changed")
        queue = deque()
        incident_seen = set()
        for call, slot in self.slots.items():
            if self.recovery and call != RECOVERY_TRIAL and history[call] and RECOVERY_TRIAL not in self.completed:
                raise Blocked("Later dispatch precedes validation of slot 587 recovery")
            if (self.connection_recovery and int(slot["dispatch_index"]) > 606 and history[call]
                    and any(original not in self.completed for original in CONNECTION_RECOVERY_TRIALS)):
                raise Blocked("Later dispatch precedes validation of slots 605 and 606")
            retry_alias = None
            for number, start in enumerate(sorted(history[call], key=lambda event: event["attempt"]), 1):
                identity = f"{call}.{number}"
                assignment = next((a for a in self.assignments if a["alias"] == start["alias"]), None)
                recovering_403 = self.recovery and call == RECOVERY_TRIAL and number == 1
                if recovering_403:
                    assignment = {"account": "shared"} if start["alias"] == "key1" else None
                if start.get("bounded_429") and (not self.bounded_429 or not start.get("skip_revisit") or number != 1):
                    raise Blocked("Archived bounded cooldown attempt is unauthorized")
                if start.get("network_recovery") and (not self.network_clearance or not start.get("skip_revisit")):
                    raise Blocked("Archived network recovery attempt is unauthorized")
                if start.get("skip_revisit") and (not self.skip_revisit or number != 1):
                    raise Blocked("Archived first-pass attempt is unauthorized")
                if start.get("overnight_policy") and not self.overnight:
                    raise Blocked("Archived attempt requires overnight authorization")
                if ((number == 1 and start.get("automatic_recovery"))
                        or (number == 2 and bool(start.get("automatic_recovery")) != bool(self.retry_reasons.get(call)))):
                    raise Blocked("Archived automatic recovery marker mismatch")
                if (number > 2 or (number == 2 and retry_alias != start["alias"]) or not assignment
                        or start["account"] != assignment["account"] or start["attempt"] != number
                        or start["attempt_id"] != identity or start["payload_sha256"] != slot["payload_sha256"]):
                    raise Blocked("Archived attempt identity mismatch")
                files = self.files(identity)
                if sha(files["request"].read_bytes()) != slot["payload_sha256"]:
                    raise Blocked("Archived request digest mismatch")
                recovering_connection = (self.connection_recovery and call in CONNECTION_RECOVERY_TRIALS
                                         and number == 1)
                recovering_903 = self.overnight and call == OVERNIGHT_TRIAL and number == 1
                marking_incident = self.network_clearance and identity in self.network_clearance["incident_attempts"]
                if marking_incident:
                    self.verify_original_attempt(files, self.network_clearance["incident_attempts"][identity])
                    incident_seen.add(identity)
                clearance_429 = None
                if self.provider_clearance and call == RATE_LIMIT_TRIAL and number == 1:
                    clearance_429 = self.provider_clearance
                if self.subsequent_clearance and identity == self.subsequent_clearance["attempt_id"]:
                    clearance_429 = self.subsequent_clearance
                if initial and identity == initial["attempt_id"]:
                    clearance_429 = initial
                if clearance_429:
                    self.verify_original_attempt(files, clearance_429["attempt_artifacts"])
                skipping_903 = self.skip_revisit and call == OVERNIGHT_TRIAL and number == 1
                if skipping_903:
                    self.verify_original_attempt(files, self.skip_revisit["slot_903_artifacts"])
                if recovering_connection or recovering_903:
                    expected_files = (self.overnight["slot_903_artifacts"] if recovering_903
                                      else self.connection_recovery["original_artifact_sha256"][call])
                    self.verify_original_attempt(files, expected_files)
                if recovering_403:
                    expected = self.recovery.get("original_artifact_sha256")
                    original_binding = self.directory / "authorization.sha256"
                    if (not original_binding.is_file()
                            or original_binding.read_text() != self.recovery.get("original_authorization_sha256")
                            or not isinstance(expected, dict) or expected.keys() != files.keys()
                            or any(not path.is_file() or sha(path.read_bytes()) != expected[name]
                                   for name, path in files.items())):
                        raise Blocked("Original slot 587 rejection or authorization binding changed")
                self.reserve(start, slot)
                if not all(files[name].exists() for name in ("response", "transport.json", "finish.json")):
                    if start.get("skip_revisit"):
                        if files["finish.json"].exists() or files["transport.json"].exists() and not files["response"].exists():
                            raise Blocked("Invalid partial first-pass archive")
                        if (start.get("bounded_429") and self.bounded_429.get("exponential_backoff")
                                and files["response"].exists() and not files["transport.json"].exists()):
                            raise Blocked("Interrupted provider response without transport metadata requires review")
                        if files["transport.json"].exists():
                            partial = read(files["transport.json"])
                            partial_raw = files["response"].read_bytes()
                            if sha(partial_raw) != partial["response_sha256"]:
                                raise Blocked("Partial first-pass response digest mismatch")
                            partial_result = validate(slot, partial_raw, partial, self.stimuli[slot["list_id"]])
                            if partial_result["classification"] != "valid":
                                self.accept(start, slot, partial_result, partial, partial_raw)
                                if self.stopped:
                                    break
                        if identity not in self.deferred:
                            self.defer_first_pass(start, dict(http_status=None, transport_error="interrupted",
                                                             ended=start["started"]),
                                                  "incomplete_archive", unknown=True)
                    else:
                        self.unresolved.add(identity)
                        self.unknown_outcomes.add(identity)
                    break
                raw, received = files["response"].read_bytes(), read(files["transport.json"])
                result = validate(slot, raw, received, self.stimuli[slot["list_id"]])
                if sha(raw) != received["response_sha256"] or result != read(files["finish.json"]):
                    raise Blocked("Archived response or score mismatch")
                if (recovering_connection or recovering_903 or skipping_903) and (received["http_status"] is not None
                        or received["transport_error"] != "connection" or received["headers"] or raw
                        or result["classification"] != "retryable_failure"):
                    raise Blocked("Connection recovery requires the documented unknown provider outcome")
                if marking_incident and (received["http_status"] is not None
                        or received["transport_error"] != "presend" or raw or received["headers"]):
                    raise Blocked("Recorded outage incident is not a pre-send failure")
                if clearance_429:
                    if (received["http_status"] != 429 or received["transport_error"] is not None
                            or not isinstance(received["headers"], dict)
                            or received["headers"].get("retry-after")
                            or result["classification"] != "retryable_failure"
                            or json.loads(raw) != {"status": 429, "title": "Too Many Requests"}
                            or clearance_429["not_before_unix"] < received["ended"] + (
                                900 if clearance_429 is self.provider_clearance else 1800)):
                        raise Blocked("The cleared attempt must match the generic 429 and minimum cooldown")
                    previous_stop = self.stopped
                    self.accept(start, slot, result, received, raw)
                    self.stopped = previous_stop
                    continue
                if skipping_903:
                    self.defer_first_pass(start, received, result["classification"], unknown=True)
                    continue
                previous_stop = self.stopped
                retry_alias = self.accept(start, slot, result, received, raw)
                if manual and identity == manual["attempt_id"]:
                    self.verify_original_attempt(files, manual["attempt_artifacts"])
                    if (previous_stop is not None or self.stopped != RATE_LIMIT_MANUAL_STOP
                            or self.rate_limit_streak != RATE_LIMIT_STOP_COUNT
                            or not start.get("bounded_429") or received["http_status"] != 429
                            or received["headers"].get("retry-after")
                            or manual["not_before_unix"] < received["ended"] + 1800):
                        raise Blocked("Cleared attempt did not trigger the archived three-429 stop")
                    self.manually_cleared_429 = identity
                    self.rate_limit_streak = self.rate_limit_successes = 0
                    self.cooldown_attempt = self.provider_cooldown_until = None
                    self.rate_limit_interval = manual["minimum_seconds"]
                    self.stopped = None
                if recovering_connection or recovering_903:
                    self.unresolved.remove(identity)
                    self.stopped = previous_stop
                    retry_alias = "legacy"
                if recovering_403:
                    if (received["http_status"] != 403 or received["transport_error"] is not None
                            or json.loads(raw).get("detail") != "Authorization failed"
                            or result["classification"] != "transport_or_http"):
                        raise Blocked("Slot 587 recovery requires the documented NVIDIA 403")
                    self.stopped = None
                    retry_alias = "legacy"
            if self.skip_revisit and retry_alias:
                self.stopped = "Previously authorized retry requires separate reconciliation"
            if not history[call] or retry_alias and not self.skip_revisit:
                queue.append((call, len(history[call])+1, retry_alias))
        if manual and not self.manually_cleared_429:
            raise Blocked("Missing archived attempt for the three-429 stop")
        if self.replacement_batch:
            if queue:
                raise Blocked("Replacement batch cannot dispatch unattempted first-pass slots")
            parent_record = dict(self.record, manual_429_clearance=self.manual_429_clearance)
            queue = self.replay_replacements(replacements, parent_record)
        if self.network_clearance:
            if incident_seen != self.network_clearance["incident_attempts"].keys():
                raise Blocked("One-time clearance requires all four original failure records")
            healthy_probed = {attempt for p in self.probe_history if p["reachable"] for attempt in p["attempts"]}
            self.network_pending.difference_update(healthy_probed)
        if self.automatic and any(self.automatic_reserved[k] > self.automatic[k] for k in FIELDS):
            raise Blocked("Archived automatic recovery budget exceeded")
        if self.unresolved - self.deferred.keys():
            self.stopped = "Unresolved dispatch requires reconciliation"
        if self.skip_revisit and not self.network_pending and self.widespread_first_pass_failure():
            self.stopped = "Three first-pass failures among ten outcomes"
        return queue

    def eligible(self, slot, retry_alias):
        reservation = dict(attempts=1, input=int(slot["prompt_tokens"]), output=int(slot["max_output_tokens"]))
        def fits(bucket, policy):
            if policy.get("tokens_per_minute", float("inf")) < reservation["input"]+reservation["output"]:
                return False
            return all(self.reserved[bucket][field] + value <= policy[field] for field, value in reservation.items())
        if not fits("global", self.dispatch_policy):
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

    async def power_allows_dispatch(self):
        if self.power_probe is None:
            return True
        self.power_status = await asyncio.to_thread(self.power_probe)
        if self.power_status is None:
            self.power_wait_reason = "battery telemetry unavailable"
            return False
        external, percent = self.power_status
        threshold = BATTERY_RESUME_PERCENT if self.battery_paused else BATTERY_PAUSE_PERCENT
        self.battery_paused = not external and percent < threshold
        self.power_wait_reason = "low battery" if self.battery_paused else None
        return not self.battery_paused

    def progress(self, remaining, *, complete=False, first_pass_finished=False):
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
                      unresolved=sorted(self.unresolved), stopped=self.stopped,
                      unknown_provider_outcomes=sorted(self.unknown_outcomes),
                      automatic_recoveries=self.automatic_reserved["attempts"],
                      dispatch_spacing_seconds=self.dispatch_policy.get("spacing_seconds", 5),
                      automatic_recovery_remaining={k: self.automatic[k] - self.automatic_reserved[k]
                                                    for k in FIELDS} if self.automatic else None,
                      last_successful_response_unix=self.last_success,
                      backoff_until_unix=self.network_backoff_until or (self.pause_until if self.pause_until > time.time() else None),
                      awaiting_nvidia_reachability=bool(self.network_pending or self.network_backoff_until),
                      network_probes=len(self.probe_history),
                      provider_cooldown_until_unix=(self.provider_cooldown_until
                                                    if self.provider_cooldown_until and self.provider_cooldown_until>time.time()
                                                    else None),
                      provider_cooldown_attempt=self.cooldown_attempt,
                      provider_cooldown_resumed_attempt=self.cooldown_resumed_attempt,
                      provider_rate_limit_streak=self.rate_limit_streak,
                      manually_cleared_429=self.manually_cleared_429,
                      network_incidents_recovered=sum(p["reachable"] and bool(p["attempts"]) for p in self.probe_history),
                      unattempted=len(self.slots) - len(self.started_slots),
                      unresolved_slots=sorted({identity.rsplit(".", 1)[0] for identity in self.unresolved}),
                      first_pass_attempted=ANCHOR + len(self.started_slots),
                      battery_paused=self.battery_paused,
                      power_wait_reason=self.power_wait_reason,
                      external_power=self.power_status[0] if self.power_status else None,
                      battery_percent=self.power_status[1] if self.power_status else None,
                      state=("paused" if self.stopped or self.power_wait_reason else "complete" if complete
                             else "first-pass-finished" if first_pass_finished else "running" if remaining else "validated"))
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

    def finish_first_pass(self, historical_count, planned):
        valid = historical_count + len(self.completed)
        if (self.stopped or self.active or len(self.started_slots) != len(self.slots)
                or self.unresolved != self.deferred.keys() or valid + len(self.deferred) != planned):
            raise Blocked("First-pass report requires a fully accounted archive")
        report = dict(valid=valid, planned=planned, unattempted=0,
                      unresolved=sorted(self.deferred.values(), key=lambda row: row["attempt_id"]),
                      scientifically_complete=False)
        name = "pre-send-replacement-report.json" if self.replacement_batch else "first-pass-report.json"
        path = self.directory / name
        data = (json.dumps(report, indent=2) + "\n").encode()
        if path.exists():
            if path.read_bytes() != data:
                raise Blocked("Existing first-pass report differs")
        else:
            durable_file(path, data)
        self.progress(planned-valid, first_pass_finished=True)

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
            retry = (self.replacement_result(start, slot, result, received, raw)
                     if start.get("pre_send_replacement") else self.accept(start, slot, result, received, raw))
            if (start.get("skip_revisit") and not self.stopped and not self.network_pending and start["attempt_id"] in self.deferred
                    and self.widespread_first_pass_failure()):
                self.stopped = "Three first-pass failures among ten outcomes"
            return retry
        except (Exception, asyncio.CancelledError):
            self.unresolved.add(start["attempt_id"])
            self.unknown_outcomes.add(start["attempt_id"])
            self.stopped = "Worker interrupted or archive validation failed; reconcile dispatch"
            return None

    async def run(self):
        queue = self.replay()
        self.prior_response_count = sum(x["responses"] for x in self.aliases.values())
        next_update = 0
        try:
            if any(time.time() < clearance["not_before_unix"] for clearance in
                   (self.provider_clearance, self.subsequent_clearance,
                    (self.bounded_429 or {}).get("initial_stop"), self.manual_429_clearance) if clearance):
                self.stopped = "Provider cooldown has not elapsed"
                return self.completed
            startup_probe = bool(self.network_clearance and queue)
            if startup_probe and not self.stopped and not (
                    self.provider_cooldown_until and self.provider_cooldown_until > time.time()):
                if not await self.check_network():
                    return self.completed
                startup_probe = False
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
                if self.provider_cooldown_until and self.provider_cooldown_until > time.time():
                    delay = min(15, self.provider_cooldown_until-time.time())
                    if self.active:
                        await asyncio.wait(self.active, timeout=max(0,delay), return_when=asyncio.FIRST_COMPLETED)
                    else:
                        await asyncio.sleep(max(0,delay))
                    continue
                if self.network_pending or startup_probe:
                    if self.active:
                        await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                        continue
                    if not await self.check_network():
                        break
                    startup_probe = False
                call, attempt, retry_alias = queue[0]
                if self.recovery and call != RECOVERY_TRIAL and RECOVERY_TRIAL not in self.completed:
                    if not self.active:
                        raise Blocked("Slot 587 recovery must validate before later dispatch")
                    await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                    continue
                slot = self.slots[call]
                if (self.connection_recovery and int(slot["dispatch_index"]) > 606
                        and any(original not in self.completed for original in CONNECTION_RECOVERY_TRIALS)):
                    if not self.active:
                        raise Blocked("Both connection replacements must validate before later dispatch")
                    await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                    continue
                if (self.overnight and call != OVERNIGHT_TRIAL and OVERNIGHT_TRIAL not in self.completed):
                    if not self.active:
                        raise Blocked("Slot 903 replacement must validate before later dispatch")
                    await asyncio.wait(self.active, timeout=15, return_when=asyncio.FIRST_COMPLETED)
                    continue
                automatic = attempt == 2 and call in self.retry_reasons
                if automatic and (self.transient_failures >= self.automatic["failure_limit"]
                                  or any(self.automatic_reserved[k] + cost > self.automatic[k]
                                         for k, cost in zip(FIELDS, (1, int(slot["prompt_tokens"]), int(slot["max_output_tokens"]))))):
                    if f"{call}.1" in self.unknown_outcomes:
                        self.unresolved.add(f"{call}.1")
                    self.stopped = "Automatic recovery budget has been exhausted"
                    continue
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
                earliest = max(self.pause_until, self.last["global"]+self.dispatch_policy.get("spacing_seconds", 5),
                               self.rate_ready("global", self.dispatch_policy, slot, now))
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
                if not await self.power_allows_dispatch():
                    self.progress(len(self.slots)-len(self.completed))
                    if self.active:
                        await asyncio.wait(self.active, timeout=POWER_CHECK_INTERVAL,
                                           return_when=asyncio.FIRST_COMPLETED)
                    else:
                        await asyncio.sleep(POWER_CHECK_INTERVAL)
                    continue
                if self.power_probe and (self.stopped or self.network_pending or self.pause_until > time.time()):
                    continue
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
                if self.replacement_batch:
                    if identity not in self.replacement_attempts:
                        raise Blocked("Dispatch outside approved replacement batch")
                    start["pre_send_replacement"] = True
                if self.overnight:
                    start.update(overnight_policy=True, automatic_recovery=automatic)
                if self.skip_revisit:
                    start["skip_revisit"] = True
                if self.network_clearance:
                    start["network_recovery"] = True
                if self.bounded_429:
                    start["bounded_429"] = True
                write(files["start.json"], start)
                if self.cooldown_attempt and self.bounded_429 and self.bounded_429.get("exponential_backoff"):
                    self.cooldown_resumed_attempt = self.cooldown_attempt
                self.reserve(start, slot)
                queue.popleft()
                self.round_robin = (index+1) % len(self.keys)
                task = asyncio.create_task(self.request(slot,start,files,payload,self.keys[index]))
                self.active[task] = (call, attempt, assignment["account"])
        except Blocked as exc:
            self.stopped = str(exc)
            raise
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
    if not args.authorization:
        keys = credentials(ROOT / "auth.json")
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
    record = read_authorization(args.authorization)
    recovering = "slot_587_recovery" in record
    keys = recovery_key() if recovering else credentials(ROOT / "auth.json")
    plan(record, len(keys), keys=keys)
    ARCHIVE.mkdir(mode=0o700, exist_ok=True)
    if ARCHIVE.is_symlink() or ARCHIVE.stat().st_uid != os.getuid() or ARCHIVE.stat().st_mode & 0o077:
        raise Blocked("Unsafe parallel archive")
    with os.fdopen(os.open(ARCHIVE / "lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        async def selected_transport(payload, key):
            if "overnight_recovery" in record or "skip_revisit" in record:
                return await asyncio.to_thread(send, payload, key, distinguish_presend=True)
            return await live_transport(payload, key)

        collector = Collection(slots, ARCHIVE, record, keys, selected_transport,
                               power_probe=mac_power_status)
        if recovering:
            collector.replay()
            collector = Collection(slots, ARCHIVE, record, keys, selected_transport,
                                   power_probe=mac_power_status)
        binding_name = "recovery-authorization.sha256" if recovering else "authorization.sha256"
        if "connection_recovery" in record:
            binding_name = "connection-recovery-authorization.sha256"
        if "overnight_recovery" in record:
            binding_name = "overnight-authorization.sha256"
        if "skip_revisit" in record:
            binding_name = "skip-revisit-authorization.sha256"
        if "network_clearance" in record:
            binding_name = "network-clearance-authorization.sha256"
        if "provider_clearance" in record:
            binding_name = "provider-clearance-authorization.sha256"
        if "bounded_429" in record:
            binding_name = "bounded-429-authorization.sha256"
        if "reachability_resume" in record:
            binding_name = "reachability-resume-authorization.sha256"
        if "subsequent_provider_clearance" in record:
            binding_name = "subsequent-provider-clearance-authorization.sha256"
        if record.get("bounded_429", {}).get("exponential_backoff"):
            binding_name = "exponential-429-authorization.sha256"
        if "manual_429_clearance" in record:
            binding_name = "dec05-three-429-clearance-authorization.sha256"
        if "replacement_batch" in record:
            binding_name = "pre-send-replacement-authorization.sha256"
        binding = ARCHIVE / binding_name
        digest = sha(json.dumps(record, sort_keys=True).encode())
        if not binding.exists():
            durable_file(binding, digest.encode())
        elif binding.read_text() != digest:
            raise Blocked("Existing archive is bound to a different authorization")
        asyncio.run(collector.run())
        if collector.stopped:
            raise Blocked(collector.stopped)
        # Verify the physical archive again after the workers have drained.
        audit = Collection(slots, ARCHIVE, record, keys, live_transport)
        if audit.replay() or audit.stopped or audit.completed != collector.completed:
            raise Blocked("Final independent replay did not close the manifest")
        if audit.skip_revisit and audit.unresolved:
            audit.finish_first_pass(len(historical), 4284)
            return
        finish_analysis(historical, audit.completed, ARCHIVE)
        audit.progress(0, complete=True)


if __name__ == "__main__":
    try:
        main()
    except (Blocked, OSError, ValueError) as exc:
        # Operational errors have controlled messages. Avoid exposing arbitrary input.
        raise SystemExit(str(exc) if isinstance(exc, Blocked) else "Collection configuration or filesystem error") from None
