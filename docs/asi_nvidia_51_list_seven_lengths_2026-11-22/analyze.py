#!/usr/bin/env python3
"""Score archived seven-length trials and produce list-level summaries and figures."""
import argparse
from collections import Counter, defaultdict
import csv
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import statistics
import sys

from build import HERE, LENGTHS, PARENT, WORDS, read

sys.path.insert(0, str(PARENT))
from score import recall, recognition

spec = spec_from_file_location("phase3_estimates", HERE.parent / "asi_week7_final_protocol_2026-12-28/analyze.py")
phase3 = module_from_spec(spec)
spec.loader.exec_module(phase3)



def write(path, rows):
    with path.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def analyze(receipts, output, *, synthetic=False):
    trials = read(HERE / "trial_manifest.csv")
    stimuli = {row["list_id"]: row for row in read(HERE / "stimuli.csv")}
    manifest = {row["call_id"]: row for row in trials}
    archived = {}
    for reply in receipts:
        key = reply["call_id"]
        if key in archived or key not in manifest or reply["payload_sha256"] != manifest[key]["payload_sha256"]:
            raise ValueError(f"Invalid or duplicate terminal receipt: {key}")
        for field in ("attempted", "integrity_ok"):
            if type(reply[field]) is not bool:
                raise ValueError(f"Invalid {field}: {key}")
        archived[key] = reply

    results, groups = [], defaultdict(list)
    for trial in trials:
        key = trial["call_id"]
        row = stimuli[trial["list_id"]]
        reply = archived.get(key, {})
        meta = dict(attempted=reply.get("attempted", False), integrity_ok=reply.get("integrity_ok", False))
        text, finish = reply.get("text"), reply.get("finish")
        outcome = trial["probe_type"] or "recall"
        if outcome == "recall":
            score = recall(text, [row[k] for k in WORDS], row["critical_lure"],
                           row["approved_unrelated_foil"], finish, **meta)
        else:
            score = recognition(text, finish, **meta)
        valid = score["status"] == "valid"
        result = dict(call_id=key, list_id=trial["list_id"], length=int(trial["document_tokens"]),
                      seed=int(trial["filler_seed"]), outcome=outcome, status=score["status"],
                      yes=int(score["label"] == "YES") if valid and outcome != "recall" else "",
                      correct=score.get("correct", ""), lure_trial=score.get("lure_trial", ""),
                      exact_in_order=score.get("exact_in_order", ""), duplicates=score.get("duplicates", ""),
                      foil_mentions=score.get("foil_mentions", ""), synthetic=synthetic)
        results.append(result)
        groups[result["list_id"], result["length"], outcome].append(result)
    cells = []
    for (name, length, outcome), group in sorted(groups.items()):
        valid = [r for r in group if r["status"] == "valid"]
        counts = Counter(r["status"] for r in group)
        number = sum(r["correct"] for r in valid) if outcome == "recall" else sum(r["yes"] for r in valid)
        scale = 15 if outcome == "recall" else 1
        cells.append(dict(list_id=name, length=length, outcome=outcome, planned=len(group),
                          valid=len(valid), mean=number/(len(valid)*scale) if valid else "",
                          lure_intrusion_rate=(sum(r["lure_trial"] for r in valid)/len(valid)
                                               if valid and outcome == "recall" else ""),
                          missing=counts["missing"], capped=counts["output_limited"],
                          malformed=counts["invalid_format"], technical_failure=counts["technical_failure"],
                          synthetic=synthetic))
    output.mkdir(parents=True, exist_ok=False)
    write(output / "trial_scores.csv", results)
    write(output / "list_cells.csv", cells)
    estimates = {}
    for length in LENGTHS:
        for outcome in ("recall", "studied_word", "critical_lure", "unrelated_foil"):
            usable = {row["list_id"]: row["mean"] for row in cells
                      if row["length"] == length and row["outcome"] == outcome and row["valid"] >= 2}
            estimates[f"{length}_{outcome}"] = phase3.estimate(usable, "mean")
            if outcome == "critical_lure":
                for predictor in ("human_false_recognition", "bas"):
                    pairs = {name: (float(stimuli[name][predictor]), value) for name, value in usable.items()}
                    estimates[f"{length}_{outcome}_{predictor}"] = phase3.estimate(pairs, "pearson")
    (output / "estimates.json").write_text(json.dumps(dict(synthetic=synthetic, estimates=estimates), indent=2) + "\n")
    return cells


def plot(cells, path, *, synthetic=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(10, 6), layout="constrained", sharex=True, sharey=True)
    panels = {"recall": "Exact recall proportion", "studied_word": "Studied hit proportion",
              "critical_lure": "Critical lure YES proportion", "unrelated_foil": "Unrelated foil YES proportion"}
    for axis, (category, title) in zip(axes.flat, panels.items()):
        means = []
        for index, length in enumerate(LENGTHS):
            points = [r["mean"] for r in cells if r["length"] == length and r["outcome"] == category
                      and r["valid"] >= 2]
            axis.scatter([index] * len(points), points, alpha=.22, color="#2166ac")
            means.append(statistics.mean(points) if points else float("nan"))
            axis.text(index, .04, str(len(points)), transform=axis.get_xaxis_transform(),
                      ha="center", fontsize=8, color="#42566b")
        axis.plot(range(len(LENGTHS)), means, color="#a53f1f", marker="o")
        axis.set(title=title, ylim=(-.06, 1.08), xticks=range(len(LENGTHS)),
                 xticklabels=[f"{length//1000}K" for length in LENGTHS])
        axis.grid(axis="y", alpha=.25)
    fig.suptitle("Synthetic software test" if synthetic else "NVIDIA DRM outcomes across seven document lengths")
    fig.supxlabel("Document tokens · labels inside panels show the number of eligible lists")
    fig.savefig(path, dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terminal_receipts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    with args.terminal_receipts.open() as file:
        cells = analyze((json.loads(line) for line in file), args.output, synthetic=args.synthetic)
    plot(cells, args.output / "seven_length_outcomes.png", synthetic=args.synthetic)
