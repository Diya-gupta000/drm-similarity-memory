"""Tests for portable versioned-data checksum manifests."""

import tempfile
import unittest
from pathlib import Path

from tools.verify_checksums import (
    ChecksumError,
    generate_manifest,
    verify_manifest,
    write_manifest,
)


class ChecksumTests(unittest.TestCase):
    def test_generation_is_sorted_and_verifies_all_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "z.csv").write_bytes(b"z\n")
            (directory / "a.csv").write_bytes(b"a\n")
            manifest = write_manifest(directory)
            self.assertEqual(
                [line.split("  ", 1)[1] for line in manifest.read_text().splitlines()],
                ["a.csv", "z.csv"],
            )
            self.assertEqual(verify_manifest(manifest), ["a.csv", "z.csv"])
            self.assertEqual(generate_manifest(directory), manifest.read_text())

    def test_changed_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            data = directory / "data.csv"
            data.write_bytes(b"original")
            manifest = write_manifest(directory)
            data.write_bytes(b"changed")
            with self.assertRaisesRegex(ChecksumError, "checksum mismatch"):
                verify_manifest(manifest)

    def test_unlisted_sibling_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "data.csv").write_bytes(b"data")
            manifest = write_manifest(directory)
            (directory / "unlisted.txt").write_text("unlisted")
            with self.assertRaisesRegex(ChecksumError, "file set mismatch"):
                verify_manifest(manifest)


if __name__ == "__main__":
    unittest.main()
