#!/usr/bin/env python3
"""Validate an Appendix A or Appendix B DRM data file."""

import argparse
from pathlib import Path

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
    data: pd.DataFrame, column: str, minimum: float = 0, maximum: float = 1
) -> None:
    """Require a numeric column whose values fall in a closed interval."""
    try:
        values = pd.to_numeric(data[column], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{column} must be numeric") from error

    if values.isna().any():
        raise ValidationError(f"{column} must be numeric and not missing")
    if not values.between(minimum, maximum, inclusive="both").all():
        raise ValidationError(
            f"{column} must be between {minimum:g} and {maximum:g} inclusive"
        )


def _require_nonnegative_numeric(data: pd.DataFrame, column: str) -> None:
    """Require non-missing numeric values greater than or equal to zero."""
    try:
        values = pd.to_numeric(data[column], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{column} must be numeric") from error

    if values.isna().any():
        raise ValidationError(f"{column} must be numeric and not missing")
    if (values < 0).any():
        raise ValidationError(f"{column} must be nonnegative")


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
    duplicated_items = data["critical_item"].duplicated(keep=False)
    if duplicated_items.any():
        duplicated = data.loc[duplicated_items, "critical_item"].iloc[0]
        raise ValidationError(f"critical item {duplicated!r} appears more than once")

    _require_numeric_range(data, "false_recall", minimum=0.01, maximum=0.65)
    for column in APPENDIX_B_PROBABILITY_COLUMNS:
        _require_numeric_range(data, column)

    try:
        lengths = pd.to_numeric(data["length"], errors="raise")
    except (TypeError, ValueError) as error:
        raise ValidationError("length must be a positive integer") from error
    if lengths.isna().any() or (lengths <= 0).any() or not (lengths % 1 == 0).all():
        raise ValidationError("length must be a positive integer")

    for column in ("raw_frequency", "connectivity", "coltheart_n"):
        _require_nonnegative_numeric(data, column)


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
    args = parser.parse_args()

    try:
        data = pd.read_csv(args.csv_file)
        if args.appendix == "a":
            validate_appendix_a(data)
        else:
            validate_appendix_b(data)
    except (OSError, pd.errors.ParserError, ValidationError) as error:
        appendix = args.appendix.upper()
        parser.exit(1, f"Appendix {appendix} validation failed: {error}\n")

    print(f"Appendix {args.appendix.upper()} validation passed: {args.csv_file}")


if __name__ == "__main__":
    main()
