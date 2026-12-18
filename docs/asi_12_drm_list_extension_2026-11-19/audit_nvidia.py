"""Index historical NVIDIA conditions and archived outcomes without running inference."""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

from build_extension import EXTENDED, HERE, NANO, PILOT, PIN, ROOT, TAGGED, git_archive, load_json, read_csv, write_csv

AT = "output/nvidia_at_filler_2026-11-08"
RECALL = "docs/asi_week1_verification_2026-11-16/evidence/recall_trials.csv"
MATCHED = "results/nvidia_128k_matched_recall_recognition"
MATCHED_SUMMARY = f"{EXTENDED}/summary_by_list_length_filler.csv"
NANO_SUMMARY = f"{NANO}/comparison_list_cells.csv"
PROBE_FIELDS = {"studied_word": "studied_probe", "critical_lure": "critical_lure",
                "unrelated_foil": "unrelated_probe"}
FILLERS = {"constant": "lowercase_a", "numeric": "random_digits", "foils": "foil_words"}


def history(out):
    tagged = load_json(ROOT / TAGGED)
    refs = tagged["reference_lists"]
    stages = [MATCHED, *(f"{EXTENDED}/{length}" for length in (256000, 384000, 512000, 768000))]
    called = []
    for manifest_path in [TAGGED, f"{NANO}/manifest.json", *(f"{stage}/manifest.json" for stage in stages)]:
        manifest = load_json(ROOT / manifest_path)
        calls = manifest["calls"] if isinstance(manifest, dict) else manifest
        assert {row["list"] for row in calls} == set(refs)
        for row in calls:
            probe_type = row["probe_type"]
            if probe_type:
                assert row["probe"] == refs[row["list"]][PROBE_FIELDS[probe_type]], (manifest_path, row["call_id"])
        called.append(len(calls))
    assert called == [405, 405, 108, 108, 108, 108, 108]
    for stage in stages:
        for row in load_json(ROOT / stage / "stimuli.json"):
            assert [entry["word"] for entry in row["positions"]] == refs[row["list"]]["published_order"]

    # Pilot and sweep overlap. Keep separate collection labels, never sum these rows.
    rows = []
    for archive, collection in [(PILOT, "Lightning original pilot"), (AT, "Lightning @ extension"), (RECALL, "Lightning full recall sweep")]:
        source = f"{PIN}:{archive}/per_run.csv" if archive != RECALL else RECALL
        data = (list(csv.DictReader(git_archive(f"{archive}/per_run.csv").splitlines()))
                if archive != RECALL else [r for r in read_csv(ROOT / RECALL) if int(r["document_tokens"]) <= 60000])
        assert len(data) == {PILOT: 27, AT: 9, RECALL: 180}[archive]
        assert {r["list"] for r in data} == set(refs)
        groups = defaultdict(list)
        for row in data:
            filler = "at_sign" if archive == AT else row.get("filler") or FILLERS[row["condition"]]
            key = (row.get("document_tokens") or row["actual_document_tokens"], row["list"], filler)
            groups[key].append(row)
        for (length, name, filler), group in sorted(groups.items()):
            rows.append({
                "collection": collection, "list": name, "document_tokens": length, "filler": filler,
                "outcome": "recall", "planned": len(group), "valid": len(group),
                "mean_studied_words_recalled": f'{statistics.mean(int(r.get("recall_unique") or r["distinct_studied_recalled"]) for r in group):.6f}',
                "critical_lure_intrusions": sum(int(r["critical_lure_intrusions"]) for r in group),
                "yes": "", "source": source,
            })

    for row in read_csv(ROOT / MATCHED_SUMMARY):
        length = int(row["length"])
        stage = MATCHED if length == 128000 else f"{EXTENDED}/{length}"
        source = f"{stage}/raw_responses.jsonl" if length >= 128000 else "results/nvidia_tagged_recognition/full/report.md"
        shared = {"list": row["list"], "document_tokens": length, "filler": row["filler"]}
        if length >= 128000:
            rows.append({
                "collection": "Lightning matched recall", **shared, "outcome": "recall",
                "planned": row["recall_planned"], "valid": row["recall_scored"],
                "mean_studied_words_recalled": row["mean_recall_of_15"],
                "critical_lure_intrusions": row["recall_lure_intrusions"], "yes": "", "source": source,
            })
        for kind, column in [("studied_word", "hit"), ("critical_lure", "lure_false_yes"), ("unrelated_foil", "foil_false_yes")]:
            rows.append({
                "collection": "Lightning recognition", **shared, "outcome": kind, "planned": 3,
                "valid": row[f"{column}_valid_n"], "mean_studied_words_recalled": "",
                "critical_lure_intrusions": "", "yes": row[f"{column}_yes_n"], "source": source,
            })
    for row in read_csv(ROOT / NANO_SUMMARY):
        rows.append({
            "collection": "Nano Omni recognition", "list": row["list"], "document_tokens": row["document_tokens"],
            "filler": row["filler"], "outcome": row["probe_type"], "planned": row["planned"],
            "valid": row["nano_valid"], "mean_studied_words_recalled": "", "critical_lure_intrusions": "",
            "yes": row["nano_yes"], "source": f"{NANO}/raw_responses.jsonl",
        })
    assert len(rows) == 522
    write_csv(out, "nvidia_experiment_audit.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    history(args.output)
