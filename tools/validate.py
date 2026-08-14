#!/usr/bin/env python3
"""Validate an Appendix A DRM data file."""

import argparse
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ("list", "position", "word", "bas", "fas")
EXPECTED_POSITIONS = set(range(1, 16))


class ValidationError(ValueError):
    """Raised when Appendix A data violates its schema."""


def _require_nonmissing_text(data: pd.DataFrame, column: str) -> None:
    """Require every value in a column to contain non-whitespace text."""
    missing = data[column].isna() | data[column].astype(str).str.strip().eq("")
    if missing.any():
        raise ValidationError(f"{column} contains missing or blank values")


def _require_numeric_range(data: pd.DataFrame, column: str) -> None:
    """Require a numeric column whose values are all in the closed interval [0, 1]."""
    try:
        values = pd.to_numeric(data[column], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{column} must be numeric") from error

    if values.isna().any():
        raise ValidationError(f"{column} must be numeric and not missing")
    if not values.between(0, 1, inclusive="both").all():
        raise ValidationError(f"{column} must be between 0 and 1 inclusive")


def validate_appendix_a(data: pd.DataFrame) -> None:
    """Validate Appendix A column, list, position, BAS, and FAS rules."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data]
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
        if len(drm_list) != 15:
            raise ValidationError(
                f"list {list_name!r} must contain exactly 15 studied words; "
                f"found {len(drm_list)}"
            )
        if drm_list["position"].duplicated().any():
            raise ValidationError(f"list {list_name!r} contains duplicated positions")
        if set(drm_list["position"]) != EXPECTED_POSITIONS:
            raise ValidationError(
                f"list {list_name!r} positions must be exactly 1 through 15"
            )

    _require_numeric_range(data, "bas")
    _require_numeric_range(data, "fas")


def main() -> None:
    """Load and validate an Appendix A CSV file supplied on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="path to an Appendix A CSV file")
    args = parser.parse_args()

    try:
        data = pd.read_csv(args.csv_file)
        validate_appendix_a(data)
    except (OSError, pd.errors.ParserError, ValidationError) as error:
        parser.exit(1, f"Appendix A validation failed: {error}\n")

    print(f"Appendix A validation passed: {args.csv_file}")


if __name__ == "__main__":
    main()
