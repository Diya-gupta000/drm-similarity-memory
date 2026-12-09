"""Independently reconcile table counts, missingness, and figure files."""
import csv
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys


def rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def validate(out):
    source = Path(__file__).resolve().parents[3] / "docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/trial_manifest.csv"
    roster = {r["call_id"]: r["payload_sha256"] for r in rows(source)}
    trials = rows(out / "trial_scores.csv")
    assert len(trials) == len(roster) == 4284
    assert {r["call_id"]: r["payload_sha256"] for r in trials} == roster
    observed = [r for r in trials if r["validated"] == "True"]
    missing = [r for r in trials if r["validated"] == "False"]
    assert len(observed) == 4261 and len(missing) == 23
    assert {r["call_id"] for r in missing} == {r["call_id"] for r in rows(out / "unresolved_slots.csv")}
    assert all(not r["scored_numerator"] and not r["scored_denominator"] for r in missing)
    assert Counter(r["seed_slot"] for r in missing) == {"1": 6, "2": 10, "3": 7}
    totals = defaultdict(lambda: [0, 0, 0])
    for row in observed:
        num = int(float(row["scored_numerator"]))
        den = int(float(row["scored_denominator"]))
        assert den == (15 if row["outcome"] == "recall" else 1) and 0 <= num <= den
        n = totals[(row["length"], row["outcome"])]
        n[0] += 1
        n[1] += num
        n[2] += den
    summary = rows(out / "summary_by_length_task.csv")
    assert len(summary) == len(totals) == 28
    for row in summary:
        observed_n, numerator, denominator = totals[(row["length"], row["outcome"])]
        assert [int(row[k]) for k in ("valid_trials", "numerator", "denominator")] == [observed_n, numerator, denominator]
        assert observed_n + int(row["missing_trials"]) == 153
        assert math.isclose(float(row["mean"]), numerator / denominator)
        assert float(row["ci_low"]) <= numerator / denominator <= float(row["ci_high"])
    assert len(rows(out / "list_level.csv")) == 51 * 7 * 4
    assert len(rows(out / "denominators_by_list_length_seed_task.csv")) == 4284
    tests = rows(out / "trend_tests.csv")
    assert len(tests) == 15
    assert all(float(r["p_value"]) <= float(r["holm_p"]) <= 1 for r in tests)
    assert all(float(r["worst_case_low_pp"]) <= float(r["worst_case_high_pp"]) for r in tests)
    matches = rows(out / "human_nvidia_matches.csv")
    assert len(matches) == 51 and all(r["ordered_stimuli_match"] == "True" for r in matches)
    assert len(rows(out / "human_nvidia_associations.csv")) == 14
    figures = out / "figures"
    pngs = sorted(figures.glob("*.png"))
    pdfs = sorted(figures.glob("*.pdf"))
    assert len(pngs) == len(pdfs) == 7 and [f.stem for f in pngs] == [f.stem for f in pdfs]
    assert all(f.read_bytes().startswith(b"\x89PNG\r\n\x1a\n") for f in pngs)
    assert all(f.read_bytes().startswith(b"%PDF") for f in pdfs)
    return {"status": "pass", "validated": 4261, "unresolved": 23, "frozen_slots": 4284,
            "summary_cells": 28, "matched_human_lists": 51, "figure_pairs": 7}


if __name__ == "__main__":
    print(json.dumps(validate(Path(sys.argv[1])), indent=2))
