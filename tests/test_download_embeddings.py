"""Offline tests for embedding download, checksum, and extraction behavior."""

import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.download_embeddings import (
    DownloadError,
    MEMBER_NAME,
    prepare_model,
)


class DownloadEmbeddingTests(unittest.TestCase):
    def test_local_archive_downloads_once_and_verifies_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "fixture.zip"
            with zipfile.ZipFile(source, "w") as package:
                package.writestr(MEMBER_NAME, "word 0.1 0.2\n")
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            cache = root / "cache"
            vector_file, first = prepare_model(cache, source.as_uri(), digest)
            self.assertEqual(vector_file.read_text(), "word 0.1 0.2\n")
            self.assertTrue(first["downloaded_now"])
            _, second = prepare_model(cache, source.as_uri(), digest)
            self.assertFalse(second["downloaded_now"])

    def test_checksum_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "fixture.zip"
            with zipfile.ZipFile(source, "w") as package:
                package.writestr(MEMBER_NAME, "word 0.1\n")
            with self.assertRaisesRegex(DownloadError, "checksum mismatch"):
                prepare_model(root / "cache", source.as_uri(), "0" * 64)

    def test_existing_extracted_model_does_not_download_archive(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = Path(temporary) / "cache"
            cache.mkdir()
            existing = cache / MEMBER_NAME
            existing.write_text("word 0.1 0.2\n")
            vector_file, metadata = prepare_model(
                cache, "https://invalid.example/should-not-download.zip"
            )
            self.assertEqual(vector_file, existing)
            self.assertFalse(metadata["downloaded_now"])
            self.assertIsNone(metadata["archive_sha256"])


if __name__ == "__main__":
    unittest.main()
