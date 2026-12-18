#!/usr/bin/env python3
"""Reconcile independently scored archival responses with the frozen trial table."""
import argparse
from collections import Counter
import json
from pathlib import Path

from initial_batch import RELEASE, rows
from resume_experiment import SUFFIX, inventory, replay, scoring_slots
from replay import independent


def verify(scores):
    slots, _, initial = inventory()
    suffix = replay(scoring_slots(slots), SUFFIX)
    receipts = {record["call_id"]: record for record in initial + suffix["receipts"]}
    trial_table = rows(RELEASE / "trial_manifest.csv")
    stimuli = {row["list_id"]: row for row in rows(RELEASE / "stimuli.csv")}
    results = rows(scores)
    if len(receipts) != len(results) or len(results) != len(trial_table):
        raise ValueError("Expected complete archive and score table")
    counts = Counter()
    for trial, result in zip(trial_table, results):
        key = trial["call_id"]
        outcome = trial["probe_type"] or "recall"
        expected_metadata = (key, trial["list_id"], trial["document_tokens"], trial["filler_seed"], outcome)
        if tuple(result[k] for k in ("call_id", "list_id", "length", "seed", "outcome")) != expected_metadata:
            raise ValueError(f"Trial metadata mismatch: {key}")
        score = independent(trial, receipts[key], stimuli[trial["list_id"]])
        expected = {"status": score["status"]}
        if score["status"] == "valid" and outcome == "recall":
            expected.update({k: str(score[k]) for k in (
                "correct", "lure_trial", "exact_in_order", "duplicates", "foil_mentions"
            )})
        elif score["status"] == "valid":
            expected["yes"] = str(int(score["label"] == "YES"))
        if any(result[k] != value for k, value in expected.items()):
            raise ValueError(f"Independent score mismatch: {key}")
        counts[f"{outcome}:{score['status']}"] += 1
    return dict(trials=len(results), status_counts=dict(counts), journal_sha256=suffix["journal_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    args = parser.parse_args()
    output = args.scores.with_name("independent_full_score_verification.json")
    result = json.dumps(verify(args.scores), indent=2) + "\n"
    if output.exists():
        if output.read_text() != result:
            raise ValueError("Existing independent result differs")
    else:
        with output.open("x") as stream:
            stream.write(result)
