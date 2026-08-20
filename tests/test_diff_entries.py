"""Tests for independent Appendix A entry comparison."""

import csv
import tempfile
import unittest
from pathlib import Path

from tools.diff_entries import (
    EntryDiffError,
    compare_entries,
    render_markdown,
    write_qc_summary,
    write_verified_dataset,
    write_report,
)


HEADER = "list,position,word,bas,fas\n"


class DiffEntriesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_directory.name)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def write_entry(self, name: str, rows: str) -> Path:
        path = self.directory / name
        path.write_text(HEADER + rows, encoding="utf-8")
        return path

    def write_complete_entry(
        self, name: str, overrides=None, reverse_rows: bool = False
    ) -> Path:
        """Write a complete synthetic 55-list Appendix A entry."""
        overrides = overrides or {}
        rows = []
        for list_index in range(1, 56):
            list_name = f"Synthetic-{list_index:02d}"
            for position in range(1, 16):
                values = {
                    "list": list_name,
                    "position": str(position),
                    "word": f"word-{list_index:02d}-{position:02d}",
                    "bas": ".500",
                    "fas": ".100",
                }
                values.update(overrides.get((list_index, position), {}))
                rows.append(
                    ",".join(values[column] for column in HEADER.strip().split(","))
                )
        if reverse_rows:
            rows.reverse()
        return self.write_entry(name, "\n".join(rows) + "\n")

    def test_identical_files_have_zero_differences(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry("entry2.csv")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.structural, [])
        self.assertEqual(result.cells, [])
        self.assertEqual(result.validation_errors, [])
        self.assertEqual(result.compared_rows, 825)
        self.assertEqual(result.field_comparisons, 4125)

    def test_equivalent_numeric_spellings_and_outer_whitespace_match(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1, bed ,.500,.050\n")
        entry2 = self.write_entry("entry2.csv", " Sleep ,01,bed,0.5,0.0500\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.structural, [])
        self.assertEqual(result.cells, [])

    def test_text_comparison_is_case_sensitive(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,Sleep,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,sleep,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(len(result.cells), 1)
        self.assertEqual(result.cells[0].column, "word")
        self.assertEqual(result.cells[0].entry1_raw, "Sleep")
        self.assertEqual(result.cells[0].entry2_raw, "sleep")

    def test_numeric_difference_is_exact_and_preserves_raw_values(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.500,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5001,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(len(result.cells), 1)
        self.assertEqual(result.cells[0].column, "bas")
        self.assertEqual(result.cells[0].entry1_raw, ".500")
        self.assertEqual(result.cells[0].entry2_raw, ".5001")

    def test_every_differing_value_cell_is_reported(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,rest,.4,.2\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(
            [disagreement.column for disagreement in result.cells],
            ["word", "bas", "fas"],
        )

    def test_blank_numeric_value_differs_from_populated_value(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(len(result.cells), 1)
        self.assertEqual(result.cells[0].column, "bas")
        self.assertEqual(result.cells[0].entry1_raw, "")
        self.assertEqual(result.cells[0].entry2_raw, ".5")

    def test_blank_text_value_differs_from_populated_value(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(len(result.cells), 1)
        self.assertEqual(result.cells[0].column, "word")
        self.assertEqual(result.cells[0].entry1_raw, "")
        self.assertEqual(result.cells[0].entry2_raw, "bed")

    def test_extra_row_in_entry2_is_reported(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry(
            "entry2.csv", "Sleep,1,bed,.5,.1\nSleep,2,rest,.4,.2\n"
        )

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.missing_from_entry1, 1)
        self.assertEqual(len(result.structural), 1)
        self.assertEqual(result.structural[0].key, ("Sleep", 2))
        self.assertEqual(result.structural[0].issue, "missing from entry1")
        self.assertEqual(result.cells, [])

    def test_row_missing_from_entry2_is_reported(self) -> None:
        entry1 = self.write_entry(
            "entry1.csv", "Sleep,1,bed,.5,.1\nSleep,2,rest,.4,.2\n"
        )
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.missing_from_entry2, 1)
        self.assertEqual(len(result.structural), 1)
        self.assertEqual(result.structural[0].key, ("Sleep", 2))
        self.assertEqual(result.structural[0].issue, "missing from entry2")
        self.assertEqual(result.cells, [])

    def test_row_order_alone_produces_no_differences(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry("entry2.csv", reverse_rows=True)

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.structural, [])
        self.assertEqual(result.cells, [])
        self.assertEqual(result.validation_errors, [])

    def test_case_difference_in_list_key_is_structural(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.missing_from_entry1, 1)
        self.assertEqual(result.missing_from_entry2, 1)
        self.assertEqual(len(result.structural), 2)
        self.assertEqual(result.cells, [])

    def test_duplicate_keys_are_structural_and_not_compared(self) -> None:
        entry1 = self.write_entry(
            "entry1.csv", "Sleep,1,bed,.5,.1\nSleep,1,rest,.4,.2\n"
        )
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.duplicate_keys_entry1, 1)
        self.assertEqual(len(result.structural), 1)
        self.assertIn("duplicate key in entry1", result.structural[0].issue)
        self.assertEqual(result.cells, [])

    def test_duplicate_keys_in_entry2_are_reported(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry(
            "entry2.csv", "Sleep,1,bed,.5,.1\nSleep,1,rest,.4,.2\n"
        )

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.duplicate_keys_entry2, 1)
        self.assertEqual(len(result.structural), 1)
        self.assertIn("duplicate key in entry2", result.structural[0].issue)
        self.assertIn("entry2", "\n".join(result.validation_errors))

    def test_report_puts_rules_near_top_and_keeps_counts_separate(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.500,.1\n")
        entry2 = self.write_entry(
            "entry2.csv", "Sleep,1,bed,.501,.1\nSleep,2,rest,.4,.2\n"
        )
        result = compare_entries(entry1, entry2)

        report = render_markdown(result, entry1, entry2)

        self.assertLess(report.index("## Comparison rules"), report.index("## Summary"))
        self.assertIn("exact numeric value without an approximate tolerance", report)
        self.assertIn("Cell-level disagreements: 1", report)
        self.assertIn("Structural discrepancies: 1", report)
        self.assertIn("Total rows in entry1: 1", report)
        self.assertIn("Total rows in entry2: 2", report)
        self.assertIn("Rows compared by (`list`, `position`): 1", report)
        self.assertIn("Total field comparisons: 5", report)
        self.assertIn("Differences require review", report)
        self.assertIn('".500"', report)
        self.assertIn('".501"', report)

    def test_zero_difference_report_explicitly_says_files_match(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry(
            "entry2.csv",
            overrides={
                (1, 1): {
                    "word": " word-01-01 ",
                    "bas": "0.5",
                    "fas": ".10",
                }
            },
        )
        result = compare_entries(entry1, entry2)

        report = render_markdown(result, entry1, entry2)

        self.assertIn(
            "The files match exactly under the comparison rules", report
        )
        self.assertIn("Total rows in entry1: 825", report)
        self.assertIn("Total rows in entry2: 825", report)
        self.assertIn("Entry 2 was completed without consulting Entry 1", report)
        self.assertIn("4,125 field comparisons", report)

    def test_identical_invalid_files_cannot_be_reported_as_a_match(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)
        report = render_markdown(result, entry1, entry2)

        self.assertEqual(result.structural, [])
        self.assertEqual(result.cells, [])
        self.assertEqual(len(result.validation_errors), 2)
        self.assertIn("entry1", result.validation_errors[0])
        self.assertIn("entry2", result.validation_errors[1])
        self.assertIn("Input validation failed", report)
        self.assertNotIn("The files match exactly", report)

    def test_write_report_creates_requested_markdown_path(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.5,.1\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,rest,.5,.1\n")
        output = self.directory / "qc" / "appendixA_diff.md"

        result = write_report(entry1, entry2, output)

        self.assertEqual(len(result.cells), 1)
        self.assertTrue(output.is_file())
        report = output.read_text(encoding="utf-8")
        self.assertIn(f"Entry 1: `{entry1}`", report)
        self.assertIn(f"Entry 2: `{entry2}`", report)
        self.assertIn('| "Sleep" | 1 | `word` | "bed" | "rest" |', report)
        self.assertIn("## PDF adjudication and resolution", report)

    def test_verified_dataset_is_written_only_for_matching_valid_entries(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry("entry2.csv")
        output = self.directory / "verified" / "appendix_a.csv"
        result = compare_entries(entry1, entry2)

        write_verified_dataset(result, entry1, output)

        self.assertEqual(output.read_bytes(), entry1.read_bytes())

    def test_verified_dataset_rejects_unresolved_disagreement(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry(
            "entry2.csv", overrides={(1, 1): {"word": "different"}}
        )
        output = self.directory / "verified" / "appendix_a.csv"
        result = compare_entries(entry1, entry2)

        with self.assertRaisesRegex(EntryDiffError, "cannot create verified"):
            write_verified_dataset(result, entry1, output)

        self.assertFalse(output.exists())

    def test_matching_existing_verified_dataset_is_preserved(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry("entry2.csv")
        output = self.directory / "verified" / "appendix_a.csv"
        output.parent.mkdir(parents=True)
        output.write_bytes(entry1.read_bytes())
        original_mtime = output.stat().st_mtime_ns
        result = compare_entries(entry1, entry2)

        write_verified_dataset(result, entry1, output)

        self.assertEqual(output.stat().st_mtime_ns, original_mtime)

    def test_qc_summary_records_hashes_counts_and_zero_differences(self) -> None:
        entry1 = self.write_complete_entry("entry1.csv")
        entry2 = self.write_complete_entry("entry2.csv")
        verified = self.directory / "verified" / "appendix_a.csv"
        output = self.directory / "qc" / "appendix_a_qc.csv"
        result = compare_entries(entry1, entry2)
        write_verified_dataset(result, entry1, verified)

        write_qc_summary(result, entry1, entry2, verified, output)

        with output.open(newline="", encoding="utf-8") as qc_file:
            rows = list(csv.DictReader(qc_file))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["entry_hashes_match"], "true")
        self.assertEqual(rows[0]["verified_hash_matches_entries"], "true")
        self.assertEqual(rows[0]["rows_compared"], "825")
        self.assertEqual(rows[0]["field_comparisons"], "4125")
        self.assertEqual(rows[0]["unresolved_discrepancies"], "0")
        self.assertEqual(rows[0]["qc_status"], "passed")

    def test_comparison_and_report_do_not_modify_inputs(self) -> None:
        entry1 = self.write_entry("entry1.csv", "Sleep,1,bed,.500,.100\n")
        entry2 = self.write_entry("entry2.csv", "Sleep,1,rest,.501,.100\n")
        entry1_before = entry1.read_bytes()
        entry2_before = entry2.read_bytes()
        output = self.directory / "qc" / "appendixA_diff.md"

        write_report(entry1, entry2, output)

        self.assertEqual(entry1.read_bytes(), entry1_before)
        self.assertEqual(entry2.read_bytes(), entry2_before)

    def test_reordered_schema_columns_are_accepted(self) -> None:
        entry1 = self.directory / "entry1.csv"
        entry1.write_text(
            "position,list,fas,word,bas\n1,Sleep,.1,bed,.5\n",
            encoding="utf-8",
        )
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        result = compare_entries(entry1, entry2)

        self.assertEqual(result.structural, [])
        self.assertEqual(result.cells, [])

    def test_unexpected_column_is_rejected(self) -> None:
        entry1 = self.directory / "entry1.csv"
        entry1.write_text(
            "list,position,word,bas,invented\nSleep,1,bed,.5,.1\n",
            encoding="utf-8",
        )
        entry2 = self.write_entry("entry2.csv", "Sleep,1,bed,.5,.1\n")

        with self.assertRaisesRegex(EntryDiffError, "columns must be exactly"):
            compare_entries(entry1, entry2)


if __name__ == "__main__":
    unittest.main()
