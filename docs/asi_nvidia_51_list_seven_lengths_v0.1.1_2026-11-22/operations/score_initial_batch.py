#!/usr/bin/env python3
"""Reconcile archived initial-batch responses and compare independent scores offline."""
from collections import Counter, defaultdict
import json

from initial_batch import ARCHIVE, RELEASE, durable_file, load, replay, rows, sha
from collector_v1 import recall, recognition
from replay import independent


def main():
    slots, _, _ = load()
    by_call = {r["call_id"]:r for r in slots}
    stimuli = {r["list_id"]:r for r in rows(RELEASE / "stimuli.csv")}
    checked = replay(slots, ARCHIVE)
    events = [json.loads(line) for line in (ARCHIVE / "attempts.jsonl").read_bytes().splitlines()]
    usage = Counter()
    for event in events:
        if event["event"] == "finish":
            usage.update({k: v for k,v in event.get("usage", {}).items()
                          if k in ("prompt_tokens","completion_tokens")})
    tallies = defaultdict(Counter)
    outcomes = []
    for response in checked["receipts"]:
        slot = by_call[response["call_id"]]
        stimulus = stimuli[slot["list_id"]]
        if slot["task"] == "recall":
            score = recall(response["text"], slot["studied"], slot["lure"], slot["foil"], response["finish"])
        else:
            score = recognition(response["text"], response["finish"])
        if score != independent(slot, response, stimulus):
            raise ValueError(f"Independent scoring discrepancy: {slot['call_id']}")
        category = slot["probe_type"] or "recall"
        length = int(slot["document_tokens"])
        cell = tallies[length,category]
        cell[score["status"]] += 1
        if score["status"] == "valid":
            if category == "recall":
                cell["correct_items"] += score["correct"]
                cell["lure_intrusions"] += score["lure_trial"]
                cell["exact_order"] += score["exact_in_order"]
            else:
                cell[score["label"]] += 1
        outcomes.append(dict(call_id=slot["call_id"],length=length,task=slot["task"],
                             probe_type=slot["probe_type"],expected=slot["expected_label"],**score))
    pending = [row["call_id"] for row in slots if row["call_id"] not in {r["call_id"] for r in outcomes}]
    results = dict(journal_sha256=checked["journal_sha256"], planned=len(slots),
                   completed=checked["terminal"], retries=checked["retries"],
                   attempts=checked["attempted"], http_statuses=dict(Counter(
                       str(e["http_status"]) for e in events if e["event"]=="finish")),
                   usage=dict(usage), pending=pending,
                   status_counts=dict(Counter(row["status"] for row in outcomes)),
                   cells=[dict(length=l,category=k,**v) for (l,k),v in sorted(tallies.items())])
    path = ARCHIVE / f"independent-scores-{checked['journal_sha256']}.json"
    data = json.dumps(dict(**results,outcomes=outcomes),indent=2).encode()+b"\n"
    if path.exists():
        assert sha(path.read_bytes())==sha(data)
    else:
        import os
        os.umask(0o077)
        durable_file(path,data)
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    main()
