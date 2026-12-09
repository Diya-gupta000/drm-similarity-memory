#!/usr/bin/env python3
"""Verify the candidate roster and exercise the scorer and plot without inference."""
from collections import Counter
import tempfile
from pathlib import Path
from itertools import product

from analyze import analyze, plot
from build import HERE, LENGTHS, read

docs = read(HERE / "document_manifest.csv")
trials = read(HERE / "trial_manifest.csv")
reuse = read(HERE / "phase3_reuse_audit.csv")
assert tuple(sorted({int(d["document_tokens"]) for d in docs})) == LENGTHS
assert Counter(int(d["document_tokens"]) for d in docs) == dict.fromkeys(LENGTHS, 153)
assert Counter(int(r["document_tokens"]) for r in trials) == dict.fromkeys(LENGTHS, 612)
names = {row["list_id"] for row in read(HERE / "stimuli.csv")}
keys = {(row["list_id"], int(row["document_tokens"]), int(row["filler_seed"]), row["probe_type"])
        for row in trials}
assert keys == set(product(names, LENGTHS, (1, 2, 3), ("", "studied_word", "critical_lure", "unrelated_foil")))
assert [int(row["dispatch_index"]) for row in trials] == list(range(1, 4285))
assert max(int(r["prompt_tokens"]) + int(r["max_output_tokens"]) for r in trials) == 768392
assert max(int(r["request_bytes"]) for r in trials) == 768963
assert Counter(r["probe_type"] for r in trials) == dict.fromkeys(("", "studied_word", "critical_lure", "unrelated_foil"), 1071)
assert len({r["document_sha256"] for r in docs}) == len(docs) == 1071
assert len({r["payload_sha256"] for r in trials}) == len(trials) == 4284
assert len(reuse) == 288 and all(r["identity_and_document_match"] == "True" and r["reusable"] == "False" for r in reuse)
assert read(HERE / "remaining_trials.csv") == trials
fixture = []
for length in LENGTHS:
    for row in (r for r in trials if int(r["document_tokens"]) == length and r["list_id"] == "Anger"):
        fixture.append(dict(call_id=row["call_id"], payload_sha256=row["payload_sha256"], attempted=True,
                            integrity_ok=True, finish="stop", text=row["expected_label"] or "NONE"))
with tempfile.TemporaryDirectory(prefix="seven-length-software-test-") as tmp:
    target = Path(tmp) / "synthetic"
    cells = analyze(fixture, target, synthetic=True)
    assert len(cells) == 51*7*4
    assert all(row["valid"] == 3 for row in cells if row["list_id"] == "Anger")
    assert any(row["length"] == 768000 and row["valid"] == 3 for row in cells)
    plot(cells, target / "seven_length_outcomes.png", synthetic=True)
    assert (target / "seven_length_outcomes.png").stat().st_size > 0
print("Seven-length roster, 288-trial reuse audit, and synthetic scoring and plotting passed.")
