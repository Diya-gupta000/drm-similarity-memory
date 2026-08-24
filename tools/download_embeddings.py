#!/usr/bin/env python3
"""Download and extract the selected GloVe 6B 300d embedding file."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

MODEL_NAME = "glove.6B.300d"
DIMENSIONS = 300
SOURCE_URL = "https://nlp.stanford.edu/data/glove.6B.zip"
ARCHIVE_NAME = "glove.6B.zip"
MEMBER_NAME = "glove.6B.300d.txt"


class DownloadError(RuntimeError):
    """Raised when the model cannot be downloaded or verified."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_if_missing(url: str, destination: Path) -> bool:
    """Download URL atomically only when DESTINATION is absent."""
    if destination.exists():
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(url) as response, partial.open("wb") as output:
            shutil.copyfileobj(response, output)
        partial.replace(destination)
    except Exception as error:
        partial.unlink(missing_ok=True)
        raise DownloadError(f"download failed: {error}") from error
    return True


def prepare_model(
    cache_dir: Path,
    source_url: str = SOURCE_URL,
    expected_sha256: str | None = None,
) -> tuple[Path, dict]:
    """Ensure the archive and selected model member exist and return metadata."""
    archive = cache_dir / ARCHIVE_NAME
    vector_file = cache_dir / MEMBER_NAME
    if not vector_file.exists():
        downloaded = download_if_missing(source_url, archive)
    else:
        downloaded = False
    archive_sha256 = sha256_file(archive) if archive.exists() else None
    if expected_sha256 and archive_sha256 and archive_sha256 != expected_sha256:
        raise DownloadError(
            f"archive checksum mismatch: expected {expected_sha256}, got {archive_sha256}"
        )
    if not vector_file.exists():
        try:
            with zipfile.ZipFile(archive) as package:
                if MEMBER_NAME not in package.namelist():
                    raise DownloadError(f"archive does not contain {MEMBER_NAME}")
                with package.open(MEMBER_NAME) as source, vector_file.open("wb") as output:
                    shutil.copyfileobj(source, output)
        except (OSError, zipfile.BadZipFile) as error:
            vector_file.unlink(missing_ok=True)
            raise DownloadError(f"could not extract model: {error}") from error
    metadata = {
        "model": MODEL_NAME,
        "dimensions": DIMENSIONS,
        "source_url": source_url,
        "download_date": date.today().isoformat(),
        "archive": ARCHIVE_NAME,
        "archive_sha256": archive_sha256,
        "authoritative_checksum_available": False,
        "downloaded_now": downloaded,
        "vector_file": MEMBER_NAME,
        "vector_file_sha256": sha256_file(vector_file),
    }
    (cache_dir / "download_metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return vector_file, metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/embeddings/.cache"))
    parser.add_argument("--url", default=SOURCE_URL)
    parser.add_argument(
        "--expected-sha256",
        help="authoritative or previously recorded archive SHA-256, when available",
    )
    args = parser.parse_args()
    try:
        vector_file, metadata = prepare_model(
            args.cache_dir, args.url, args.expected_sha256
        )
    except DownloadError as error:
        parser.exit(1, f"Embedding download failed: {error}\n")
    print(f"Ready: {vector_file}")
    print(f"Archive SHA-256: {metadata['archive_sha256'] or 'archive not retained'}")
    print(f"Vector-file SHA-256: {metadata['vector_file_sha256']}")


if __name__ == "__main__":
    main()
