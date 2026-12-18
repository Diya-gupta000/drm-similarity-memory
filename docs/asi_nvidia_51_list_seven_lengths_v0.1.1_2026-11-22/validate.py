#!/usr/bin/env python3
"""Verify the candidate roster and exercise the scorer and plot without inference."""
from collections import Counter
import tempfile
import json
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
assert max(int(r["request_bytes"]) for r in trials) == 768966
assert Counter(r["probe_type"] for r in trials) == dict.fromkeys(("", "studied_word", "critical_lure", "unrelated_foil"), 1071)
assert len({r["document_sha256"] for r in docs}) == len(docs) == 1071
assert len({r["payload_sha256"] for r in trials}) == len(trials) == 4284
assert len(reuse) == 288 and all(r["identity_and_document_match"] == "True" and r["reusable"] == "False" for r in reuse)
assert read(HERE / "remaining_trials.csv") == trials
fixture = []
selected = set(sorted(names)[:9])
stimuli = {row["list_id"]: row for row in read(HERE / "stimuli.csv")}
for row in trials:
    if row["list_id"] not in selected:
        continue
    answer = row["expected_label"] or "NONE"
    if row["probe_type"] == "critical_lure":
        answer = "YES" if float(stimuli[row["list_id"]]["human_false_recognition"]) >= .5 else "NO"
    fixture.append(dict(call_id=row["call_id"], payload_sha256=row["payload_sha256"], attempted=True,
                        integrity_ok=True, finish="stop", text=answer))

for status, flags in (("capped", {"finish": "length"}), ("malformed", {"text": "YES."}),
                      ("technical_failure", {"integrity_ok": False})):
    row = next(row for row in trials if row["document_tokens"] == "768000" and row["list_id"] == "Window"
               and row["probe_type"] == "critical_lure" and row["filler_seed"] ==
               {"capped": "1", "malformed": "2", "technical_failure": "3"}[status])
    fixture.append(dict({"call_id": row["call_id"], "payload_sha256": row["payload_sha256"],
                        "attempted": True, "integrity_ok": True, "finish": "stop", "text": "NO"}, **flags))

with tempfile.TemporaryDirectory(prefix="seven-length-v011-software-test-") as tmp:
    target = Path(tmp) / "synthetic"
    cells = analyze(fixture, target, synthetic=True)
    assert len(cells) == 51*7*4
    assert all(row["valid"] == 3 for row in cells if row["list_id"] in selected)
    invalid = next(row for row in cells if row["length"] == 768000 and row["list_id"] == "Window"
                   and row["outcome"] == "critical_lure")
    assert invalid["valid"] == 0
    assert all(invalid[key] == 1 for key in ("capped", "malformed", "technical_failure"))
    estimates = json.loads((target / "estimates.json").read_text())["estimates"]
    primary = estimates["768000_critical_lure_human_false_recognition"]
    assert primary["estimate"] is not None and len(primary["eligible"]) == 9
    assert set(range(7)) == set(LENGTHS.index(row["length"]) for row in cells)
    plot(cells, target / "seven_length_outcomes.png", synthetic=True)
    assert (target / "seven_length_outcomes.png").stat().st_size > 0
    try:
        analyze([fixture[0], fixture[0]], Path(tmp) / "duplicates", synthetic=True)
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate terminal receipts were accepted")
notebook = json.loads((HERE / "analysis_notebook.ipynb").read_text())
for cell in notebook["cells"]:
    if cell["cell_type"] == "code":
        assert not cell["outputs"]
        compile("".join(cell["source"]), "analysis_notebook.ipynb", "exec")
print("Seven-length roster, 288-trial reuse audit, synthetic scoring, bootstrap, plot, and notebook checks passed.")
