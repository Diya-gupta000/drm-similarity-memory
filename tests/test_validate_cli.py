"""CLI tests for staged, complete, and cross-table validation modes."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_validate import valid_lists
from tests.test_validate_appendix_b import valid_examples


class ValidationCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_directory.name)
        self.validator = Path(__file__).parents[1] / "tools" / "validate.py"

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def write_appendix_a(self, count: int) -> Path:
        path = self.directory / f"appendixA-{count}.csv"
        valid_lists(count).to_csv(path, index=False)
        return path

    def write_appendix_b(self, count: int) -> Path:
        path = self.directory / f"appendixB-{count}.csv"
        valid_examples(count).to_csv(path, index=False)
        return path

    def run_validator(self, *arguments: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.validator), *arguments],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_staged_appendix_a_cli_accepts_partial_table(self) -> None:
        result = self.run_validator(str(self.write_appendix_a(1)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Appendix A validation passed", result.stdout)

    def test_complete_appendix_a_cli_accepts_55_lists(self) -> None:
        result = self.run_validator(
            str(self.write_appendix_a(55)), "--complete-tables"
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_complete_appendix_a_cli_rejects_54_lists(self) -> None:
        result = self.run_validator(
            str(self.write_appendix_a(54)), "--complete-tables"
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("exactly 55 unique DRM lists", result.stderr)

    def test_staged_appendix_b_cli_accepts_partial_table(self) -> None:
        result = self.run_validator(
            str(self.write_appendix_b(1)), "--appendix", "b"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Appendix B validation passed", result.stdout)

    def test_complete_appendix_b_cli_rejects_54_rows(self) -> None:
        result = self.run_validator(
            str(self.write_appendix_b(54)),
            "--appendix",
            "b",
            "--complete-tables",
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("exactly 55 unique critical-item rows", result.stderr)

    def test_complete_cross_table_cli_accepts_matching_tables(self) -> None:
        appendix_a = self.write_appendix_a(55)
        appendix_b = self.write_appendix_b(55)
        result = self.run_validator(
            str(appendix_a),
            "--appendix-b-file",
            str(appendix_b),
            "--complete-tables",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Appendix A/B validation passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
