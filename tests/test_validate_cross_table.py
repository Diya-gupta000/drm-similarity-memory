"""Synthetic tests for cross-table Appendix A/B validation."""

import unittest

import pandas as pd

from tests.test_validate import valid_list, valid_lists
from tests.test_validate_appendix_b import valid_example, valid_examples
from tools.validate import ValidationError, validate_appendices


def matching_appendices() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build matching synthetic appendices with no scientific observations."""
    appendix_a = valid_list()
    appendix_b = valid_example()
    appendix_b.loc[0, "critical_item"] = "synthetic-list"
    return appendix_a, appendix_b


def complete_matching_appendices() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build complete synthetic appendices with the published row totals."""
    return valid_lists(55), valid_examples(55)


class CrossTableValidationTests(unittest.TestCase):
    def test_valid_matching_appendices_pass(self) -> None:
        appendix_a, appendix_b = complete_matching_appendices()
        validate_appendices(appendix_a, appendix_b, require_complete_tables=True)

    def test_appendix_b_list_missing_from_appendix_a_fails(self) -> None:
        appendix_a, appendix_b = matching_appendices()
        appendix_b.loc[0, "critical_item"] = "missing-list"
        with self.assertRaisesRegex(
            ValidationError, "Appendix B lists missing from Appendix A: missing-list"
        ):
            validate_appendices(appendix_a, appendix_b)

    def test_extra_appendix_a_list_is_allowed_during_partial_entry(self) -> None:
        appendix_a, appendix_b = matching_appendices()
        extra = valid_list().assign(list="not-entered-in-b")
        validate_appendices(pd.concat([appendix_a, extra]), appendix_b)

    def test_complete_tables_reject_identifier_set_mismatch(self) -> None:
        appendix_a, appendix_b = complete_matching_appendices()
        appendix_b.loc[0, "critical_item"] = "missing-list"
        with self.assertRaisesRegex(
            ValidationError,
            "Appendix B lists missing from Appendix A: missing-list",
        ):
            validate_appendices(
                appendix_a,
                appendix_b,
                require_complete_tables=True,
            )

    def test_matching_is_case_insensitive(self) -> None:
        appendix_a, appendix_b = complete_matching_appendices()
        appendix_b["critical_item"] = appendix_b["critical_item"].str.upper()
        validate_appendices(appendix_a, appendix_b, require_complete_tables=True)


if __name__ == "__main__":
    unittest.main()
