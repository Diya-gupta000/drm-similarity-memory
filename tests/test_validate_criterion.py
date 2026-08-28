"""Tests for published DRM criterion datasets and their validator."""

import unittest
from pathlib import Path

import pandas as pd

from tools.validate_criterion import (
    CriterionValidationError,
    validate_chang,
    validate_stadler,
)
from tools.verify_checksums import verify_manifest


ROOT = Path(__file__).parents[1]


class CriterionDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.canonical = pd.read_csv(ROOT / "data/verified/appendix_a.csv")[
            "list"
        ].drop_duplicates()
        cls.chang = pd.read_csv(ROOT / "data/criterion/chang_2025.csv")
        cls.stadler = pd.read_csv(ROOT / "data/criterion/stadler_1999.csv")

    def test_chang_complete_data_passes(self) -> None:
        validate_chang(self.chang, self.canonical)
        self.assertEqual(len(self.chang), 55)
        self.assertEqual(self.chang["critical_item"].nunique(), 55)

    def test_stadler_complete_data_passes(self) -> None:
        validate_stadler(self.stadler, self.canonical)
        self.assertEqual(len(self.stadler), 36)
        self.assertEqual(self.stadler["critical_item"].nunique(), 36)

    def test_criterion_checksum_manifest(self) -> None:
        verified = verify_manifest(ROOT / "data/criterion/SHA256SUMS")
        self.assertEqual(
            set(verified), {"README.md", "chang_2025.csv", "stadler_1999.csv"}
        )

    def test_stadler_overlapping_outcomes_match_roediger_transcription(self) -> None:
        roediger = pd.read_csv(ROOT / "data/verified/appendix_b.csv")
        merged = self.stadler.merge(roediger, on="critical_item", suffixes=("_s", "_r"))
        self.assertEqual(len(merged), 36)
        for field in ("false_recall", "false_recognition", "veridical_recall"):
            pd.testing.assert_series_equal(
                merged[f"{field}_s"], merged[f"{field}_r"], check_names=False
            )

    def test_chang_duplicate_fails(self) -> None:
        data = self.chang.copy()
        data.loc[1, "critical_item"] = data.loc[0, "critical_item"].upper()
        with self.assertRaisesRegex(CriterionValidationError, "must be unique"):
            validate_chang(data, self.canonical)

    def test_chang_out_of_range_recognition_fails(self) -> None:
        data = self.chang.copy()
        data.loc[0, "false_recognition_raw"] = 1.01
        with self.assertRaisesRegex(CriterionValidationError, "between 0 and 1"):
            validate_chang(data, self.canonical)

    def test_chang_out_of_range_gist_fails(self) -> None:
        data = self.chang.copy()
        data.loc[0, "mean_gist_strength"] = 7.01
        with self.assertRaisesRegex(CriterionValidationError, "between 1 and 7"):
            validate_chang(data, self.canonical)

    def test_chang_requires_all_canonical_lists(self) -> None:
        data = self.chang.copy()
        data.loc[0, "critical_item"] = "not-a-canonical-list"
        with self.assertRaisesRegex(CriterionValidationError, "missing from canonical"):
            validate_chang(data, self.canonical)

    def test_stadler_missing_value_fails(self) -> None:
        data = self.stadler.copy()
        data.loc[0, "false_recall"] = None
        with self.assertRaisesRegex(CriterionValidationError, "must not be missing"):
            validate_stadler(data, self.canonical)

    def test_stadler_table_membership_must_be_balanced(self) -> None:
        data = self.stadler.copy()
        first_1b = data.index[data["recall_source_table"] == "1B"][0]
        data.loc[first_1b, "recall_source_table"] = "1A"
        with self.assertRaisesRegex(CriterionValidationError, "exactly 18 rows"):
            validate_stadler(data, self.canonical)


if __name__ == "__main__":
    unittest.main()
