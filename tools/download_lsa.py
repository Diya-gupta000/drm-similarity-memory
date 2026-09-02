#!/usr/bin/env python3
"""Download and checksum the selected public pretrained TASA LSA resource."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import urllib.request
from datetime import date
from pathlib import Path


SOURCE_PAGE = "https://sites.google.com/site/fritzgntr/software-resources/semantic_spaces"
SOURCE_URL = (
    "https://drive.usercontent.google.com/download?"
    "id=1PjSy9qyy7Sh3T9higCPqtgnG0_ffiuBC&export=download&confirm=t"
)
EXPECTED_SHA256 = "010fffbbfd435c840d556083b06bef56df459631214fe30de711b21584e5d0ed"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(destination: Path, url: str = SOURCE_URL) -> dict[str, object]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        partial = destination.with_suffix(destination.suffix + ".part")
        try:
            with urllib.request.urlopen(url) as response, partial.open("wb") as output:
                shutil.copyfileobj(response, output)
            partial.replace(destination)
        except Exception:
            partial.unlink(missing_ok=True)
            raise
    checksum = sha256_file(destination)
    if checksum != EXPECTED_SHA256:
        raise ValueError(
            f"TASA.rda checksum mismatch: expected {EXPECTED_SHA256}, got {checksum}"
        )
    metadata = {
        "download_date": date.today().isoformat(),
        "source_page": SOURCE_PAGE,
        "source_url": url,
        "file": destination.name,
        "bytes": destination.stat().st_size,
        "sha256": checksum,
    }
    (destination.parent / "download_metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/lsa/.cache/TASA.rda"))
    args = parser.parse_args()
    metadata = download(args.output)
    print(json.dumps(metadata, sort_keys=True))


if __name__ == "__main__":
    main()
