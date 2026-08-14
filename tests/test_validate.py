"""Synthetic tests for the Appendix A validator."""

import unittest

import pandas as pd

from tools.validate import ValidationError, validate_appendix_a


def valid_list() -> pd.DataFrame:
    """Build one synthetic 15-word list; these are not scientific observations."""
    return pd.DataFrame(
        {
            "list": ["synthetic-list"] * 15,
            "position": list(range(1, 16)),
            "word": [f"synthetic-word-{position}" for position in range(1, 16)],
            "bas": [0.5] * 15,
            "fas": [0.25] * 15,
        }
    )


class AppendixAValidationTests(unittest.TestCase):
    def test_valid_15_word_list_passes(self) -> None:
        validate_appendix_a(valid_list())

    def test_missing_required_column_fails_for_column(self) -> None:
        with self.assertRaisesRegex(ValidationError, "missing required columns: fas"):
            validate_appendix_a(valid_list().drop(columns="fas"))

    def test_14_word_list_fails_for_list_size(self) -> None:
        with self.assertRaisesRegex(
            ValidationError, "must contain exactly 15 studied words; found 14"
        ):
            validate_appendix_a(valid_list().iloc[:14].copy())

    def test_16_word_list_fails_for_list_size(self) -> None:
        data = valid_list()
        data.loc[15] = ["synthetic-list", 16, "synthetic-word-16", 0.5, 0.25]
        with self.assertRaisesRegex(
            ValidationError, "must contain exactly 15 studied words; found 16"
        ):
            validate_appendix_a(data)

    def test_bas_greater_than_one_fails_for_bas_range(self) -> None:
        data = valid_list()
        data.loc[0, "bas"] = 1.01
        with self.assertRaisesRegex(
            ValidationError, "bas must be between 0 and 1 inclusive"
        ):
            validate_appendix_a(data)

    def test_bas_below_zero_fails_for_bas_range(self) -> None:
        data = valid_list()
        data.loc[0, "bas"] = -0.01
        with self.assertRaisesRegex(
            ValidationError, "bas must be between 0 and 1 inclusive"
        ):
            validate_appendix_a(data)

    def test_nonnumeric_bas_fails_for_numeric_type(self) -> None:
        data = valid_list()
        data["bas"] = data["bas"].astype(object)
        data.loc[0, "bas"] = "not-a-number"
        with self.assertRaisesRegex(ValidationError, "bas must be numeric"):
            validate_appendix_a(data)

    def test_fas_below_zero_fails_for_fas_range(self) -> None:
        data = valid_list()
        data.loc[0, "fas"] = -0.01
        with self.assertRaisesRegex(
            ValidationError, "fas must be between 0 and 1 inclusive"
        ):
            validate_appendix_a(data)

    def test_fas_greater_than_one_fails_for_fas_range(self) -> None:
        data = valid_list()
        data.loc[0, "fas"] = 1.01
        with self.assertRaisesRegex(
            ValidationError, "fas must be between 0 and 1 inclusive"
        ):
            validate_appendix_a(data)

    def test_nonnumeric_fas_fails_for_numeric_type(self) -> None:
        data = valid_list()
        data["fas"] = data["fas"].astype(object)
        data.loc[0, "fas"] = "not-a-number"
        with self.assertRaisesRegex(ValidationError, "fas must be numeric"):
            validate_appendix_a(data)

    def test_duplicated_position_fails_for_duplication(self) -> None:
        data = valid_list()
        data.loc[14, "position"] = 14
        with self.assertRaisesRegex(ValidationError, "contains duplicated positions"):
            validate_appendix_a(data)

    def test_wrong_position_set_fails_for_exact_positions(self) -> None:
        data = valid_list()
        data["position"] = list(range(2, 17))
        with self.assertRaisesRegex(
            ValidationError, "positions must be exactly 1 through 15"
        ):
            validate_appendix_a(data)

    def test_missing_list_name_fails_for_missing_list(self) -> None:
        data = valid_list()
        data.loc[0, "list"] = None
        with self.assertRaisesRegex(
            ValidationError, "list contains missing or blank values"
        ):
            validate_appendix_a(data)

    def test_missing_word_fails_for_missing_word(self) -> None:
        data = valid_list()
        data.loc[0, "word"] = None
        with self.assertRaisesRegex(
            ValidationError, "word contains missing or blank values"
        ):
            validate_appendix_a(data)


if __name__ == "__main__":
    unittest.main()
