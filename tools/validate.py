#!/usr/bin/env python3
"""Validate Appendix A and Appendix B DRM data files."""

import argparse
from pathlib import Path
from typing import Optional

import pandas as pd


APPENDIX_A_REQUIRED_COLUMNS = ("list", "position", "word", "bas", "fas")
APPENDIX_B_REQUIRED_COLUMNS = (
    "critical_item",
    "false_recall",
    "false_recognition",
    "length",
    "log_frequency",
    "concreteness",
    "mean_fas",
    "mean_bas",
    "connectivity",
    "veridical_recall",
    "raw_frequency",
    "orthographic_distinctiveness",
    "coltheart_n",
)
APPENDIX_B_PROBABILITY_COLUMNS = (
    "false_recognition",
    "mean_fas",
    "mean_bas",
    "veridical_recall",
)
EXPECTED_POSITIONS = set(range(1, 16))


class ValidationError(ValueError):
    """Raised when Appendix A or Appendix B data violates its schema."""


def _require_nonmissing_text(data: pd.DataFrame, column: str) -> None:
    """Require every value in a column to contain non-whitespace text."""
    missing = data[column].isna() | data[column].astype(str).str.strip().eq("")
    if missing.any():
        raise ValidationError(f"{column} contains missing or blank values")


def _require_numeric_range(
    data: pd.DataFrame,
    column: str,
    minimum: float = 0,
    maximum: float = 1,
    identifier_column: Optional[str] = None,
) -> None:
    """Require a numeric column whose values fall in a closed interval."""
    try:
        values = pd.to_numeric(data[column], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{column} must be numeric") from error

    if values.isna().any():
        raise ValidationError(f"{column} must be numeric and not missing")
    invalid = ~values.between(minimum, maximum, inclusive="both")
    if invalid.any():
        row_position = invalid.to_numpy().nonzero()[0][0]
        location = ""
        if identifier_column is not None:
            location = (
                f"; critical item {data.iloc[row_position][identifier_column]!r}, "
                f"row {row_position + 2}, column {column!r} has "
                f"invalid value {data.iloc[row_position][column]}"
            )
        raise ValidationError(
            f"{column} must be between {minimum:g} and {maximum:g} inclusive"
            f"{location}"
        )


def _require_nonnegative_numeric(
    data: pd.DataFrame, column: str, identifier_column: Optional[str] = None
) -> None:
    """Require non-missing numeric values greater than or equal to zero."""
    try:
        values = pd.to_numeric(data[column], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{column} must be numeric") from error

    if values.isna().any():
        raise ValidationError(f"{column} must be numeric and not missing")
    invalid = values < 0
    if invalid.any():
        row_position = invalid.to_numpy().nonzero()[0][0]
        location = ""
        if identifier_column is not None:
            location = (
                f"; critical item {data.iloc[row_position][identifier_column]!r}, "
                f"row {row_position + 2}, column {column!r} has invalid value "
                f"{data.iloc[row_position][column]}"
            )
        raise ValidationError(f"{column} must be nonnegative{location}")


def validate_appendix_a(data: pd.DataFrame) -> None:
    """Validate Appendix A column, list, position, BAS, and FAS rules."""
    missing_columns = [
        column for column in APPENDIX_A_REQUIRED_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValidationError(
            f"missing required columns: {', '.join(missing_columns)}"
        )

    _require_nonmissing_text(data, "list")
    _require_nonmissing_text(data, "word")

    try:
        positions = pd.to_numeric(data["position"], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError("position must be numeric") from error
    if positions.isna().any() or not (positions % 1 == 0).all():
        raise ValidationError("positions must be non-missing integers")

    checked = data.assign(position=positions.astype(int))
    for list_name, drm_list in checked.groupby("list", sort=False):
        observed_positions = sorted(drm_list["position"].tolist())
        if len(drm_list) != 15:
            raise ValidationError(
                f"list {list_name!r} must contain exactly 15 studied words; "
                f"found {len(drm_list)} with positions {observed_positions}"
            )
        if drm_list["position"].duplicated().any():
            duplicated = sorted(
                drm_list.loc[
                    drm_list["position"].duplicated(keep=False), "position"
                ].unique()
            )
            raise ValidationError(
                f"list {list_name!r} contains duplicated positions {duplicated}; "
                f"observed positions {observed_positions}"
            )
        if set(drm_list["position"]) != EXPECTED_POSITIONS:
            raise ValidationError(
                f"list {list_name!r} positions must be exactly 1 through 15; "
                f"observed {observed_positions}"
            )

    _require_numeric_range(data, "bas")
    _require_numeric_range(data, "fas")


def validate_appendix_b(data: pd.DataFrame) -> None:
    """Validate Appendix B columns, critical items, and probability values."""
    missing_columns = [
        column for column in APPENDIX_B_REQUIRED_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValidationError(
            f"missing required columns: {', '.join(missing_columns)}"
        )
    unexpected_columns = [
        column for column in data if column not in APPENDIX_B_REQUIRED_COLUMNS
    ]
    if unexpected_columns:
        raise ValidationError(
            f"unexpected columns: {', '.join(unexpected_columns)}"
        )

    _require_nonmissing_text(data, "critical_item")
    normalized_items = data["critical_item"].astype(str).str.strip().str.casefold()
    duplicated_items = normalized_items.duplicated(keep=False)
    if duplicated_items.any():
        duplicated = sorted(data.loc[duplicated_items, "critical_item"].unique())
        raise ValidationError(
            f"critical item identifier appears more than once: {duplicated}"
        )

    _require_numeric_range(
        data,
        "false_recall",
        minimum=0.01,
        maximum=0.65,
        identifier_column="critical_item",
    )
    for column in APPENDIX_B_PROBABILITY_COLUMNS:
        _require_numeric_range(data, column, identifier_column="critical_item")

    try:
        lengths = pd.to_numeric(data["length"], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError("length must be a positive integer") from error
    if lengths.isna().any() or (lengths <= 0).any() or not (lengths % 1 == 0).all():
        invalid = lengths.isna() | (lengths <= 0) | (lengths % 1 != 0)
        row_position = invalid.to_numpy().nonzero()[0][0]
        raise ValidationError(
            "length must be a positive integer; "
            f"critical item {data.iloc[row_position]['critical_item']!r}, "
            f"row {row_position + 2}, column 'length' has invalid value "
            f"{data.iloc[row_position]['length']}"
        )

    for column in ("raw_frequency", "connectivity", "coltheart_n"):
        _require_nonnegative_numeric(data, column, "critical_item")


def validate_appendices(
    appendix_a: pd.DataFrame,
    appendix_b: pd.DataFrame,
    require_complete_tables: bool = False,
) -> None:
    """Validate both appendices and the list identifiers shared between them.

    Appendix B must always be a subset of Appendix A. During staged data entry,
    Appendix A may contain lists not entered in Appendix B yet. Set
    ``require_complete_tables`` when both tables are expected to be complete and
    their identifier sets must match exactly.
    """
    validate_appendix_a(appendix_a)
    validate_appendix_b(appendix_b)

    appendix_a_names = {
        str(name).strip().casefold(): str(name)
        for name in appendix_a["list"].drop_duplicates()
    }
    appendix_b_names = {
        str(name).strip().casefold(): str(name)
        for name in appendix_b["critical_item"]
    }

    missing_from_a = sorted(
        (appendix_b_names[name] for name in appendix_b_names.keys() - appendix_a_names),
        key=str.casefold,
    )
    if missing_from_a:
        raise ValidationError(
            "Appendix B lists missing from Appendix A: " + ", ".join(missing_from_a)
        )

    if require_complete_tables:
        missing_from_b = sorted(
            (
                appendix_a_names[name]
                for name in appendix_a_names.keys() - appendix_b_names
            ),
            key=str.casefold,
        )
        if missing_from_b:
            raise ValidationError(
                "Appendix A lists missing from Appendix B: "
                + ", ".join(missing_from_b)
            )


def main() -> None:
    """Load and validate an Appendix A or Appendix B CSV file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="path to a DRM data CSV file")
    parser.add_argument(
        "--appendix",
        choices=("a", "b"),
        default="a",
        help="schema to validate (default: a)",
    )
    parser.add_argument(
        "--appendix-b-file",
        type=Path,
        help="also validate this Appendix B CSV and its relationship to Appendix A",
    )
    parser.add_argument(
        "--complete-tables",
        action="store_true",
        help="require Appendix A and B to contain exactly the same lists",
    )
    args = parser.parse_args()

    if args.appendix_b_file is not None and args.appendix != "a":
        parser.error("--appendix-b-file can only be used with --appendix a")
    if args.complete_tables and args.appendix_b_file is None:
        parser.error("--complete-tables requires --appendix-b-file")

    try:
        data = pd.read_csv(args.csv_file)
        if args.appendix_b_file is not None:
            appendix_b = pd.read_csv(args.appendix_b_file)
            validate_appendices(data, appendix_b, args.complete_tables)
        elif args.appendix == "a":
            validate_appendix_a(data)
        else:
            validate_appendix_b(data)
    except (OSError, pd.errors.ParserError, ValidationError) as error:
        appendix = "A/B" if args.appendix_b_file is not None else args.appendix.upper()
        parser.exit(1, f"Appendix {appendix} validation failed: {error}\n")

    if args.appendix_b_file is not None:
        print(
            "Appendix A/B validation passed: "
            f"{args.csv_file}, {args.appendix_b_file}"
        )
    else:
        print(f"Appendix {args.appendix.upper()} validation passed: {args.csv_file}")


if __name__ == "__main__":
    main()
