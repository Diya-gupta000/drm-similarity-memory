"""Cross-check exported metrics and byte-for-byte offline replay."""
import csv
from collections import Counter, defaultdict
import json
from math import isclose
from pathlib import Path
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory

import analyze

HERE = Path(__file__).resolve().parent


def main():
    words = [f"word{i}" for i in range(15)]
    score = analyze.output_scores
    assert score("  WORD0 , , word1", words, "lure")["position_exact"] == 2 / 15
    assert score("word1, word2", words, "lure")["position_exact"] == 0
    assert score("word1, word2", words, "lure")["relative_order"] == 1
    assert score("word1, word0, word1, lure, stray", words, "lure")["kendall_tau"] == -1
    assert score("word1, word1", words, "lure")["relative_order"] is None
    assert score("word1.", words, "lure")["identity"] == 0
    assert score("lure, LURE", words, "lure")["lure_intrusions"] == 2

    order = analyze.rows(HERE / "order_accuracy_by_trial.csv")
    filler = analyze.rows(HERE / "filler_comparison_by_trial.csv")
    assert len(order) == 315 and len(filler) == 1125
    assert len({r["response_id"] for r in order}) == 315
    assert all(int(r["lure_intrusions"]) == 0 for r in order)
    assert Counter(r["finish_reason"] for r in order) == {"stop": 312, "length": 3}
    for r in order:
        study = json.loads(r["study_words"])
        output = json.loads(r["recalled_entries"])
        first = {w: output.index(w) for w in study if w in output}
        order_checks = [first[a] < first[b] for i, a in enumerate(study) if a in first
                        for b in study[i + 1:] if b in first]
        assert len(first) == int(r["retained"])
        assert isclose(float(r["identity"]), len(first) / 15)
        assert isclose(float(r["position_exact"]), sum(i < len(output) and output[i] == w for i, w in enumerate(study)) / 15)
        assert int(r["inversions"]) == order_checks.count(False)
        if order_checks:
            assert isclose(float(r["relative_order"]), mean(order_checks))
        else:
            assert r["relative_order"] == ""

    docs = defaultdict(list)
    for r in filler:
        docs[r["document_tokens"], r["list"], r["filler"], r["slot"]].append(r)
    assert len(docs) == 315
    for key, records in docs.items():
        assert len({r["document_sha256"] for r in records}) == 1
        assert {r["probe_type"] for r in records} == (
            {"recall"} if key[2] == "foil_words" else {"recall", *analyze.PROBES})
    counts = Counter((int(r["document_tokens"]), r["probe_type"]) for r in filler if r["yes"] == "1")
    lengths = [16000, 32000, 36000, 48000, 60000, 128000, 256000, 384000, 512000, 768000]
    assert [counts[n, "studied_word"] for n in lengths] == [27] * 9 + [25]
    assert [counts[n, "critical_lure"] for n in lengths] == [3] * 6 + [14, 13, 20, 21]
    assert [counts[n, "unrelated_foil"] for n in lengths] == [0] * 9 + [3]
    for row in analyze.rows(HERE / "filler_comparison_summary.csv"):
        if row["n"] and int(row["lists"]) > 1:
            assert float(row["low"]) - 1e-14 <= float(row["mean"]) <= float(row["high"]) + 1e-14

    with TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(HERE / "analyze.py"), "--output", tmp], check=True)
        files = sorted(Path(tmp).iterdir())
        assert len(files) == 7
        for file in files:
            assert file.read_bytes() == (HERE / file.name).read_bytes(), file.name
    print("Seven edge cases, 1,125 trial records, recognition tallies, and seven replay artifacts passed.")


if __name__ == "__main__":
    main()
