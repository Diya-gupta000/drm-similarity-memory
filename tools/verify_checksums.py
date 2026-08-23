#!/usr/bin/env python3
"""Generate or verify a portable SHA256SUMS manifest."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

CHECKSUM_FILENAME = "SHA256SUMS"


class ChecksumError(ValueError):
    """Raised when a checksum manifest is malformed or fails verification."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate_manifest(directory: Path) -> str:
    """Return deterministic checksums for every regular file except the manifest."""
    files = sorted(
        path
        for path in directory.iterdir()
        if path.is_file() and path.name != CHECKSUM_FILENAME
    )
    return "".join(f"{sha256_file(path)}  {path.name}\n" for path in files)


def write_manifest(directory: Path) -> Path:
    manifest = directory / CHECKSUM_FILENAME
    manifest.write_text(generate_manifest(directory), encoding="utf-8")
    return manifest


def parse_manifest(manifest: Path) -> list[tuple[str, str]]:
    entries = []
    for line_number, line in enumerate(
        manifest.read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line or "  " not in line:
            raise ChecksumError(f"malformed checksum line {line_number}")
        digest, filename = line.split("  ", 1)
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ChecksumError(f"invalid SHA-256 on line {line_number}")
        if not filename or Path(filename).name != filename:
            raise ChecksumError(f"unsafe filename on line {line_number}")
        entries.append((digest, filename))
    if not entries:
        raise ChecksumError("checksum manifest is empty")
    return entries


def verify_manifest(manifest: Path) -> list[str]:
    """Verify all entries and require coverage of every sibling file."""
    entries = parse_manifest(manifest)
    expected_names = {name for _, name in entries}
    actual_names = {
        path.name
        for path in manifest.parent.iterdir()
        if path.is_file() and path.name != manifest.name
    }
    if expected_names != actual_names:
        missing = sorted(actual_names - expected_names)
        extra = sorted(expected_names - actual_names)
        raise ChecksumError(
            f"manifest file set mismatch; missing={missing}, nonexistent={extra}"
        )
    verified = []
    for expected, filename in entries:
        actual = sha256_file(manifest.parent / filename)
        if actual != expected:
            raise ChecksumError(
                f"checksum mismatch for {filename}: expected {expected}, got {actual}"
            )
        verified.append(filename)
    return verified


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="SHA256SUMS file, or directory with --write")
    parser.add_argument("--write", action="store_true", help="write PATH/SHA256SUMS")
    args = parser.parse_args()
    try:
        if args.write:
            manifest = write_manifest(args.path)
            print(f"Wrote {manifest}")
        else:
            verified = verify_manifest(args.path)
            print(f"Verified {len(verified)} files from {args.path}")
    except (ChecksumError, OSError) as error:
        parser.exit(1, f"Checksum verification failed: {error}\n")


if __name__ == "__main__":
    main()
