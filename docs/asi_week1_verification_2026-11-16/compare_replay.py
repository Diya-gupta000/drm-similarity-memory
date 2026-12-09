"""Compare scratch replay tables and PNGs with frozen originals.

Run: python compare_replay.py REPOSITORY SCRATCH_PROJECT EVIDENCE_OUTPUT
Run the original analysis commands and verify_recall.py first.
"""
import argparse
import hashlib
import inspect
import io
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageChops

from verify_recall import AT, EXTENDED, MATCHED, PILOT, SWEEP, csvrows, write_csv

COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
RESULTS = ("nvidia_tagged_recognition", "nvidia_nano_omni_recognition", MATCHED, EXTENDED,
           "nvidia_recognition_paired_analysis", "nvidia_lightning_digits_only")


def legacy_figures(scratch):
    sys.path.insert(0, str(scratch / "results" / EXTENDED))
    import analyze_stress as plots
    code = inspect.getsource(plots.figure)
    code = code.replace("    if by_list:\n        metrics = (",
                        "    if not by_list:\n        metrics = metrics[:6]\n    if by_list:\n        metrics = (")
    code = code.replace("3 if by_list else 4,", "3,").replace("else (11, 12)", "else (11, 9.5)")
    namespace = dict(vars(plots))
    exec(code, namespace)
    fields = ("mean_recall_of_15", "hit_rate", "lure_false_yes_rate", "foil_false_yes_rate",
              "recall_omission_rate", "recall_any_lure_trial_rate")
    rows = csvrows(scratch / "results" / EXTENDED / "summary_by_length_filler.csv")
    for row in rows:
        row["length"] = int(row["length"])
        for field in fields:
            row[field] = float(row[field])
    figures = {}
    for length in (256000, 384000):
        path = scratch / f"legacy-{length}.png"
        namespace["figure"](path, [row for row in rows if row["length"] <= length], [])
        figures[Path("results") / EXTENDED / str(length) / "length_comparison.png"] = path
    return figures


def check_recall(scratch, out):
    trials_by_cell = defaultdict(list)
    for row in csvrows(out / "recall_trials.csv"):
        trials_by_cell[int(row["document_tokens"]), row["filler"], row["list"]].append(int(row["recall_unique"]))
    short_map = {"constant": "lowercase_a", "numeric": "random_digits", "at": "at_sign", "foils": "foil_words"}
    short = csvrows(scratch / "output" / SWEEP / "individual_list_scores.csv")
    for row in short:
        vals = trials_by_cell[int(row["length"]), short_map[row["filler"]], row["list"]]
        assert abs(Fraction(sum(vals), len(vals)) - float(row["mean"])) < 1e-12
    long = csvrows(scratch / "results" / EXTENDED / "summary_by_list_length_filler.csv")
    for row in long:
        vals = trials_by_cell[int(row["length"]), row["filler"], row["list"]]
        assert abs(Fraction(sum(vals), len(vals)) - float(row["mean_recall_of_15"])) < 1e-12
    print(f"Independent recall means matched {len(short)} sweep and {len(long)} matched list/filler/length rows.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    repo, scratch, out = (p.resolve() for p in (args.repo, args.scratch, args.output))
    legacy = legacy_figures(scratch)
    check_recall(scratch, out)
    paths = []
    for name in (PILOT, AT, SWEEP):
        prefix = Path("output", name)
        paths.extend(Path(line) for line in subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", COMMIT, str(prefix)], cwd=repo
        ).decode().splitlines())
    for name in RESULTS:
        paths.extend(p.relative_to(repo) for p in (repo / "results" / name).rglob("*") if p.is_file())
    tables, figures = [], []
    for path in sorted(paths):
        if path.suffix not in (".csv", ".png") or path.name == "smoke_scores.csv":
            continue
        if path.parts[0] == "output":
            original = subprocess.check_output(["git", "show", f"{COMMIT}:{path}"], cwd=repo)
        else:
            original = (repo / path).read_bytes()
        candidate = legacy.get(path, scratch / path).read_bytes()
        row = {"artifact": str(path), "original_sha256": hashlib.sha256(original).hexdigest(),
               "replay_sha256": hashlib.sha256(candidate).hexdigest()}
        if path.suffix == ".csv":
            assert original == candidate, path
            tables.append({**row, "comparison": "BYTE_IDENTICAL"})
        else:
            a, b = [Image.open(io.BytesIO(x)).convert("RGB") for x in (original, candidate)]
            assert a.size == b.size and ImageChops.difference(a, b).getbbox() is None, path
            figures.append({**row, "comparison": "LEGACY_LAYOUT_PIXELS_IDENTICAL" if path in legacy else
                            "BYTE_IDENTICAL" if original == candidate else "PIXELS_IDENTICAL",
                            "size_px": "x".join(map(str, a.size))})
    write_csv(out / "table_comparison.csv", tables)
    write_csv(out / "figure_comparison.csv", figures)
    print(f"Verified {len(tables)} CSVs byte-for-byte and {len(figures)} PNGs pixel-for-pixel.")


if __name__ == "__main__":
    main()
