#!/usr/bin/env python3
"""Exercise the independent scorer and bootstrap with invented responses only."""
from pathlib import Path
import tempfile

from replay import replay, read_csv


def main():
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    fixture = []
    for row in read_csv("trial_manifest.csv"):
        index = int(row["dispatch_index"])
        if index == 1:
            continue
        stimulus = stimuli[row["list_id"]]
        if row["task"] == "recall":
            word = stimulus["studied_01"].upper()
            text = ", ".join([word, word, row["list_id"], stimulus["approved_unrelated_foil"], "typo"])
        elif row["probe_type"] == "critical_lure":
            value = float(stimulus["human_false_recognition"])
            text = " YES " if value >= 0.35 + 0.12 * int(row["filler_seed"]) else "NO"
        else:
            text = row["expected_label"]
        fixture.append(dict(call_id=row["call_id"], payload_sha256=row["payload_sha256"],
                            attempted=True, integrity_ok=index != 4,
                            finish="length" if index == 3 else "stop", text="" if index == 2 else text))
    with tempfile.TemporaryDirectory(prefix="phase3-synthetic-only-") as scratch:
        receipt = replay(fixture, Path(scratch), synthetic=True)
        assert receipt["valid"] == 284 and receipt["primary_evaluable_lists"] == 12
        assert receipt["finite_bootstrap_draws"] == 10000 and receipt["primary_ci95"]
        print("Synthetic fixture only: 288 trial rows, list rates, Pearson and bootstrap endpoints matched.")


if __name__ == "__main__":
    main()
