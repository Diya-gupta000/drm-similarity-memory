#!/usr/bin/env python3
"""Extract the canonical DRM vocabulary from the pretrained TASA LSA space."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from similarity.common import normalize_word
from tools.download_lsa import SOURCE_PAGE, SOURCE_URL
from tools.validate import validate_appendices


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_cache(
    appendix_a: Path,
    appendix_b: Path,
    source_file: Path,
    output_directory: Path,
) -> dict[str, object]:
    data_a = pd.read_csv(appendix_a, dtype=str, keep_default_na=False)
    data_b = pd.read_csv(appendix_b, dtype=str, keep_default_na=False)
    validate_appendices(data_a, data_b, require_complete_tables=True)

    converted = rdata.conversion.convert(rdata.parser.parse_file(source_file))
    if set(converted) != {"TASA"}:
        raise ValueError("TASA.rda must contain exactly the TASA matrix")
    matrix = converted["TASA"]
    if matrix.shape != (92393, 300):
        raise ValueError(f"unexpected TASA matrix shape: {matrix.shape}")
    source_tokens = [str(value) for value in matrix.coords["dim_0"].values]
    token_to_index = {token: index for index, token in enumerate(source_tokens)}
    if len(token_to_index) != len(source_tokens):
        raise ValueError("TASA vocabulary contains duplicate tokens")

    source_rows = [
        {
            "row_type": "studied_word",
            "list": row["list"],
            "position": row["position"],
            "source_token": row["word"],
        }
        for row in data_a.to_dict("records")
    ]
    source_rows.extend(
        {
            "row_type": "critical_lure",
            "list": row["critical_item"],
            "position": "",
            "source_token": row["critical_item"],
        }
        for row in data_b.to_dict("records")
    )
    coverage = []
    matched: dict[str, np.ndarray] = {}
    for row in source_rows:
        lookup = normalize_word(row["source_token"])
        if lookup in token_to_index:
            match_type = "exact" if lookup == row["source_token"] else "normalized"
            matched[lookup] = np.asarray(matrix.values[token_to_index[lookup]], dtype=np.float32)
        else:
            match_type, lookup = "oov", ""
        coverage.append({**row, "lookup_token": lookup, "match_type": match_type})

    tokens = sorted(matched)
    vectors = np.stack([matched[token] for token in tokens]).astype(np.float32)
    if vectors.shape != (len(tokens), 300) or not np.isfinite(vectors).all():
        raise ValueError("cached TASA LSA matrix is invalid")
    output_directory.mkdir(parents=True, exist_ok=True)
    cache_path = output_directory / "required_vectors.npz"
    np.savez_compressed(
        cache_path,
        tokens=np.asarray(tokens, dtype=f"<U{max(map(len, tokens))}"),
        vectors=vectors,
    )
    coverage_path = output_directory / "coverage.csv"
    with coverage_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(coverage[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(coverage)

    counts = Counter(row["match_type"] for row in coverage)
    metadata: dict[str, object] = {
        "space": "tasa_lsa_300d",
        "representation_type": "pretrained latent semantic analysis (LSA)",
        "dimensions": 300,
        "source_documents": 37651,
        "source_vocabulary": 92393,
        "source_page": SOURCE_PAGE,
        "source_url": SOURCE_URL,
        "resource_terms": (
            "provider describes its downloadable semantic spaces as freely available; "
            "no explicit license statement was found"
        ),
        "provider_warning": (
            "calculations do not necessarily reproduce the historical LSA website "
            "because different construction parameters were used"
        ),
        "citation": (
            "Guenther, Dudschig, and Kaup (2015), LSAfun, "
            "Behavior Research Methods 47:930-944, "
            "doi:10.3758/s13428-014-0529-0"
        ),
        "normalization": "strip, Unicode casefold, collapse whitespace; no substitutions",
        "similarity": "cosine",
        "creation_date": date.today().isoformat(),
        "source_file": source_file.name,
        "source_file_sha256": sha256_file(source_file),
        "source_data": {
            str(appendix_a): sha256_file(appendix_a),
            str(appendix_b): sha256_file(appendix_b),
        },
        "coverage": {
            "rows": len(coverage),
            "exact": counts["exact"],
            "normalized": counts["normalized"],
            "oov": counts["oov"],
        },
        "cache": {
            "file": cache_path.name,
            "sha256": sha256_file(cache_path),
            "tokens": len(tokens),
            "shape": list(vectors.shape),
            "dtype": str(vectors.dtype),
        },
        "coverage_file": {
            "file": coverage_path.name,
            "sha256": sha256_file(coverage_path),
        },
    }
    (output_directory / "metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix-a", type=Path, default=Path("data/v1.0/appendix_a.csv"))
    parser.add_argument("--appendix-b", type=Path, default=Path("data/v1.0/appendix_b.csv"))
    parser.add_argument("--source", type=Path, default=Path("data/lsa/.cache/TASA.rda"))
    parser.add_argument("--output-directory", type=Path, default=Path("data/lsa"))
    args = parser.parse_args()
    metadata = build_cache(
        args.appendix_a, args.appendix_b, args.source, args.output_directory
    )
    print(json.dumps(metadata["coverage"], sort_keys=True))


if __name__ == "__main__":
    main()
