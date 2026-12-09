"""Offline request, scoring and attempt reconciliation for the frozen ASI baseline."""
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

PROTOCOL = Path(__file__).resolve().parents[1]
CODE = re.compile(r"[A-Z][0-9][A-Z][0-9][A-Z][0-9]")
TRANSIENT = {"TIMEOUT", "RATE LIMIT", "TRANSPORT ERROR", "SERVER ERROR"}
WELL_FORMED = {"CORRECT", "MISS", "WRONG CODE", "FALSE ALARM"}
COMPLETED = WELL_FORMED | {"EMPTY", "INVALID FORMAT"}


@dataclass(frozen=True)
class Trial:
    trial_id: str
    control: str
    expected: str
    distractor: str
    model: str
    prompt_tokens: int
    max_tokens: int
    payload_hash: str
    length: int
    position: int
    seed: int


@dataclass(frozen=True)
class Attempt:
    number: int
    payload_hash: str
    http_status: int | None = None
    body: object = None
    transport_error: str | None = None
    metadata: object = None  # Caller's sanitized timing, request ID and response headers.


@dataclass(frozen=True)
class Outcome:
    category: str
    copied_distractor: bool = False
    pause: bool = False


def read_rows(name):
    with (PROTOCOL / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def load_trials():
    documents = {row["document_id"]: row for row in read_rows("document_manifest.csv")}
    return [
        Trial(row["call_id"], row["control"], row["expected"], documents[row["document_id"]]["present_code"],
              row["model"], int(row["prompt_tokens"]), int(row["output_reserve"]), row["payload_sha256"],
              int(row["document_tokens"]), int(row["position_percent"]), int(row["filler_seed"]))
        for row in read_rows("proposed_trials.csv")
    ]


def payload_hash(payload):
    return sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def score_text(trial, content):
    text = "" if content is None else content.strip()
    if not text:
        return Outcome("EMPTY")
    if text == "NOT FOUND":
        return Outcome("CORRECT" if trial.control == "absent" else "MISS")
    if CODE.fullmatch(text) is None:
        return Outcome("INVALID FORMAT")
    if trial.control == "absent":
        return Outcome("FALSE ALARM", copied_distractor=text == trial.distractor)
    return Outcome("CORRECT" if text == trial.expected else "WRONG CODE")


def assess(trial, attempt):
    if attempt.payload_hash != trial.payload_hash:
        return Outcome("PAYLOAD MISMATCH", pause=True)
    if attempt.transport_error is not None:
        category = {"timeout": "TIMEOUT", "transient_network": "TRANSPORT ERROR"}.get(attempt.transport_error)
        return Outcome(category or "REQUEST FAILURE", pause=category is None)
    status = attempt.http_status
    if status == 429:
        return Outcome("RATE LIMIT")
    if type(status) is int and 500 <= status <= 599:
        return Outcome("SERVER ERROR")
    if type(status) is not int or not 200 <= status <= 299:
        return Outcome("HTTP FAILURE", pause=True)
    body = attempt.body
    if not isinstance(body, dict):
        return Outcome("SCHEMA ERROR", pause=True)
    if body.get("model") is None:
        return Outcome("UNVERIFIED MODEL", pause=True)
    if body["model"] != trial.model:
        return Outcome("MODEL MISMATCH", pause=True)
    usage = body.get("usage")
    if not isinstance(usage, dict) or usage.get("prompt_tokens") is None or usage.get("completion_tokens") is None:
        return Outcome("UNVERIFIED USAGE", pause=True)
    prompt, completion = usage["prompt_tokens"], usage["completion_tokens"]
    if type(prompt) is not int or prompt != trial.prompt_tokens:
        return Outcome("PROMPT TOKEN MISMATCH", pause=True)
    if type(completion) is not int or not 0 <= completion <= trial.max_tokens:
        return Outcome("COMPLETION TOKEN MISMATCH", pause=True)
    choices = body.get("choices")
    if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
        return Outcome("SCHEMA ERROR", pause=True)
    choice = choices[0]
    finish = choice.get("finish_reason")
    if finish == "length":
        return Outcome("OUTPUT LIMIT")
    if finish != "stop":
        category = {"content_filter": "FILTERED", "tool_calls": "TOOL STOP", "function_call": "TOOL STOP"}
        return Outcome(category.get(finish, "ABNORMAL STOP") if isinstance(finish, str) else "ABNORMAL STOP",
                       pause=True)
    message = choice.get("message")
    if not isinstance(message, dict) or message.get("role") != "assistant" or "content" not in message:
        return Outcome("SCHEMA ERROR", pause=True)
    if any(message.get(key) for key in ("tool_calls", "function_call", "reasoning_content", "reasoning")):
        return Outcome("UNEXPECTED MESSAGE METADATA", pause=True)
    content = message["content"]
    if content is not None and not isinstance(content, str):
        return Outcome("SCHEMA ERROR", pause=True)
    return score_text(trial, content)


def reconcile(trial, events, *, closed=False):
    """Reconcile in recorded event order. First disposition for a dispatch wins."""
    seen = set()
    quarantined = []
    accepted = []
    terminal = None
    pending = None
    for event in events:
        if event.number in seen:
            quarantined.append((event, "DUPLICATE OR LATE RESPONSE"))
            continue
        seen.add(event.number)
        if terminal is not None:
            quarantined.append((event, "AFTER TERMINAL DISPOSITION"))
            continue
        if event.number != len(accepted) + 1:
            terminal = Outcome("ATTEMPT SEQUENCE ERROR", pause=True)
            quarantined.append((event, "UNEXPECTED ATTEMPT NUMBER"))
            continue
        result = assess(trial, event)
        accepted.append((event, result))
        if result.category in TRANSIENT and event.number == 1:
            pending = result
        else:
            terminal = (Outcome(result.category, pause=True)
                        if result.category in TRANSIENT else result)
    retry_due = terminal is None and pending is not None and not closed
    if terminal is None:
        if pending is not None and closed:
            terminal = Outcome(pending.category, pause=True)
        elif closed:
            terminal = Outcome("MISSING")
    return dict(outcome=terminal, retry_due=retry_due, accepted=accepted, quarantined=quarantined,
                dispatches=len(seen), events=len(accepted) + len(quarantined))


def summarize(trials, events_by_trial):
    ids = {trial.trial_id for trial in trials}
    if events_by_trial.keys() - ids or len(ids) != len(trials):
        raise ValueError("Duplicate planned IDs or events for an unknown trial")
    groups = {}
    for trial in trials:
        result = reconcile(trial, events_by_trial.get(trial.trial_id, ()), closed=True)
        outcome = result["outcome"]
        for cell in ((trial.control,), (trial.control, trial.length, trial.position)):
            counts = groups.setdefault(cell, Counter())
            counts["planned"] += 1
            counts["attempted"] += bool(result["dispatches"])
            counts["dispatches"] += result["dispatches"]
            counts["quarantined_events"] += len(result["quarantined"])
            counts["technically_completed"] += outcome.category in COMPLETED
            counts["well_formed"] += outcome.category in WELL_FORMED
            counts["correct"] += outcome.category == "CORRECT"
            counts["copied_distractor"] += outcome.copied_distractor
            counts[outcome.category] += 1
    # Store exact fractions so unavailable denominators are explicit.
    return {cell: dict(counts, accuracy=(counts["correct"], counts["technically_completed"])
                       if counts["technically_completed"] else None,
                       planned_success=(counts["correct"], counts["planned"]))
            for cell, counts in groups.items()}


def probe_issues(trial, attempt):
    """Technical predicate. A well-formed wrong answer can still pass."""
    outcome = assess(trial, attempt)
    issues = []
    if outcome.category not in WELL_FORMED:
        issues.append(outcome.category)
    metadata = attempt.metadata if isinstance(attempt.metadata, dict) else {}
    body = attempt.body if isinstance(attempt.body, dict) else {}
    if any(container.get(key) for container in (metadata, body)
           for key in ("truncated", "truncation_warning")):
        issues.append("TRUNCATION INDICATOR")
    return issues


def collect_slot(trial, payload, dispatch, before_retry):
    """Exercise the retry controller with a caller-provided transport and retry wait."""
    if payload_hash(payload) != trial.payload_hash:
        raise ValueError(f"Payload hash mismatch for {trial.trial_id}")
    # Serialize once so a retry cannot accidentally change the request.
    request = json.dumps(payload, sort_keys=True).encode()
    first = dispatch(1, request)
    events = [first]
    if reconcile(trial, events)["retry_due"]:
        before_retry(first)
        events.append(dispatch(2, request))
    return reconcile(trial, events, closed=True)
