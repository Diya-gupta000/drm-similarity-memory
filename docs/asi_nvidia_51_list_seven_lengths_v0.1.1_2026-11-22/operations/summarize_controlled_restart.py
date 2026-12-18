"""Summarize archived controlled-restart outcomes and provider usage offline."""
from collections import Counter
import json
from statistics import mean

from controlled_restart import DEST, checked_prefix, inventory, scoring_slots, validate, RELEASE, rows, sha, Blocked


def summary(directory=DEST, first=36, limit=51):
    slots, _, _ = inventory()
    checked_prefix(slots)
    slots = {s["call_id"]: s for s in scoring_slots(slots[first-28:first-28+limit])}
    stimuli = {s["list_id"]: s for s in rows(RELEASE / "stimuli.csv")}
    starts = sorted((json.loads(p.read_bytes()) for p in directory.glob("*.start.json")), key=lambda s: s["started"])
    if [s["trial_id"] for s in starts] != list(slots)[:len(starts)]:
        raise Blocked("Unexpected archived trial order")
    status = Counter()
    counts = Counter()
    usage = Counter()
    latencies = []
    unknown = []
    missing_finish = []
    ended = None
    lengths = {}
    for start in starts:
        identity = start["attempt_id"]
        slot = slots[start["trial_id"]]
        if sha((directory / f"{identity}.request").read_bytes()) != slot["payload_sha256"]:
            raise Blocked(f"Request archive hash mismatch: {identity}")
        metadata = directory / f"{identity}.transport.json"
        if not metadata.exists():
            unknown.append(identity)
            missing_finish.append(identity)
            continue
        received = json.loads(metadata.read_bytes())
        raw = (directory / f"{identity}.response").read_bytes()
        if received["response_sha256"] != sha(raw):
            raise Blocked(f"Response archive hash mismatch: {identity}")
        status[str(received["http_status"])] += 1
        latencies.append(received["latency_seconds"])
        ended = received["ended"]
        group = lengths.setdefault(slot["document_tokens"], [])
        group.append(received["latency_seconds"])
        try:
            reported = json.loads(raw).get("usage", {})
            fields = ("prompt_tokens", "completion_tokens")
            if not all(type(reported.get(k)) is int and reported[k] >= 0 for k in fields):
                raise ValueError("Usage absent")
            usage.update({k: reported[k] for k in fields})
        except (ValueError, AttributeError, TypeError):
            unknown.append(identity)
        finish = directory / f"{identity}.finish.json"
        if not finish.exists():
            missing_finish.append(identity)
            continue
        record = json.loads(finish.read_bytes())
        if validate(slot, raw, received, stimuli[slot["list_id"]]) != record:
            raise Blocked(f"Independent replay mismatch: {identity}")
        counts[record["classification"]] += 1
    elapsed = ended - starts[0]["started"] if ended is not None else None
    return dict(attempts=len(starts), results=counts, http_statuses=status, usage=usage,
                unknown_usage=unknown, missing_finish=missing_finish, mean_latency=mean(latencies) if latencies else None,
                max_latency=max(latencies) if latencies else None,
                observed_attempts_per_minute=60*len(latencies)/elapsed if elapsed else None,
                observed_input_tokens_per_second=usage["prompt_tokens"]/elapsed if elapsed else None,
                by_length={length: dict(attempts=len(values), mean_latency=mean(values),
                                         max_latency=max(values), attempts_per_active_minute=60*len(values)/sum(values))
                           for length, values in lengths.items()},
                elapsed=elapsed, last_attempt=starts[-1]["attempt_id"] if starts else None)


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
