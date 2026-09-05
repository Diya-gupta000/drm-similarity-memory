#!/usr/bin/env python3
"""Cache the GloVe vectors required by verified DRM Appendices A and B."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shlex
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODEL_NAME = "glove.6B.300d"
DIMENSIONS = 300
MODEL_SOURCE_URL = "https://nlp.stanford.edu/data/glove.6B.zip"
NORMALIZATION_POLICY = "exact token first; otherwise Unicode casefold only"
PRIMARY_SELECTION_REASON = (
    "A fixed, widely used pretrained distributional semantic space provides a "
    "reproducible context-independent static-embedding baseline at the same "
    "300-dimensional scale as the LSA comparison. Outcome values are not used "
    "for embedding selection, vocabulary construction, normalization, vector "
    "preparation, similarity scoring, or coverage decisions."
)
EXPECTED_STUDIED_ROWS = 825
EXPECTED_LURE_ROWS = 55


class EmbeddingCacheError(ValueError):
    """Raised when source data or embeddings cannot produce a valid cache."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_token(token: str) -> str:
    """Apply the sole fallback normalization: Unicode case-folding."""
    return token.casefold()


def load_source_rows(appendix_a: Path, appendix_b: Path) -> list[dict[str, str]]:
    """Load only identifier and token fields used to construct the GloVe cache."""
    data_a = pd.read_csv(
        appendix_a,
        usecols=["list", "position", "word"],
        dtype=str,
        keep_default_na=False,
    )
    data_b = pd.read_csv(
        appendix_b,
        usecols=["critical_item"],
        dtype=str,
        keep_default_na=False,
    )
    if len(data_a) != EXPECTED_STUDIED_ROWS or len(data_b) != EXPECTED_LURE_ROWS:
        raise EmbeddingCacheError(
            f"expected {EXPECTED_STUDIED_ROWS} studied and {EXPECTED_LURE_ROWS} lure rows; "
            f"found {len(data_a)} and {len(data_b)}"
        )
    a_lists = {value.strip().casefold() for value in data_a["list"]}
    b_lures = {value.strip().casefold() for value in data_b["critical_item"]}
    if a_lists != b_lures or len(a_lists) != EXPECTED_LURE_ROWS:
        raise EmbeddingCacheError(
            "verified Appendix B critical_item values do not map one-to-one to Appendix A lists"
        )
    rows = [
        {
            "row_type": "studied_word",
            "list": row["list"],
            "position": row["position"],
            "source_token": row["word"],
        }
        for row in data_a.to_dict("records")
    ]
    rows.extend(
        {
            "row_type": "critical_lure",
            "list": row["critical_item"],
            "position": "",
            "source_token": row["critical_item"],
        }
        for row in data_b.to_dict("records")
    )
    return rows


def read_required_vectors(
    embedding_file: Path, candidates: set[str], dimensions: int = DIMENSIONS
) -> dict[str, np.ndarray]:
    """Scan a text model once and retain only candidate tokens."""
    vectors = {}
    with embedding_file.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            token, separator, values_text = line.rstrip("\n").partition(" ")
            if not separator or token not in candidates:
                continue
            try:
                vector = np.fromstring(values_text, sep=" ", dtype=np.float32)
            except ValueError as error:
                raise EmbeddingCacheError(
                    f"invalid vector on embedding line {line_number}"
                ) from error
            if vector.shape != (dimensions,) or not np.isfinite(vector).all():
                raise EmbeddingCacheError(
                    f"{token!r} must have {dimensions} finite numeric values; "
                    f"found shape {vector.shape}"
                )
            vectors[token] = vector
    return vectors


def build_cache(
    appendix_a: Path,
    appendix_b: Path,
    embedding_file: Path,
    output_dir: Path,
    creation_command: str,
    model_name: str = MODEL_NAME,
    dimensions: int = DIMENSIONS,
) -> dict:
    rows = load_source_rows(appendix_a, appendix_b)
    candidates = {
        candidate
        for row in rows
        for candidate in (row["source_token"], normalize_token(row["source_token"]))
    }
    available = read_required_vectors(embedding_file, candidates, dimensions)
    coverage_rows = []
    matched_vectors = {}
    for row in rows:
        source = row["source_token"]
        normalized = normalize_token(source)
        if source in available:
            lookup, match_type = source, "exact"
        elif normalized in available:
            lookup, match_type = normalized, "normalized"
        else:
            lookup, match_type = "", "oov"
        coverage_rows.append(
            {**row, "lookup_token": lookup, "match_type": match_type}
        )
        if lookup:
            matched_vectors[lookup] = available[lookup]

    tokens = sorted(matched_vectors)
    matrix = (
        np.stack([matched_vectors[token] for token in tokens]).astype(np.float32)
        if tokens
        else np.empty((0, dimensions), dtype=np.float32)
    )
    if matrix.shape != (len(tokens), dimensions) or not np.isfinite(matrix).all():
        raise EmbeddingCacheError("cached matrix is not finite or has the wrong shape")
    if len(matrix) and np.any(np.linalg.norm(matrix.astype(np.float64), axis=1) == 0):
        raise EmbeddingCacheError("cached vectors must have nonzero norms")

    output_dir.mkdir(parents=True, exist_ok=True)
    coverage_path = output_dir / "coverage.csv"
    with coverage_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(coverage_rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(coverage_rows)
    cache_path = output_dir / "required_vectors.npz"
    np.savez_compressed(
        cache_path,
        tokens=np.asarray(tokens, dtype=f"<U{max((len(t) for t in tokens), default=1)}"),
        vectors=matrix,
    )

    row_counts = Counter(row["match_type"] for row in coverage_rows)
    unique_sources = sorted({row["source_token"] for row in coverage_rows})
    unique_status = {}
    for source in unique_sources:
        statuses = {
            row["match_type"] for row in coverage_rows if row["source_token"] == source
        }
        unique_status[source] = "exact" if "exact" in statuses else (
            "normalized" if "normalized" in statuses else "oov"
        )
    unique_counts = Counter(unique_status.values())
    metadata = {
        "model": model_name,
        "dimensions": dimensions,
        "model_source_url": MODEL_SOURCE_URL,
        "model_terms": "Open Data Commons PDDL 1.0",
        "model_file": embedding_file.name,
        "model_file_sha256": sha256_file(embedding_file),
        "normalization_policy": NORMALIZATION_POLICY,
        "primary_selection": {
            "reason": PRIMARY_SELECTION_REASON,
            "independent_of_outcome_performance": True,
        },
        "source_data": {
            str(appendix_a): sha256_file(appendix_a),
            str(appendix_b): sha256_file(appendix_b),
        },
        "creation_date": date.today().isoformat(),
        "creation_command": creation_command,
        "coverage": {
            "row_total": len(coverage_rows),
            "row_exact": row_counts["exact"],
            "row_normalized": row_counts["normalized"],
            "row_oov": row_counts["oov"],
            "unique_token_total": len(unique_sources),
            "unique_token_exact": unique_counts["exact"],
            "unique_token_normalized": unique_counts["normalized"],
            "unique_token_oov": unique_counts["oov"],
        },
        "cache": {
            "file": "required_vectors.npz",
            "sha256": sha256_file(cache_path),
            "token_count": len(tokens),
            "vector_shape": list(matrix.shape),
            "dtype": str(matrix.dtype),
            "all_values_finite": bool(np.isfinite(matrix).all()),
            "all_norms_nonzero": bool(
                not len(matrix)
                or np.all(np.linalg.norm(matrix.astype(np.float64), axis=1) > 0)
            ),
        },
        "coverage_file": {
            "file": "coverage.csv",
            "sha256": sha256_file(coverage_path),
        },
    }
    download_metadata = embedding_file.parent / "download_metadata.json"
    if download_metadata.exists():
        metadata["model_download"] = json.loads(
            download_metadata.read_text(encoding="utf-8")
        )
    (output_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix-a", type=Path, default=Path("data/v1.0/appendix_a.csv"))
    parser.add_argument("--appendix-b", type=Path, default=Path("data/v1.0/appendix_b.csv"))
    parser.add_argument(
        "--embeddings", type=Path,
        default=Path("data/embeddings/.cache/glove.6B.300d.txt"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/embeddings"))
    args = parser.parse_args()
    command = " ".join(shlex.quote(part) for part in [sys.executable, *sys.argv])
    try:
        metadata = build_cache(
            args.appendix_a, args.appendix_b, args.embeddings,
            args.output_dir, command,
        )
    except (EmbeddingCacheError, OSError, ValueError) as error:
        parser.exit(1, f"Embedding cache failed: {error}\n")
    print(json.dumps(metadata["coverage"], sort_keys=True))
    print(f"Cache shape: {metadata['cache']['vector_shape']}")


if __name__ == "__main__":
    main()
