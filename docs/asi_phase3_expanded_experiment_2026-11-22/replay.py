#!/usr/bin/env python3
"""Offline Phase 3 replay from a closed archive, or an explicit unrun inventory."""
import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys

WEEK7 = Path(__file__).resolve().parent.parent / "asi_week7_final_protocol_2026-12-28"
sys.path.insert(0, str(WEEK7))
from analyze import analyze, items, read_csv
from archive import project


def independent(trial, record, stimulus):
    if not record.get("attempted"):
        return {"status": "missing"}
    if not record["integrity_ok"]:
        return {"status": "technical_failure"}
    finish, text = record["finish"], record["text"]
    if finish == "length":
        return {"status": "output_limited"}
    if finish != "stop" or not isinstance(text, str):
        return {"status": "technical_failure"}
    if trial["task"] == "recognition":
        label = text.strip().upper()
        return {"status": "valid", "label": label} if label in ("YES", "NO") else {"status": "invalid_format"}
    returned = [" ".join(part.split()).casefold() for part in text.split(",")]
    if returned == ["none"]:
        returned = []
    elif "none" in returned or any(not re.fullmatch("[a-z]+([ '-][a-z]+)*", word) for word in returned):
        return {"status": "invalid_format"}
    targets = [" ".join(word.casefold().split()) for word in items(stimulus)]
    lure = stimulus["critical_lure"].casefold()
    foil = stimulus["approved_unrelated_foil"].casefold()
    counts = Counter(returned)
    return dict(status="valid", correct=sum(word in counts for word in targets),
                lure_trial=bool(counts[lure]), lure_mentions=counts[lure], foil_mentions=counts[foil],
                duplicates=len(returned) - len(counts), exact_in_order=returned == targets,
                other_wordlike=[word for word in returned if word not in targets and word not in (lure, foil)])


def primary_check(scored, stimuli):
    by_list = defaultdict(list)
    for row in scored:
        if (row["document_tokens"] == "512000" and row["probe_type"] == "critical_lure"
                and row["status"] == "valid"):
            by_list[row["list_id"]].append(int(row["label"] == "YES"))
    eligible = sorted(name for name, replies in by_list.items() if len(replies) >= 2)
    pairs = [(float(stimuli[name]["human_false_recognition"]), statistics.mean(by_list[name]))
             for name in eligible]

    def correlation(indices):
        x, y = zip(*(pairs[i] for i in indices))
        if len(set(x)) < 2 or len(set(y)) < 2:
            return None
        n = len(x)
        sx, sy = math.fsum(x), math.fsum(y)
        xx = n * math.fsum(value * value for value in x) - sx * sx
        yy = n * math.fsum(value * value for value in y) - sy * sy
        xy = n * math.fsum(a * b for a, b in zip(x, y)) - sx * sy
        return xy / math.sqrt(xx * yy)

    r = correlation(range(len(pairs))) if len(pairs) >= 8 else None
    if r is None:
        return eligible, r, None, 0
    rng = random.Random(20261119)
    n = len(pairs)
    draws = sorted(result for _ in range(10000)
                   if (result := correlation([int(rng.random() * n) for _ in range(n)])) is not None)
    interval = None
    if len(draws) >= 9500:
        positions = [(len(draws) - 1) * p for p in (0.025, 0.975)]
        interval = [draws[math.floor(i)] + i % 1 * (draws[math.ceil(i)] - draws[math.floor(i)]) for i in positions]
    return eligible, r, interval, len(draws)


def table(path, columns, rows):
    with path.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def replay(receipts, output, unrun=False, synthetic=False):
    if unrun and receipts:
        raise ValueError("An unrun inventory cannot include response receipts")
    trials = read_csv("trial_manifest.csv")
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    by_call = {row["call_id"]: row for row in receipts}
    assert len(by_call) == len(receipts)
    estimates = analyze(receipts, output / "frozen_analysis", synthetic=synthetic)
    with (output / "frozen_analysis/scored_trials.csv").open(newline="") as file:
        original = {row["call_id"]: row for row in csv.DictReader(file)}
    scored = []
    for trial in trials:
        key = trial["call_id"]
        record = by_call.get(key, {})
        stimulus = stimuli[trial["list_id"]]
        result = independent(trial, record, stimulus)
        for field, value in result.items():
            assert original[key][field] == str(value), (key, field)
        row = {**trial, **result, "attempted": record.get("attempted", False),
               "synthetic": synthetic, "collection_status": "not_collected" if unrun else "archive_replay"}
        if trial["task"] == "recall" and result["status"] == "valid":
            entries = [" ".join(part.casefold().split()) for part in record["text"].split(",")]
            counts = Counter(entries)
            row.update(proportion_correct=result["correct"] / 15, omissions=15 - result["correct"],
                       duplicate_studied=sum(max(0, counts[word.casefold()] - 1) for word in items(stimulus)),
                       other_intrusion_count=len(result["other_wordlike"]))
        scored.append(row)
    eligible, pearson, ci, finite = primary_check(scored, stimuli)
    primary = estimates["512000_critical_lure_human_false_recognition_pearson"]
    assert (eligible, finite) == (primary["eligible"], primary["finite_draws"])
    if pearson is None:
        assert primary["estimate"] is None
    else:
        assert math.isclose(primary["estimate"], pearson, abs_tol=1e-12)
    if ci is None:
        assert primary["ci95"] is None
    else:
        assert all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(ci, primary["ci95"]))
    columns = ["dispatch_index", "call_id", "list_id", "document_id", "document_tokens", "filler_seed",
               "task", "probe_type", "probe", "expected_label", "attempted", "status", "collection_status", "synthetic"]
    if unrun:
        for row in scored:
            row["status"] = "not_dispatched"
    table(output / "complete_trial_audit.csv", columns, scored)
    categories = {"recognition": ["label"], "recall": ["correct", "proportion_correct", "omissions",
                  "lure_trial", "lure_mentions", "foil_mentions", "duplicate_studied", "duplicates",
                  "other_intrusion_count", "exact_in_order"]}
    for task, fields in categories.items():
        table(output / f"{task}_results.csv", columns + fields, (row for row in scored if row["task"] == task))

    with (output / "frozen_analysis/list_cells.csv").open(newline="") as file:
        cells = list(csv.DictReader(file))
    with (output / "frozen_analysis/matched_pairs.csv").open(newline="") as file:
        comparisons = list(csv.DictReader(file))
    independently_grouped = defaultdict(list)
    for row in scored:
        if row["status"] != "valid":
            continue
        group = row["list_id"], row["document_tokens"]
        if row["task"] == "recognition":
            independently_grouped[(*group, row["probe_type"])].append(row["label"] == "YES")
        else:
            independently_grouped[(*group, "recall_lure")].append(row["lure_trial"])
            independently_grouped[(*group, "unique_recall")].append(row["correct"])
    for row in cells:
        values = independently_grouped[row["list_id"], row["length"], row["outcome"]]
        assert int(row["valid"]) == len(values)
        if values:
            assert math.isclose(float(row["mean"]), sum(values) / len(values), abs_tol=1e-12)
        else:
            assert row["mean"] == ""
    if unrun:
        for row in cells:
            row.update(lower="", upper="", collection_status="not_collected")
        for row in comparisons:
            row["collection_status"] = "not_collected"
    for row in cells:
        row.update({key: stimuli[row["list_id"]][key]
                    for key in ("bas", "human_false_recall", "human_false_recognition")})
    table(output / "list_level_summary.csv", list(cells[0]), cells)
    table(output / "length_comparison.csv", list(comparisons[0]), comparisons)
    for kind, predictor in (("human", "human_false_recognition"), ("bas", "bas")):
        table(output / f"{kind}_ai_comparison.csv",
              ["synthetic", "list_id", "length", predictor, "valid", "mean", "collection_status"],
              (row for row in cells if row["outcome"] == "critical_lure"))
    return dict(archive_receipts=len(receipts), planned_slots=len(scored),
                valid=sum(row["status"] == "valid" for row in scored), synthetic=synthetic,
                collection_status="not_collected" if unrun else "archive_replay",
                primary_evaluable_lists=len(eligible), primary_pearson=pearson, primary_ci95=ci,
                finite_bootstrap_draws=finite)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--raw-run", type=Path)
    source.add_argument("--unrun", action="store_true")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    result = replay([] if args.unrun else project(args.raw_run), args.output, unrun=args.unrun)
    (args.output / "replay_receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
