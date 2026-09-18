"""Join frozen per-list criteria without rounding, fitting, or source edits."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd

from similarity.common import ROOT
from tools.validate import validate_appendices
from tools.validate_criterion import _normalized, validate_chang
from tools.verify_checksums import verify_manifest

OUTPUT = ROOT / "data/criterion.csv"
MAPPING = {
    "false_recall_2001": ("roediger", "false_recall"),
    "false_recognition_2001": ("roediger", "false_recognition"),
    "false_recognition_2025": ("chang", "false_recognition_raw"),
    "gist_rating_2025": ("chang", "mean_gist_strength"),
    "veridical_recall_2001": ("roediger", "veridical_recall"),
}
COLUMNS = ("list", *MAPPING)


def read_strings(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def load_sources():
    for directory in ("v1.0", "criterion"):
        verify_manifest(ROOT / "data" / directory / "SHA256SUMS")
    a = read_strings(ROOT / "data/v1.0/appendix_a.csv")
    b = read_strings(ROOT / "data/v1.0/appendix_b.csv")
    chang = read_strings(ROOT / "data/criterion/chang_2025.csv")
    validate_appendices(a, b, require_complete_tables=True)
    validate_chang(chang, a["list"].drop_duplicates())
    return b, chang


def keyed(frame):
    keys = _normalized(frame["critical_item"])
    if len(keys) != 55 or len(set(keys)) != 55 or any(not key for key in keys):
        raise ValueError("Require 55 unique nonblank normalized list keys")
    return dict(zip(keys, frame.to_dict("records")))


def assemble(roediger, chang):
    sources = {"roediger": keyed(roediger), "chang": keyed(chang)}
    if set(sources["roediger"]) != set(sources["chang"]):
        raise ValueError("Source list-key sets differ")
    # Preserve frozen Appendix B order; join by identity, never row position.
    rows = []
    for key in sources["roediger"]:
        rows.append({"list": key, **{
            target: sources[source][key][field]
            for target, (source, field) in MAPPING.items()
        }})
    table = pd.DataFrame(rows, columns=COLUMNS)
    validate_table(table, roediger, chang)
    return table


def validate_table(table, roediger, chang):
    if tuple(table.columns) != COLUMNS:
        raise ValueError("Criterion column names/order mismatch")
    sources = {"roediger": keyed(roediger), "chang": keyed(chang)}
    if set(sources["roediger"]) != set(sources["chang"]):
        raise ValueError("Source list-key sets differ")
    if table["list"].tolist() != list(sources["roediger"]):
        raise ValueError("Require exactly 55 canonical keys in Appendix B order")
    for row in table.to_dict("records"):
        for target, (source, field) in MAPPING.items():
            value = row[target]
            try:
                number = Decimal(value)
            except (InvalidOperation, TypeError, ValueError) as error:
                raise ValueError(f"{row['list']}: {target} is not numeric") from error
            lower, upper = (1, 7) if target == "gist_rating_2025" else (0, 1)
            if not number.is_finite() or not lower <= number <= upper:
                raise ValueError(f"{row['list']}: {target} outside [{lower}, {upper}]")
            if value != sources[source][row["list"]][field]:
                raise ValueError(f"{row['list']}: {target} differs from {source}.{field}")


def run(output=OUTPUT, *, check=False):
    output = Path(output)
    roediger, chang = load_sources()
    if check:
        validate_table(read_strings(output), roediger, chang)
    else:
        # A custom output must never overwrite frozen sources or their manifests.
        resolved = output.resolve()
        protected = (ROOT / "data/v1.0", ROOT / "data/criterion", ROOT / "data/verified")
        if any(directory.resolve() in resolved.parents for directory in protected):
            raise ValueError("Output must be outside frozen source directories")
        table = assemble(roediger, chang)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(table.to_dict("records"))
        validate_table(read_strings(output), roediger, chang)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="Validate without writing")
    args = parser.parse_args()
    path = run(args.output, check=args.check)
    print(f"{'Validated' if args.check else 'Wrote and validated'} {path}: "
          "55 unique lists; 275 criterion values match source text exactly")


if __name__ == "__main__":
    main()
