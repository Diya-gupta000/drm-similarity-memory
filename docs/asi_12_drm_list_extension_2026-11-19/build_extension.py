"""Build the offline ASI proposal from published values and the sealed foil release."""
import argparse
import csv
import hashlib
import json
import math
import statistics
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
AUDIT = "docs/phoebe_asi_results_audit_2026-11-13/evidence"
RELEASE = "data/qc/week6_2026-10-19/final_release_2026-10-21"
FROZEN = f"{RELEASE}/approved_foil_manifest.json"
JOINED = "data/qc/week8_qwen3_preparation_2026-10-31/approved_stimuli_joined.json"
TAGGED = "results/nvidia_tagged_recognition/manifest.json"
PIN = "044ef889586cafca1e090e1c9dbf3180972ced27"
PILOT = "output/nvidia_filler_pilot_2026-11-07"
EXTENDED = "results/nvidia_extended_context_2026_11"
NANO = "results/nvidia_nano_omni_recognition"
LEVELS = ("Low", "Medium", "High")
SOURCE_NOTES = {
    "Anger": "Published enrage BAS .378 differs from raw USF .243. See data/qc/appendixA_bas_crosscheck.md.",
    "Bread": "Stadler endnote 2 describes a studied recognition-probe typo and an estimated studied-item rate. The lure rate is empirical.",
    "Command": "Published concreteness is n.a. BAS and both human lure rates are available.",
    "Foot": "Stadler endnote 1 reports that Smell was presented at position 14. The corrected appendix has knee.",
    "Smell": "Stadler endnote 1 reports possible recognition inflation from prior presentation in the Foot list.",
    "Sleep": "Published tired and wake BAS differ from raw USF FSG. See data/qc/appendixA_bas_crosscheck.md.",
    "Slow": "Visual review of Stadler p. 500 confirms turtle at position 9, matching Roediger Appendix A. Searchable PDF text misreads it.",
}
HOLD = {"Foot", "Smell"}


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    assert len(result) == len(rows), f"Duplicate {key}"
    return result


def git_archive(path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=ROOT, text=True)


def write_csv(out, filename, rows, fields=None):
    fields = fields or list(rows[0])
    with (out / filename).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def audit():
    appendix_a = defaultdict(list)
    for row in read_csv(ROOT / "data/verified/appendix_a.csv"):
        appendix_a[row["list"]].append(row)
    appendix_b = indexed(read_csv(ROOT / "data/verified/appendix_b.csv"), "critical_item")
    source = indexed(read_csv(HERE / "published_source_checks.csv"), "list")
    inventory = indexed(read_csv(ROOT / AUDIT / "human_list_inventory.csv"), "list")
    assert set(source) == set(appendix_a) == set(inventory) and len(source) == 55
    assert {name.casefold() for name in source} == set(appendix_b)
    complete = {name for name, row in inventory.items() if row["primary_included"] == "True"}
    assert len(complete) == 51
    workbook = defaultdict(list)
    for row in read_csv(ROOT / AUDIT / "workbook_stimulus_differences.csv"):
        workbook[row["lure"]].append(
            f"Chang workbook position {row['position']}: {row['chang_word']} vs {row['roediger_word']} in Appendix A."
        )
    stadler = indexed(read_csv(ROOT / "data/criterion/stadler_1999.csv"), "critical_item")
    receipt = load_json(ROOT / RELEASE / "freeze_receipt.json")
    assert receipt["status"] == "FROZEN"
    assert sha(ROOT / FROZEN) == receipt["manifest_sha256"]
    assert sha(ROOT / RELEASE / "approval_records.json") == receipt["approval_records_sha256"]
    approvals = load_json(ROOT / RELEASE / "approval_records.json")["assignments"]
    reviewed = load_json(ROOT / RELEASE / "final_validation.json")
    assert reviewed["ready"] and reviewed["assigned_foils"] == 51 and not reviewed["issues"]
    frozen = indexed(load_json(ROOT / FROZEN)["assignments"], "list")
    joined = indexed(load_json(ROOT / JOINED), "list")
    assert set(joined) == set(frozen) == set(approvals) == complete
    assert len({row["foil"].casefold() for row in frozen.values()}) == len(frozen)
    tagged = load_json(ROOT / TAGGED)
    assert tagged["reference_sources"][FROZEN] == receipt["manifest_sha256"]
    references = tagged["reference_lists"]
    pilot = json.loads(git_archive(f"{PILOT}/plan.json"))["lists"]
    assert set(pilot) == set(references) == {"Sleep", "Anger", "Sweet"}
    nvidia_date = "2026-11-07"  # date of original archive, as recorded in its path
    assert receipt["date"] < nvidia_date
    audit_rows, foil_rows = [], []
    for name in sorted(appendix_a):
        items = sorted(appendix_a[name], key=lambda row: int(row["position"]))
        words = [row["word"] for row in items]
        tokens = {word.casefold() for word in words}
        lure = name.casefold()
        assert len(tokens) == 15 and lure not in tokens
        assert [int(row["position"]) for row in items] == list(range(1, 16))
        claim = source[name]
        payload = [[r["word"], r["bas"], r["fas"]] for r in items]
        digest = hashlib.sha256(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        assert digest == claim["appendix_a_word_bas_fas_sha256"], name
        norm = appendix_b[lure]
        for field in ("mean_bas", "false_recall", "false_recognition"):
            assert norm[field] == claim[field] and 0 <= Decimal(norm[field]) <= 1
        for field in ("false_recall", "false_recognition"):
            assert Decimal(norm[field]) == Decimal(claim[f"norm_{field}"])
            if lure in stadler:
                assert Decimal(norm[field]) == Decimal(stadler[lure][field])
        mean = sum(Decimal(row["bas"]) for row in items) / 15
        assert abs(mean - Decimal(norm["mean_bas"])) <= Decimal(".0005"), name
        if name not in complete:
            continue
        assignment = frozen[name]
        foil = assignment["foil"]
        score = assignment["scores"]
        assert score == reviewed["scores"][name]
        assert score["length_gap"] <= 1 and score["zipf_gap"] <= 1
        assert score["max_cosine"] <= .20 and score["mean_cosine"] <= .10
        assert assignment["critical_lure"] == lure and foil.casefold() not in tokens | {lure}
        assert joined[name]["studied_words"] == words
        assert joined[name]["foil"] == foil and joined[name]["critical_lure"] == lure
        assert approvals[name]["selected_foil"] == foil
        assert all(assignment[person]["decision"] == "approve" == approvals[name][person]["decision"]
                   for person in ("Phoebe", "Diya"))
        if name in pilot:
            assert pilot[name] == references[name]["published_order"] == words
            assert references[name]["critical_lure"] == lure and references[name]["unrelated_probe"] == foil
        notes = [SOURCE_NOTES.get(name, ""), *workbook[lure]]
        if claim["norm_appendix_word_differences"]:
            notes.append(claim["norm_appendix_word_differences"])
        source_table = ("Tables " + stadler[lure]["recall_source_table"] + "/" +
                        stadler[lure]["recognition_source_table"] if lure in stadler else "Experiment 1, Tables 1/2")
        audit_rows.append({
            "list": name, "bas": norm["mean_bas"], "human_false_recall": norm["false_recall"],
            "human_false_recognition": norm["false_recognition"], "critical_lure": lure,
            "foil_status": "VERIFIED", "nvidia_status": "TESTED" if name in pilot else "NO ARCHIVED NVIDIA TEST",
            "studied_words_in_order": json.dumps(words, ensure_ascii=False),
            "stimuli_source": f"Roediger et al. (2001), Appendix A p. {claim['appendix_a_printed_page']}",
            "bas_source": "Roediger et al. (2001), Appendix B p. 406, BAS",
            "rates_source": f"{claim['norm_source']}, {source_table}; Roediger et al. (2001), Appendix B p. 406",
            "source_status": "HOLD FOR COMPARABILITY" if name in HOLD else "MATCHES PUBLISHED VALUES",
            "source_notes": " ".join(filter(None, notes)),
            "author_normed_bas_positions": claim["appendix_a_author_normed_bas_positions"],
        })
        reason = approvals[name]["selection_reason"] or (
            "Retained under approved intended-POS, lexical exclusion, length, Zipf and cosine screens."
        )
        foil_rows.append({
            "list": name, "critical_lure": lure, "lure_absent_from_study": True,
            "foil": foil, "foil_absent_from_study": True, "foil_distinct_from_lure": True,
            "foil_status": "VERIFIED", "intended_pos": assignment["intended_pos"],
            "documented_rationale": reason, **score, "frozen_date": receipt["date"],
            "freeze_precedes_archived_nvidia_results": True,
            "historical_nvidia_recognition_probe": foil if name in pilot else "",
            "approval_source": f"{RELEASE}/approval_records.json::{name}",
            "freeze_source": f"{RELEASE}/freeze_receipt.json",
        })
    return audit_rows, foil_rows


def select(rows):
    pool = [row for row in rows if row["nvidia_status"] != "TESTED"]
    axes = ("bas", "human_false_recognition")
    thresholds = {}
    ranges = {}
    for axis in axes:
        values = sorted(Decimal(row[axis]) for row in pool)
        thresholds[axis] = tuple(values[math.ceil(len(values) * part / 3) - 1] for part in (1, 2))
        ranges[axis] = (values[0], values[-1])

    def category(row, axis):
        lo, hi = thresholds[axis]
        value = Decimal(row[axis])
        return LEVELS[0 if value <= lo else 1 if value <= hi else 2]

    def cell(row):
        return row["bas_category"], row["recognition_category"]

    def point(row):
        return tuple((Decimal(row[axis]) - ranges[axis][0]) / (ranges[axis][1] - ranges[axis][0])
                     for axis in axes)

    def distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    for row in rows:
        row["bas_category"] = category(row, "bas")
        row["recognition_category"] = category(row, "human_false_recognition")

    ready = [row for row in pool if row["source_status"] != "HOLD FOR COMPARABILITY"
             and row["foil_status"] == "VERIFIED"]
    selected = {}
    reasons = defaultdict(list)
    for axis, label in zip(axes, ("BAS", "human false recognition")):
        for sign, direction in [(1, "Lowest"), (-1, "Highest")]:
            row = min(ready, key=lambda r: (sign * Decimal(r[axis]), r["list"]))
            selected[row["list"]] = row
            reasons[row["list"]].append(f"{direction} {label} in the selectable pool")
    for bas in LEVELS:
        for recognition in LEVELS:
            target = (bas, recognition)
            members = [row for row in ready if cell(row) == target]
            if not members or any(cell(row) == target for row in selected.values()):
                continue
            center = tuple(statistics.median(point(row)[axis] for row in members) for axis in range(2))
            row = min(members, key=lambda r: (distance(point(r), center), r["list"]))
            selected[row["list"]] = row
            reasons[row["list"]].append(f"Closest to the center of the {bas.lower()} BAS / {recognition.lower()} recognition cell")
    while len(selected) < 12:
        counts = Counter(cell(row) for row in selected.values())
        row = min((r for r in ready if r["list"] not in selected), key=lambda r: (
            counts[cell(r)], -min(distance(point(r), point(s)) for s in selected.values()), r["list"]
        ))
        selected[row["list"]] = row
        reasons[row["list"]].append(
            f"Adds a spread-out point in the {row['bas_category'].lower()} BAS / "
            f"{row['recognition_category'].lower()} recognition cell"
        )
    assert len(selected) == 12 and all(row["nvidia_status"] != "TESTED" for row in selected.values())
    proposals = []
    remaining = [r for r in ready if r["list"] not in selected]
    for name, row in sorted(selected.items()):
        alternate = min(remaining, key=lambda r: (cell(r) != cell(row), distance(point(r), point(row)), r["list"]))
        first, *additional = reasons[name]
        rationale = " and ".join([first, *(reason[0].lower() + reason[1:] for reason in additional)])
        proposals.append({**row, "selection_rationale": rationale + ".",
                          "replacement_candidate": alternate["list"],
                          "replacement_same_cell": cell(alternate) == cell(row)})
    return pool, ready, thresholds, proposals


def plot(out, pool, proposals, pilots, thresholds):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(11, 7), layout="constrained")
    proposed_names = {row["list"] for row in proposals}
    background = [row for row in pool if row["list"] not in proposed_names]
    for rows, color, marker, size, label in [
        (background, "#A9BAC4", "o", 35, f"Other non-pilot lists (n={len(background)})"),
        (proposals, "#006A69", "o", 70, "Proposed extension (n=12)"),
        (pilots, "#B84224", "D", 70, "NVIDIA pilot (n=3)"),
    ]:
        ax.scatter([float(row["bas"]) for row in rows], [float(row["human_false_recognition"]) for row in rows],
                   c=color, marker=marker, s=size, label=label, edgecolor="white", linewidth=.65, zorder=3)
    offsets = {"Cold": (-6, -14), "Wish": (5, 7), "Cup": (-4, -14), "Sleep": (-8, -14)}
    for row in proposals + pilots:
        dx, dy = offsets.get(row["list"], (5, 6))
        ax.annotate(row["list"], (float(row["bas"]), float(row["human_false_recognition"])),
                    xytext=(dx, dy), textcoords="offset points", fontsize=9,
                    ha="left" if dx > 0 else "right", color="#233647")
    for cut in thresholds["bas"]:
        ax.axvline(float(cut), linestyle="--", color="#CDD6DC", linewidth=1)
    for cut in thresholds["human_false_recognition"]:
        ax.axhline(float(cut), linestyle="--", color="#CDD6DC", linewidth=1)
    ax.set(xlim=(-.018, .465), ylim=(.07, .91), xlabel="Mean backward associative strength (BAS)",
           ylabel="Published human false-recognition probability",
           title="DRM lists for the proposed NVIDIA extension")
    ax.spines[["right", "top"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    fig.savefig(out / "selection_scatterplot.png", dpi=180)
    plt.close(fig)


def stats(rows):
    axes = ("bas", "human_false_recognition", "human_false_recall")
    values = {axis: [float(row[axis]) for row in rows] for axis in axes}
    x, y = [values[axis] for axis in axes[:2]]

    def ranks(values):
        frequencies = Counter(values)
        rank = {}
        start = 1
        for value, count in sorted(frequencies.items()):
            rank[value] = start + (count - 1) / 2
            start += count
        return [rank[value] for value in values]

    return {
        "n": len(rows),
        **{axis: {"min": min(v), "median": statistics.median(v), "max": max(v),
                  "mean": statistics.mean(v), "sample_sd": statistics.stdev(v)} for axis, v in values.items()},
        "pearson_bas_recognition": correlation(x, y),
        "spearman_bas_recognition": correlation(ranks(x), ranks(y)),
        "cells": {bas: {recognition: sum(row["bas_category"] == bas and row["recognition_category"] == recognition
                                        for row in rows) for recognition in LEVELS} for bas in LEVELS},
    }


def correlation(x, y):
    x_centered = [value - statistics.mean(x) for value in x]
    y_centered = [value - statistics.mean(y) for value in y]
    return sum(a * b for a, b in zip(x_centered, y_centered)) / math.sqrt(
        sum(a * a for a in x_centered) * sum(b * b for b in y_centered)
    )


def write_results(out):
    rows, foils = audit()
    pool, ready, thresholds, proposals = select(rows)
    by_foil = indexed(foils, "list")
    for row in proposals:
        row["approved_unrelated_foil"] = by_foil[row["list"]]["foil"]
    manifest = []
    for row in proposals:
        assert row["foil_status"] == "VERIFIED" and row["source_status"] == "MATCHES PUBLISHED VALUES"
        record = {"list_id": row["list"], **{f"studied_{idx:02}": word for idx, word in
                  enumerate(json.loads(row["studied_words_in_order"]), 1)}}
        for key in ("critical_lure", "approved_unrelated_foil", "human_false_recall", "human_false_recognition",
                    "bas", "bas_source", "rates_source", "stimuli_source", "selection_rationale",
                    "replacement_candidate", "source_notes"):
            record[key] = row[key]
        record["source_files"] = f"data/verified/appendix_a.csv; data/verified/appendix_b.csv; {FROZEN}; {JOINED}"
        record["validation_status"] = "STIMULI VALIDATED; NVIDIA EXTENSION APPROVAL PENDING"
        manifest.append(record)
    write_csv(out, "51_list_audit.csv", rows)
    write_csv(out, "critical_lure_foil_audit.csv", foils)
    write_csv(out, "proposed_12_lists.csv", proposals)
    write_csv(out, "extension_manifest.csv", manifest)
    checks = {"thresholds": {axis: list(map(str, cuts)) for axis, cuts in thresholds.items()},
              "complete_case_pool": stats(rows), "non_pilot_pool": stats(pool),
              "selectable_pool": stats(ready), "proposed": stats(proposals)}
    (out / "selection_checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    plot(out, pool, proposals, [row for row in rows if row["nvidia_status"] == "TESTED"], thresholds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    write_results(args.output)
