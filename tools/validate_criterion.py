#!/usr/bin/env python3
"""Validate published DRM criterion datasets and canonical list mappings."""

import argparse
from pathlib import Path
from typing import Iterable

import pandas as pd


CHANG_REQUIRED_COLUMNS = (
    "source_set",
    "critical_item",
    "false_recognition_raw",
    "false_recognition_bias_corrected",
    "mean_gist_strength",
)
STADLER_REQUIRED_COLUMNS = (
    "critical_item",
    "recall_source_table",
    "recognition_source_table",
    *(f"recall_position_{position}" for position in range(1, 16)),
    "veridical_recall",
    "false_recall",
    "recognition_position_1",
    "recognition_position_8",
    "recognition_position_10",
    "veridical_recognition",
    "false_recognition",
)
EXPECTED_CHANG_ROWS = 55
EXPECTED_STADLER_ROWS = 36


class CriterionValidationError(ValueError):
    """Raised when a criterion dataset violates its documented schema."""


def _normalized(values: Iterable[object]) -> list[str]:
    return [str(value).strip().casefold() for value in values]


def _require_exact_columns(data: pd.DataFrame, expected: tuple[str, ...]) -> None:
    observed = tuple(data.columns)
    if observed != expected:
        raise CriterionValidationError(
            f"columns must be exactly {expected}; observed {observed}"
        )


def _require_complete_unique_items(data: pd.DataFrame, expected_rows: int) -> None:
    if len(data) != expected_rows:
        raise CriterionValidationError(
            f"expected exactly {expected_rows} rows; found {len(data)}"
        )
    if data["critical_item"].isna().any():
        raise CriterionValidationError("critical_item must not be missing")
    items = _normalized(data["critical_item"])
    if any(not item for item in items):
        raise CriterionValidationError("critical_item must not be blank")
    if len(set(items)) != expected_rows:
        raise CriterionValidationError(
            "critical_item values must be unique after trim/case-fold normalization"
        )


def _require_numeric_range(
    data: pd.DataFrame, columns: Iterable[str], minimum: float, maximum: float
) -> None:
    for column in columns:
        try:
            values = pd.to_numeric(data[column], errors="raise")
        except (TypeError, ValueError) as error:
            raise CriterionValidationError(f"{column} must be numeric") from error
        if values.isna().any():
            raise CriterionValidationError(f"{column} must not be missing")
        if not values.between(minimum, maximum, inclusive="both").all():
            raise CriterionValidationError(
                f"{column} must be between {minimum:g} and {maximum:g} inclusive"
            )


def _require_canonical_mapping(
    data: pd.DataFrame, canonical_items: Iterable[object], require_equal: bool
) -> None:
    observed = set(_normalized(data["critical_item"]))
    canonical = set(_normalized(canonical_items))
    unmatched = sorted(observed - canonical)
    if unmatched:
        raise CriterionValidationError(
            "criterion items missing from canonical lists: " + ", ".join(unmatched)
        )
    if require_equal:
        missing = sorted(canonical - observed)
        if missing:
            raise CriterionValidationError(
                "canonical lists missing from criterion data: " + ", ".join(missing)
            )


def validate_chang(data: pd.DataFrame, canonical_items: Iterable[object]) -> None:
    """Validate the 55-list Chang et al. recognition and gist criteria."""
    _require_exact_columns(data, CHANG_REQUIRED_COLUMNS)
    _require_complete_unique_items(data, EXPECTED_CHANG_ROWS)
    if data["source_set"].isna().any() or data["source_set"].astype(str).str.strip().eq("").any():
        raise CriterionValidationError("source_set must not be missing or blank")
    allowed_sets = {"A", "B", "C", "A, B, C mean"}
    unexpected_sets = sorted(set(data["source_set"]) - allowed_sets)
    if unexpected_sets:
        raise CriterionValidationError(
            f"unexpected Chang source_set values: {unexpected_sets}"
        )
    _require_numeric_range(
        data,
        ("false_recognition_raw", "false_recognition_bias_corrected"),
        0,
        1,
    )
    _require_numeric_range(data, ("mean_gist_strength",), 1, 7)
    _require_canonical_mapping(data, canonical_items, require_equal=True)


def validate_stadler(data: pd.DataFrame, canonical_items: Iterable[object]) -> None:
    """Validate the complete 36-list Stadler et al. norms transcription."""
    _require_exact_columns(data, STADLER_REQUIRED_COLUMNS)
    _require_complete_unique_items(data, EXPECTED_STADLER_ROWS)
    if set(data["recall_source_table"]) != {"1A", "1B"}:
        raise CriterionValidationError("recall_source_table must contain 1A and 1B")
    if set(data["recognition_source_table"]) != {"2A", "2B"}:
        raise CriterionValidationError(
            "recognition_source_table must contain 2A and 2B"
        )
    for column, expected in (
        ("recall_source_table", 18),
        ("recognition_source_table", 18),
    ):
        counts = data[column].value_counts()
        if not (counts == expected).all():
            raise CriterionValidationError(
                f"each {column} value must identify exactly {expected} rows"
            )
    probability_columns = STADLER_REQUIRED_COLUMNS[3:]
    _require_numeric_range(data, probability_columns, 0, 1)
    _require_canonical_mapping(data, canonical_items, require_equal=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("criterion_csv", type=Path)
    parser.add_argument("--dataset", required=True, choices=("chang", "stadler"))
    parser.add_argument(
        "--canonical-appendix-a",
        type=Path,
        default=Path("data/verified/appendix_a.csv"),
    )
    args = parser.parse_args()
    try:
        criterion = pd.read_csv(args.criterion_csv)
        canonical = pd.read_csv(args.canonical_appendix_a)["list"].drop_duplicates()
        if args.dataset == "chang":
            validate_chang(criterion, canonical)
        else:
            validate_stadler(criterion, canonical)
    except (OSError, pd.errors.ParserError, CriterionValidationError) as error:
        parser.exit(1, f"Criterion validation failed: {error}\n")
    print(f"Criterion validation passed: {args.criterion_csv}")


if __name__ == "__main__":
    main()
