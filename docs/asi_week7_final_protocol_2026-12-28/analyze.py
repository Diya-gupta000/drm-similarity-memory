#!/usr/bin/env python3
"""Offline analysis of one immutable archive of terminal trial records."""
import argparse
from collections import Counter
import csv
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path
import random
import statistics
import sys

RELEASE = Path(__file__).resolve().parent.parent / "asi_nvidia_12_list_protocol_v1_2026-11-19"
sys.path.insert(0, str(RELEASE))
from score import recall, recognition


def read_csv(name):
    with (RELEASE / name).open(newline="") as file:
        return list(csv.DictReader(file))


def items(row):
    return [row[f"studied_{index:02}"] for index in range(1, 16)]


def pearson(x, y):
    if min(x) == max(x) or min(y) == max(y):
        return None
    mean_x, mean_y = sum(x) / len(x), sum(y) / len(y)
    a = [value - mean_x for value in x]
    b = [value - mean_y for value in y]
    return sum(u * v for u, v in zip(a, b)) / math.sqrt(
        sum(u * u for u in a) * sum(v * v for v in b))


def ranks(values):
    result = [0] * len(values)
    ordered = sorted(range(len(values)), key=values.__getitem__)
    start = 0
    for _, group in groupby(ordered, key=values.__getitem__):
        indices = list(group)
        for index in indices:
            result[index] = start + (len(indices) + 1) / 2
        start += len(indices)
    return result


def estimate(records, method):
    ids = sorted(records)
    result = dict(eligible=ids, estimate=None, ci95=None, finite_draws=0)
    if len(ids) < 8:
        return result
    rows = [records[key] for key in ids]

    def statistic(sample):
        if method == "mean":
            return statistics.mean(sample)
        x, y = zip(*sample)
        if method == "spearman":
            x, y = ranks(x), ranks(y)
        return pearson(x, y)

    result["estimate"] = statistic(rows)
    if result["estimate"] is None:
        return result
    rng = random.Random(20261119)
    draws = [statistic(rng.choices(rows, k=len(rows))) for _ in range(10000)]
    finite = sorted(value for value in draws if value is not None)
    result["finite_draws"] = len(finite)
    if len(finite) >= 9500:
        def percentile(p):
            index = (len(finite) - 1) * p
            lower = math.floor(index)
            return finite[lower] + (index - lower) * (finite[math.ceil(index)] - finite[lower])
        result["ci95"] = [percentile(0.025), percentile(0.975)]
    return result


def analyze(archive, output, synthetic=False):
    digests = {}
    for entry in (RELEASE / "SHA256SUMS").read_text().splitlines():
        expected, name = entry.split()
        actual = hashlib.sha256((RELEASE / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Frozen release checksum mismatch: {name}")
        digests[name] = actual
    trials = read_csv("trial_manifest.csv")
    lists = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    ledger = {row["call_id"]: row for row in trials}
    received = {}
    for record in archive:
        key = record["call_id"]
        if key not in ledger or key in received:
            raise ValueError(f"Unknown or duplicate terminal call ID: {key}")
        if record["payload_sha256"] != ledger[key]["payload_sha256"]:
            raise ValueError(f"Payload digest mismatch: {key}")
        for field in ("attempted", "integrity_ok"):
            if type(record[field]) is not bool:
                raise ValueError(f"Expected boolean {field}: {key}")
        received[key] = record

    scored, seed = [], {}
    fields = ("recall_lure", "unique_recall", "studied_word", "critical_lure", "unrelated_foil")
    for trial in trials:
        key = trial["call_id"]
        record = received.get(key, {})
        row = lists[trial["list_id"]]
        args = dict(finish=record.get("finish"), attempted=record.get("attempted", False),
                    integrity_ok=record.get("integrity_ok", False))
        text = record.get("text")
        if trial["task"] == "recall":
            score = recall(text, items(row), row["critical_lure"], row["approved_unrelated_foil"], **args)
            values = {"recall_lure": score.get("lure_trial"), "unique_recall": score.get("correct")}
        else:
            score = recognition(text, **args)
            label = score.get("label")
            values = {trial["probe_type"]: None if label is None else int(label == "YES")}
        scored.append({**trial, **score, "synthetic": synthetic})
        cell = trial["list_id"], int(trial["document_tokens"]), int(trial["filler_seed"])
        seed.setdefault(cell, {}).update(values)

    estimates, cells, pairs = {}, [], []
    cell_status = Counter((row["list_id"], row["document_tokens"],
                           row["probe_type"] or "recall", row["status"]) for row in scored)
    for length in (128000, 512000):
        for field in fields:
            eligible = {}
            for key in sorted(lists):
                values = [seed[key, length, slot][field] for slot in (1, 2, 3)]
                valid = [value for value in values if value is not None]
                mean = statistics.mean(valid) if valid else None
                row = dict(list_id=key, length=length, outcome=field, valid=len(valid), mean=mean)
                probe = "recall" if field in {"recall_lure", "unique_recall"} else field
                for status in ("missing", "invalid_format", "output_limited", "technical_failure"):
                    row[status] = cell_status[key, str(length), probe, status]
                if field != "unique_recall":
                    row.update(lower=sum(valid) / 3, upper=(sum(valid) + 3 - len(valid)) / 3)
                cells.append(row)
                if len(valid) >= 2:
                    eligible[key] = mean
            name = f"{length}_{field}"
            estimates[name] = estimate(eligible, "mean")
            criteria = {"critical_lure": ("human_false_recognition", "bas"),
                        "recall_lure": ("human_false_recall",)}
            for criterion in criteria.get(field, ()):
                records = {key: (float(lists[key][criterion]), value) for key, value in eligible.items()}
                for method in ("pearson", "spearman"):
                    estimates[f"{name}_{criterion}_{method}"] = estimate(records, method)

    contrasts = [(f"512K_minus_128K_{field}", 512000, field, 128000, field) for field in fields]
    contrasts += [(f"{length}_lure_minus_foil", length, "critical_lure", length, "unrelated_foil")
                  for length in (128000, 512000)]
    for name, longer, first, shorter, second in contrasts:
        eligible = {}
        for key in sorted(lists):
            diffs = []
            for slot in (1, 2, 3):
                a, b = seed[key, longer, slot][first], seed[key, shorter, slot][second]
                if a is not None and b is not None:
                    diffs.append(a - b)
            mean = statistics.mean(diffs) if diffs else None
            pairs.append(dict(contrast=name, list_id=key, pairs=len(diffs), mean=mean))
            if len(diffs) >= 2:
                eligible[key] = mean
        estimates[name] = estimate(eligible, "mean")

    diagnostics = Counter((row["task"], row["probe_type"], row["document_tokens"], row["status"])
                          for row in scored)
    for result in estimates.values():
        result["excluded"] = sorted(set(lists) - set(result["eligible"]))
    output.mkdir(parents=True, exist_ok=False)
    tables = {
        "scored_trials": scored, "list_cells": cells, "matched_pairs": pairs,
        "seed_cells": [dict(list_id=key, length=length, seed=slot, **values)
                       for (key, length, slot), values in sorted(seed.items())],
        "diagnostics": [dict(task=t, probe=p, length=l, status=s, count=n)
                        for (t, p, l, s), n in sorted(diagnostics.items())],
    }
    for name, rows in tables.items():
        columns = ["synthetic"] + sorted(set().union(*(row.keys() for row in rows)) - {"synthetic"})
        with (output / f"{name}.csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=columns)
            writer.writeheader()
            writer.writerows({**row, "synthetic": synthetic} for row in rows)
    (output / "estimates.json").write_text(json.dumps(
        dict(synthetic=synthetic, release_sha256=digests,
             analyzer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             estimates=estimates), indent=2) + "\n")

    # Standalone SVG avoids a plotting dependency on the archive replay machine.
    marks = []
    for length, color in ((128000, "#275b9c"), (512000, "#a34732")):
        for row in cells:
            if row["length"] == length and row["outcome"] == "critical_lure" and row["mean"] is not None:
                x = 55 + 340 * float(lists[row["list_id"]]["human_false_recognition"])
                y = 245 - 200 * row["mean"]
                marks.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}" opacity=".7">'
                             f'<title>{row["list_id"]}, {length}</title></circle>')
    title = "Synthetic test only" if synthetic else "Critical-lure endorsement by list"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="450" height="310">
<rect width="450" height="310" fill="white"/>
<g font-family="sans-serif" font-size="13">
<text x="55" y="19">{title}</text>
<path d="M55 45V245H395" fill="none" stroke="black"/>
<text x="35" y="50">1</text><text x="35" y="245">0</text>
<text x="55" y="263">0</text><text x="390" y="263">1</text>
<text x="82" y="283">Published human false recognition</text>
<text transform="translate(20 225) rotate(-90)">Model lure YES proportion</text>
<text x="285" y="35" fill="#275b9c">128K</text><text x="345" y="35" fill="#a34732">512K</text>
{''.join(marks)}
</g></svg>"""
    (output / "lure_endorsement.svg").write_text(svg)
    return estimates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    with args.archive.open() as file:
        analyze((json.loads(line) for line in file if line.strip()), args.output, args.synthetic)


if __name__ == "__main__":
    main()
