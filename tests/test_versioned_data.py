"""Repository-level checks for the immutable v1.0 data release."""

import unittest
from pathlib import Path

import pandas as pd

from tools.validate import validate_appendices
from tools.verify_checksums import verify_manifest


ROOT = Path(__file__).parents[1]


class VersionedDataTests(unittest.TestCase):
    def test_expected_structure_and_checksums(self) -> None:
        directory = ROOT / "data" / "v1.0"
        self.assertEqual(
            {path.name for path in directory.iterdir() if path.is_file()},
            {"README.md", "SHA256SUMS", "appendix_a.csv", "appendix_b.csv"},
        )
        self.assertEqual(
            set(verify_manifest(directory / "SHA256SUMS")),
            {"README.md", "appendix_a.csv", "appendix_b.csv"},
        )

    def test_versioned_files_are_byte_preserving_verified_copies(self) -> None:
        for filename in ("appendix_a.csv", "appendix_b.csv"):
            self.assertEqual(
                (ROOT / "data" / "v1.0" / filename).read_bytes(),
                (ROOT / "data" / "verified" / filename).read_bytes(),
            )

    def test_verified_appendices_are_complete_and_map_one_to_one(self) -> None:
        appendix_a = pd.read_csv(ROOT / "data/verified/appendix_a.csv")
        appendix_b = pd.read_csv(ROOT / "data/verified/appendix_b.csv")
        validate_appendices(appendix_a, appendix_b, require_complete_tables=True)
        self.assertEqual(len(appendix_a), 825)
        self.assertEqual(appendix_a["list"].nunique(), 55)
        self.assertEqual(len(appendix_b), 55)
        self.assertEqual(appendix_b["critical_item"].nunique(), 55)
        self.assertEqual(
            set(appendix_a["list"].str.strip().str.casefold()),
            set(appendix_b["critical_item"].str.strip().str.casefold()),
        )

    def test_verified_appendix_b_is_byte_identical_to_both_entries(self) -> None:
        verified = (ROOT / "data/verified/appendix_b.csv").read_bytes()
        self.assertEqual(verified, (ROOT / "data/entry1/appendixB.csv").read_bytes())
        self.assertEqual(verified, (ROOT / "data/entry2/appendixB.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
