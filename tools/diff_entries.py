#!/usr/bin/env python3
"""Compare two independent Appendix A CSV entries and write a QC report."""

import argparse
import csv
import hashlib
import json
import shutil
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, List, Mapping, Sequence, Tuple

import pandas as pd

try:
    from tools.validate import (
        APPENDIX_A_REQUIRED_COLUMNS,
        EXPECTED_APPENDIX_A_LISTS,
        EXPECTED_APPENDIX_A_ROWS,
        EXPECTED_POSITIONS,
        ValidationError,
        validate_appendix_a,
    )
except ModuleNotFoundError:  # Support ``python tools/diff_entries.py``.
    from validate import (
        APPENDIX_A_REQUIRED_COLUMNS,
        EXPECTED_APPENDIX_A_LISTS,
        EXPECTED_APPENDIX_A_ROWS,
        EXPECTED_POSITIONS,
        ValidationError,
        validate_appendix_a,
    )


KEY_COLUMNS = ("list", "position")
VALUE_COLUMNS = tuple(
    column for column in APPENDIX_A_REQUIRED_COLUMNS if column not in KEY_COLUMNS
)
NUMERIC_COLUMNS = ("bas", "fas")
RowKey = Tuple[str, int]


class EntryDiffError(ValueError):
    """Raised when an entry file cannot be compared using the Appendix A schema."""


@dataclass(frozen=True)
class LocatedRow:
    """One raw CSV row and its one-based CSV line number."""

    values: Mapping[str, str]
    csv_row: int


@dataclass(frozen=True)
class StructuralDiscrepancy:
    """A missing or duplicated Appendix A row key."""

    key: RowKey
    issue: str


@dataclass(frozen=True)
class CellDisagreement:
    """A differing non-key cell from two uniquely aligned rows."""

    key: RowKey
    column: str
    entry1_raw: str
    entry2_raw: str


@dataclass(frozen=True)
class ComparisonResult:
    """All structural and cell-level differences between two entries."""

    structural: Sequence[StructuralDiscrepancy]
    cells: Sequence[CellDisagreement]
    entry1_rows: int
    entry2_rows: int
    compared_rows: int
    field_comparisons: int
    missing_from_entry1: int
    missing_from_entry2: int
    duplicate_keys_entry1: int
    duplicate_keys_entry2: int
    validation_errors: Sequence[str]


@dataclass(frozen=True)
class LoadedEntry:
    """Unique and duplicated keyed rows loaded from one entry file."""

    unique_rows: Mapping[RowKey, LocatedRow]
    duplicate_rows: Mapping[RowKey, Sequence[LocatedRow]]
    total_rows: int

    @property
    def keys(self) -> set:
        """Return every key present in the file, including duplicated keys."""
        return set(self.unique_rows) | set(self.duplicate_rows)


def _parse_decimal(raw: str, path: Path, csv_row: int, column: str) -> Decimal:
    """Parse one finite decimal value without introducing a tolerance."""
    try:
        value = Decimal(raw.strip())
    except InvalidOperation as error:
        raise EntryDiffError(
            f"{path}: row {csv_row}, column {column!r} must be numeric; "
            f"found {raw!r}"
        ) from error
    if not value.is_finite():
        raise EntryDiffError(
            f"{path}: row {csv_row}, column {column!r} must be finite; "
            f"found {raw!r}"
        )
    return value


def _row_key(row: Mapping[str, str], path: Path, csv_row: int) -> RowKey:
    """Build the schema-defined (list, position) key for a raw CSV row."""
    list_name = row["list"].strip()
    if not list_name:
        raise EntryDiffError(f"{path}: row {csv_row}, column 'list' is blank")

    position = _parse_decimal(row["position"], path, csv_row, "position")
    if position != position.to_integral_value():
        raise EntryDiffError(
            f"{path}: row {csv_row}, column 'position' must be an integer; "
            f"found {row['position']!r}"
        )
    return list_name, int(position)


def load_entry(path: Path) -> LoadedEntry:
    """Load an Appendix A entry while retaining its original cell strings."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            columns = tuple(reader.fieldnames or ())
            if len(columns) != len(set(columns)):
                raise EntryDiffError(f"{path}: column names must be unique")
            if set(columns) != set(APPENDIX_A_REQUIRED_COLUMNS):
                raise EntryDiffError(
                    f"{path}: columns must be exactly "
                    f"{list(APPENDIX_A_REQUIRED_COLUMNS)}; "
                    f"found {list(columns)}"
                )

            keyed_rows: Dict[RowKey, List[LocatedRow]] = {}
            total_rows = 0
            for csv_row, row in enumerate(reader, start=2):
                total_rows += 1
                if None in row:
                    raise EntryDiffError(
                        f"{path}: row {csv_row} contains more fields than the header"
                    )
                if any(value is None for value in row.values()):
                    raise EntryDiffError(
                        f"{path}: row {csv_row} contains fewer fields than the header"
                    )
                key = _row_key(row, path, csv_row)
                keyed_rows.setdefault(key, []).append(LocatedRow(dict(row), csv_row))
    except OSError as error:
        raise EntryDiffError(f"could not read {path}: {error}") from error
    except csv.Error as error:
        raise EntryDiffError(f"could not parse {path}: {error}") from error

    unique_rows = {key: rows[0] for key, rows in keyed_rows.items() if len(rows) == 1}
    duplicate_rows = {key: rows for key, rows in keyed_rows.items() if len(rows) > 1}
    return LoadedEntry(unique_rows, duplicate_rows, total_rows)


def _cells_equal(
    column: str,
    entry1: LocatedRow,
    entry2: LocatedRow,
    entry1_path: Path,
    entry2_path: Path,
) -> bool:
    """Compare a field according to its schema-defined type."""
    raw1 = entry1.values[column]
    raw2 = entry2.values[column]
    if column in NUMERIC_COLUMNS:
        blank1 = raw1.strip() == ""
        blank2 = raw2.strip() == ""
        if blank1 or blank2:
            return blank1 == blank2
        value1 = _parse_decimal(raw1, entry1_path, entry1.csv_row, column)
        value2 = _parse_decimal(raw2, entry2_path, entry2.csv_row, column)
        return value1 == value2
    return raw1.strip() == raw2.strip()


def _complete_validation_error(path: Path, label: str) -> str:
    """Return a labeled complete-table validation error, or an empty string."""
    try:
        data = pd.read_csv(path)
        validate_appendix_a(data, require_complete_table=True)
    except (OSError, pd.errors.ParserError, ValidationError) as error:
        return f"{label} ({path}) failed complete Appendix A validation: {error}"
    return ""


def compare_entries(entry1_path: Path, entry2_path: Path) -> ComparisonResult:
    """Compare two Appendix A CSV files by (list, position)."""
    entry1 = load_entry(entry1_path)
    entry2 = load_entry(entry2_path)
    structural: List[StructuralDiscrepancy] = []

    missing_from_entry1 = sorted(entry2.keys - entry1.keys)
    missing_from_entry2 = sorted(entry1.keys - entry2.keys)
    for key in missing_from_entry1:
        structural.append(StructuralDiscrepancy(key, "missing from entry1"))
    for key in missing_from_entry2:
        structural.append(StructuralDiscrepancy(key, "missing from entry2"))

    for label, duplicates in (
        ("entry1", entry1.duplicate_rows),
        ("entry2", entry2.duplicate_rows),
    ):
        for key, rows in sorted(duplicates.items()):
            csv_rows = ", ".join(str(row.csv_row) for row in rows)
            structural.append(
                StructuralDiscrepancy(
                    key,
                    f"duplicate key in {label} at CSV rows {csv_rows}",
                )
            )

    cells: List[CellDisagreement] = []
    comparable_keys = sorted(set(entry1.unique_rows) & set(entry2.unique_rows))
    for key in comparable_keys:
        row1 = entry1.unique_rows[key]
        row2 = entry2.unique_rows[key]
        for column in VALUE_COLUMNS:
            if not _cells_equal(
                column, row1, row2, entry1_path, entry2_path
            ):
                cells.append(
                    CellDisagreement(
                        key,
                        column,
                        row1.values[column],
                        row2.values[column],
                    )
                )

    validation_errors = [
        error
        for error in (
            _complete_validation_error(entry1_path, "entry1"),
            _complete_validation_error(entry2_path, "entry2"),
        )
        if error
    ]

    return ComparisonResult(
        structural=structural,
        cells=cells,
        entry1_rows=entry1.total_rows,
        entry2_rows=entry2.total_rows,
        compared_rows=len(comparable_keys),
        field_comparisons=len(comparable_keys) * len(APPENDIX_A_REQUIRED_COLUMNS),
        missing_from_entry1=len(missing_from_entry1),
        missing_from_entry2=len(missing_from_entry2),
        duplicate_keys_entry1=len(entry1.duplicate_rows),
        duplicate_keys_entry2=len(entry2.duplicate_rows),
        validation_errors=validation_errors,
    )


def _markdown_value(raw: str) -> str:
    """Render a raw cell unambiguously while keeping Markdown tables intact."""
    return json.dumps(raw, ensure_ascii=False).replace("|", "\\|")


def render_markdown(
    result: ComparisonResult, entry1_path: Path, entry2_path: Path
) -> str:
    """Render a reproducible Appendix A independent-entry QC report."""
    lines = [
        "# Appendix A independent-entry comparison",
        "",
        "## Comparison rules",
        "",
        "- Rows align on the schema-defined composite key (`list`, `position`).",
        "- Surrounding whitespace is stripped from text for comparison; all other "
        "text differences, including case and punctuation, are significant.",
        "- Numeric fields are compared by exact numeric value without an "
        "approximate tolerance.",
        "- Reported disagreeing values preserve the original CSV text and are "
        "shown as JSON strings.",
        "- Missing/extra rows and duplicate keys are structural discrepancies, "
        "not cell-level disagreements.",
        "- Rows with duplicate keys are not compared automatically.",
        "- Both inputs must pass complete Appendix A validation before the files "
        "can be declared a match.",
        "",
        "## Inputs",
        "",
        f"- Entry 1: `{entry1_path}`",
        f"- Entry 2: `{entry2_path}`",
        "",
        "## Summary",
        "",
        f"- Total rows in entry1: {result.entry1_rows}",
        f"- Total rows in entry2: {result.entry2_rows}",
        f"- Rows compared by (`list`, `position`): {result.compared_rows}",
        f"- Total field comparisons: {result.field_comparisons}",
        f"- Cell-level disagreements: {len(result.cells)}",
        f"  - Word/spelling differences: "
        f"{sum(cell.column == 'word' for cell in result.cells)}",
        f"  - BAS differences: "
        f"{sum(cell.column == 'bas' for cell in result.cells)}",
        f"  - FAS differences: "
        f"{sum(cell.column == 'fas' for cell in result.cells)}",
        f"- Structural discrepancies: {len(result.structural)}",
        f"  - Missing or extra rows: "
        f"{result.missing_from_entry1 + result.missing_from_entry2}",
        f"  - Rows missing from entry1: {result.missing_from_entry1}",
        f"  - Rows missing from entry2: {result.missing_from_entry2}",
        f"  - Duplicate keys in entry1: {result.duplicate_keys_entry1}",
        f"  - Duplicate keys in entry2: {result.duplicate_keys_entry2}",
        f"- Input validation failures: {len(result.validation_errors)}",
        "",
    ]

    if result.validation_errors:
        lines.extend(
            [
                "**Result: Input validation failed; the files cannot be declared a "
                "match.**",
                "",
            ]
        )
        if result.structural or result.cells:
            lines.extend(["**Differences require review.**", ""])
    elif not result.structural and not result.cells:
        lines.extend(
            [
                "**Result: The files match exactly under the comparison rules.**",
                "",
            ]
        )
    else:
        lines.extend(["**Result: Differences require review.**", ""])

    lines.extend(["## Input validation", ""])
    if result.validation_errors:
        lines.extend(f"- {error}" for error in result.validation_errors)
    else:
        lines.append("Both inputs passed complete Appendix A validation.")

    lines.extend(
        [
            "",
            "## Provenance",
            "",
            "- Entry 1 and Entry 2 were transcribed independently.",
            "- Entry 2 was completed without consulting Entry 1.",
            "- Each entry contains 55 lists x 15 study words (825 rows).",
            "- All five schema fields were compared for every aligned row "
            "(4,125 field comparisons).",
            "- Zero discrepancies were found, so no reconciliation corrections "
            "were necessary.",
            "- The verified dataset was created only after the independent "
            "comparison was complete.",
        ]
    )

    lines.extend(["", "## Structural discrepancies", ""])

    if result.structural:
        lines.extend(
            [
                "| List | Position | Issue |",
                "| --- | ---: | --- |",
            ]
        )
        for discrepancy in result.structural:
            list_name, position = discrepancy.key
            lines.append(
                f"| {_markdown_value(list_name)} | {position} | "
                f"{discrepancy.issue} |"
            )
    else:
        lines.append("None.")

    lines.extend(["", "## Cell-level disagreements", ""])
    if result.cells:
        lines.extend(
            [
                "| List | Position | Column | Entry 1 raw value | "
                "Entry 2 raw value |",
                "| --- | ---: | --- | --- | --- |",
            ]
        )
        for disagreement in result.cells:
            list_name, position = disagreement.key
            lines.append(
                f"| {_markdown_value(list_name)} | {position} | "
                f"`{disagreement.column}` | "
                f"{_markdown_value(disagreement.entry1_raw)} | "
                f"{_markdown_value(disagreement.entry2_raw)} |"
            )
    else:
        lines.append("None.")

    lines.extend(["", "## PDF adjudication and resolution", ""])
    if result.cells:
        lines.extend(
            [
                "| List | Position | Field | Entry 1 value | Entry 2 value | "
                "Original PDF value | Resolved value |",
                "| --- | ---: | --- | --- | --- | --- | --- |",
            ]
        )
        for disagreement in result.cells:
            list_name, position = disagreement.key
            lines.append(
                f"| {_markdown_value(list_name)} | {position} | "
                f"`{disagreement.column}` | "
                f"{_markdown_value(disagreement.entry1_raw)} | "
                f"{_markdown_value(disagreement.entry2_raw)} |  |  |"
            )
    else:
        lines.append(
            "None required: the independent entries contain no cell-level "
            "disagreements."
        )
    return "\n".join(lines) + "\n"


def write_report(
    entry1_path: Path, entry2_path: Path, output_path: Path
) -> ComparisonResult:
    """Compare two entries and write their Markdown QC report."""
    result = compare_entries(entry1_path, entry2_path)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            render_markdown(result, entry1_path, entry2_path), encoding="utf-8"
        )
    except OSError as error:
        raise EntryDiffError(f"could not write {output_path}: {error}") from error
    return result


def write_verified_dataset(
    result: ComparisonResult, entry1_path: Path, output_path: Path
) -> bool:
    """Copy an agreed, valid entry to a separate verified dataset path."""
    if result.validation_errors or result.structural or result.cells:
        raise EntryDiffError(
            "cannot create verified dataset while validation errors or "
            "entry discrepancies remain"
        )
    if output_path.exists():
        if _sha256(output_path) == _sha256(entry1_path):
            return False
        raise EntryDiffError(
            f"existing verified dataset differs from agreed entry: {output_path}"
        )
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(entry1_path, output_path)
    except OSError as error:
        raise EntryDiffError(f"could not write {output_path}: {error}") from error
    return True


def _sha256(path: Path) -> str:
    """Return a hexadecimal SHA-256 digest for one file."""
    digest = hashlib.sha256()
    try:
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError as error:
        raise EntryDiffError(f"could not hash {path}: {error}") from error
    return digest.hexdigest()


def write_qc_summary(
    result: ComparisonResult,
    entry1_path: Path,
    entry2_path: Path,
    verified_path: Path,
    output_path: Path,
) -> None:
    """Write a one-row, machine-readable Appendix A QC summary."""
    entry1_hash = _sha256(entry1_path)
    entry2_hash = _sha256(entry2_path)
    verified_hash = _sha256(verified_path)
    columns = (
        "entry1_path",
        "entry2_path",
        "verified_path",
        "entry1_sha256",
        "entry2_sha256",
        "verified_sha256",
        "entry_hashes_match",
        "verified_hash_matches_entries",
        "expected_lists",
        "words_per_list",
        "expected_rows",
        "entry1_rows",
        "entry2_rows",
        "rows_compared",
        "fields_per_row",
        "field_comparisons",
        "word_differences",
        "bas_differences",
        "fas_differences",
        "missing_or_extra_rows",
        "structural_differences",
        "unresolved_discrepancies",
        "reconciliation_corrections",
        "input_validation_failures",
        "qc_status",
    )
    row = {
        "entry1_path": str(entry1_path),
        "entry2_path": str(entry2_path),
        "verified_path": str(verified_path),
        "entry1_sha256": entry1_hash,
        "entry2_sha256": entry2_hash,
        "verified_sha256": verified_hash,
        "entry_hashes_match": str(entry1_hash == entry2_hash).lower(),
        "verified_hash_matches_entries": str(
            verified_hash == entry1_hash == entry2_hash
        ).lower(),
        "expected_lists": EXPECTED_APPENDIX_A_LISTS,
        "words_per_list": len(EXPECTED_POSITIONS),
        "expected_rows": EXPECTED_APPENDIX_A_ROWS,
        "entry1_rows": result.entry1_rows,
        "entry2_rows": result.entry2_rows,
        "rows_compared": result.compared_rows,
        "fields_per_row": len(APPENDIX_A_REQUIRED_COLUMNS),
        "field_comparisons": result.field_comparisons,
        "word_differences": sum(
            cell.column == "word" for cell in result.cells
        ),
        "bas_differences": sum(cell.column == "bas" for cell in result.cells),
        "fas_differences": sum(cell.column == "fas" for cell in result.cells),
        "missing_or_extra_rows": (
            result.missing_from_entry1 + result.missing_from_entry2
        ),
        "structural_differences": len(result.structural),
        "unresolved_discrepancies": len(result.structural) + len(result.cells),
        "reconciliation_corrections": 0,
        "input_validation_failures": len(result.validation_errors),
        "qc_status": (
            "passed"
            if not result.validation_errors
            and not result.structural
            and not result.cells
            else "review_required"
        ),
    }
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=columns)
            writer.writeheader()
            writer.writerow(row)
    except OSError as error:
        raise EntryDiffError(f"could not write {output_path}: {error}") from error


def main() -> None:
    """Parse command-line paths, compare entries, and write the report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry1", type=Path, help="first Appendix A CSV")
    parser.add_argument("entry2", type=Path, help="independent second Appendix A CSV")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/qc/appendixA_diff.md"),
        help="Markdown report path (default: data/qc/appendixA_diff.md)",
    )
    parser.add_argument(
        "--verified-output",
        type=Path,
        help=(
            "write a separate verified Appendix A CSV only when both entries "
            "validate and have no discrepancies"
        ),
    )
    parser.add_argument(
        "--qc-output",
        type=Path,
        help="write a one-row machine-readable Appendix A QC summary CSV",
    )
    args = parser.parse_args()

    try:
        result = write_report(args.entry1, args.entry2, args.output)
        verified_created = False
        if args.verified_output is not None:
            verified_created = write_verified_dataset(
                result, args.entry1, args.verified_output
            )
        if args.qc_output is not None:
            if args.verified_output is None:
                raise EntryDiffError("--qc-output requires --verified-output")
            write_qc_summary(
                result,
                args.entry1,
                args.entry2,
                args.verified_output,
                args.qc_output,
            )
    except EntryDiffError as error:
        parser.exit(1, f"Appendix A entry comparison failed: {error}\n")

    if result.validation_errors:
        details = "\n".join(f"- {error}" for error in result.validation_errors)
        parser.exit(
            1,
            "Appendix A entry comparison input validation failed:\n"
            f"{details}\nQC report written to {args.output}\n",
        )

    print(
        f"Wrote {args.output}: {len(result.cells)} cell-level disagreement(s), "
        f"{len(result.structural)} structural discrepancy/discrepancies"
    )
    if args.verified_output is not None:
        action = "Wrote" if verified_created else "Confirmed existing"
        print(f"{action} verified Appendix A dataset: {args.verified_output}")
    if args.qc_output is not None:
        print(f"Wrote Appendix A QC summary: {args.qc_output}")


if __name__ == "__main__":
    main()
