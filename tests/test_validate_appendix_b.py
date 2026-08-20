"""Synthetic tests for the Appendix B validator."""

import unittest

import pandas as pd

from tools.validate import (
    APPENDIX_B_REQUIRED_COLUMNS,
    ValidationError,
    validate_appendix_b,
)


def valid_example() -> pd.DataFrame:
    """Build one synthetic Appendix B row with no scientific observations."""
    return pd.DataFrame(
        {
            "critical_item": ["synthetic-item"],
            "false_recall": [0.25],
            "false_recognition": [0.50],
            "length": [8],
            "log_frequency": [1.5],
            "concreteness": [4.0],
            "mean_fas": [0.05],
            "mean_bas": [0.20],
            "connectivity": [1.8],
            "veridical_recall": [0.60],
            "raw_frequency": [30],
            "orthographic_distinctiveness": [4.5],
            "coltheart_n": [3],
        }
    )


def valid_examples(count: int) -> pd.DataFrame:
    """Build synthetic rows with distinct critical-item identifiers."""
    return pd.concat(
        [
            valid_example().assign(critical_item=f"synthetic-list-{index:02d}")
            for index in range(1, count + 1)
        ],
        ignore_index=True,
    )


class AppendixBValidationTests(unittest.TestCase):
    def test_schema_uses_exactly_the_13_requested_columns(self) -> None:
        self.assertEqual(
            APPENDIX_B_REQUIRED_COLUMNS,
            (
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
            ),
        )

    def test_valid_example_passes(self) -> None:
        validate_appendix_b(valid_example())

    def test_missing_command_concreteness_passes(self) -> None:
        data = valid_example()
        data.loc[0, "critical_item"] = "Command"
        data.loc[0, "concreteness"] = None
        validate_appendix_b(data)

    def test_malformed_populated_unranged_numeric_fields_fail(self) -> None:
        for column in (
            "log_frequency",
            "concreteness",
            "orthographic_distinctiveness",
        ):
            with self.subTest(column=column):
                data = valid_example()
                data[column] = data[column].astype(object)
                data.loc[0, column] = "not-a-number"
                with self.assertRaisesRegex(
                    ValidationError, f"{column} must be numeric when populated"
                ):
                    validate_appendix_b(data)

    def test_every_populated_numeric_field_rejects_malformed_text(self) -> None:
        expected_messages = {
            "false_recall": "false_recall must be numeric",
            "false_recognition": "false_recognition must be numeric",
            "length": "length must be a positive integer",
            "log_frequency": "log_frequency must be numeric when populated",
            "concreteness": "concreteness must be numeric when populated",
            "mean_fas": "mean_fas must be numeric",
            "mean_bas": "mean_bas must be numeric",
            "connectivity": "connectivity must be numeric",
            "veridical_recall": "veridical_recall must be numeric",
            "raw_frequency": "raw_frequency must be numeric",
            "orthographic_distinctiveness": (
                "orthographic_distinctiveness must be numeric when populated"
            ),
            "coltheart_n": "coltheart_n must be numeric",
        }
        for column, expected_message in expected_messages.items():
            with self.subTest(column=column):
                data = valid_example()
                data[column] = data[column].astype(object)
                data.loc[0, column] = "not-a-number"
                with self.assertRaisesRegex(ValidationError, expected_message):
                    validate_appendix_b(data)

    def test_complete_mode_rejects_54_rows(self) -> None:
        with self.assertRaisesRegex(
            ValidationError, "exactly 55 unique critical-item rows; found 54"
        ):
            validate_appendix_b(valid_examples(54), require_complete_table=True)

    def test_complete_mode_accepts_55_rows(self) -> None:
        validate_appendix_b(valid_examples(55), require_complete_table=True)

    def test_false_recall_below_published_range_fails(self) -> None:
        data = valid_example()
        data.loc[0, "false_recall"] = 0.009
        with self.assertRaisesRegex(
            ValidationError, "false_recall must be between 0.01 and 0.65 inclusive"
        ):
            validate_appendix_b(data)

    def test_false_recall_above_published_range_fails(self) -> None:
        data = valid_example()
        data.loc[0, "false_recall"] = 0.651
        with self.assertRaisesRegex(
            ValidationError, "false_recall must be between 0.01 and 0.65 inclusive"
        ):
            validate_appendix_b(data)

    def test_probability_below_zero_fails(self) -> None:
        data = valid_example()
        data.loc[0, "false_recognition"] = -0.01
        with self.assertRaisesRegex(
            ValidationError,
            "false_recognition must be between 0 and 1 inclusive",
        ):
            validate_appendix_b(data)

    def test_probability_above_one_fails(self) -> None:
        data = valid_example()
        data.loc[0, "mean_bas"] = 1.01
        with self.assertRaisesRegex(
            ValidationError,
            "mean_bas must be between 0 and 1 inclusive.*"
            "critical item 'synthetic-item'.*column 'mean_bas'.*invalid value 1.01",
        ):
            validate_appendix_b(data)

    def test_duplicated_critical_items_fail(self) -> None:
        data = pd.concat([valid_example(), valid_example()], ignore_index=True)
        with self.assertRaisesRegex(
            ValidationError,
            "critical item identifier appears more than once: \\['synthetic-item'\\]",
        ):
            validate_appendix_b(data)

    def test_critical_item_duplicates_ignore_case(self) -> None:
        duplicate = valid_example()
        duplicate.loc[0, "critical_item"] = "SYNTHETIC-ITEM"
        data = pd.concat([valid_example(), duplicate], ignore_index=True)
        with self.assertRaisesRegex(
            ValidationError, "critical item identifier appears more than once"
        ):
            validate_appendix_b(data)

    def test_missing_required_column_fails(self) -> None:
        with self.assertRaisesRegex(
            ValidationError, "missing required columns: coltheart_n"
        ):
            validate_appendix_b(valid_example().drop(columns="coltheart_n"))

    def test_unexpected_column_fails(self) -> None:
        data = valid_example()
        data["invented_column"] = 1
        with self.assertRaisesRegex(
            ValidationError, "unexpected columns: invented_column"
        ):
            validate_appendix_b(data)

    def test_missing_critical_item_fails(self) -> None:
        data = valid_example()
        data.loc[0, "critical_item"] = None
        with self.assertRaisesRegex(
            ValidationError, "critical_item contains missing or blank values"
        ):
            validate_appendix_b(data)

    def test_zero_length_fails(self) -> None:
        data = valid_example()
        data.loc[0, "length"] = 0
        with self.assertRaisesRegex(
            ValidationError, "length must be a positive integer"
        ):
            validate_appendix_b(data)

    def test_fractional_length_fails(self) -> None:
        data = valid_example()
        data["length"] = data["length"].astype(float)
        data.loc[0, "length"] = 2.5
        with self.assertRaisesRegex(
            ValidationError, "length must be a positive integer"
        ):
            validate_appendix_b(data)

    def test_negative_raw_frequency_fails(self) -> None:
        data = valid_example()
        data.loc[0, "raw_frequency"] = -1
        with self.assertRaisesRegex(
            ValidationError, "raw_frequency must be nonnegative"
        ):
            validate_appendix_b(data)

    def test_negative_connectivity_fails(self) -> None:
        data = valid_example()
        data.loc[0, "connectivity"] = -0.01
        with self.assertRaisesRegex(
            ValidationError, "connectivity must be nonnegative"
        ):
            validate_appendix_b(data)

    def test_negative_coltheart_n_fails(self) -> None:
        data = valid_example()
        data.loc[0, "coltheart_n"] = -1
        with self.assertRaisesRegex(
            ValidationError, "coltheart_n must be nonnegative"
        ):
            validate_appendix_b(data)


if __name__ == "__main__":
    unittest.main()
