#!/usr/bin/env python3
"""Generate the offline DRM-only cache for transformer Space 4."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shlex
import sys
from datetime import date
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from similarity.common import normalize_word
from similarity.transformer_embeddings import (
    CARRIER_PREFIX,
    CARRIER_SUFFIX,
    DIMENSIONS,
    MODEL_ID,
    MODEL_REVISION,
    PRIMARY_VARIANT,
)

EXPECTED_STUDIED_ROWS = 825
EXPECTED_LURE_ROWS = 55
TRANSFORMERS_VERSION = "4.57.6"
TORCH_VERSION = "2.8.0"


class TransformerCacheError(ValueError):
    """Raised when inputs or model outputs cannot produce a valid cache."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def provenance_path(path: Path) -> str:
    """Prefer repository-relative provenance labels when possible."""
    try:
        return str(path.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        return str(path)


def load_source_rows(appendix_a: Path, appendix_b: Path) -> list[dict[str, str]]:
    """Load only identifiers and words; outcome columns are never read."""
    try:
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
    except (OSError, ValueError) as error:
        raise TransformerCacheError("could not load transformer vocabulary fields") from error
    if len(data_a) != EXPECTED_STUDIED_ROWS or len(data_b) != EXPECTED_LURE_ROWS:
        raise TransformerCacheError(
            f"expected {EXPECTED_STUDIED_ROWS} study rows and {EXPECTED_LURE_ROWS} lures"
        )
    a_lists = {normalize_word(value) for value in data_a["list"]}
    b_lures = {normalize_word(value) for value in data_b["critical_item"]}
    if len(b_lures) != EXPECTED_LURE_ROWS or a_lists != b_lures:
        raise TransformerCacheError("Appendix A lists and Appendix B lures do not match")
    rows = [
        {
            "row_type": "studied_word",
            "list": row["list"],
            "position": row["position"],
            "source_word": row["word"],
        }
        for row in data_a.to_dict("records")
    ]
    rows.extend(
        {
            "row_type": "critical_lure",
            "list": row["critical_item"],
            "position": "",
            "source_word": row["critical_item"],
        }
        for row in data_b.to_dict("records")
    )
    return rows


def build_vocabulary(rows: Iterable[dict[str, str]]) -> tuple[str, ...]:
    """Return a stable, de-duplicated vocabulary independent of row order."""
    return tuple(sorted({normalize_word(row["source_word"]) for row in rows}))


def variant_input(word: str, variant: str) -> tuple[str, tuple[int, int]]:
    """Construct the exact input and target character span."""
    word = normalize_word(word)
    if variant == "bare":
        return word, (0, len(word))
    if variant == "carrier":
        text = f"{CARRIER_PREFIX}{word}{CARRIER_SUFFIX}"
        return text, (len(CARRIER_PREFIX), len(CARRIER_PREFIX) + len(word))
    raise ValueError("variant must be 'bare' or 'carrier'")


def target_token_indices(
    offsets: Iterable[Iterable[int]],
    special_tokens_mask: Iterable[int],
    target_span: tuple[int, int],
) -> tuple[int, ...]:
    """Select non-special tokens whose character spans overlap the target."""
    start, end = target_span
    indices = tuple(
        index
        for index, (offset, special) in enumerate(zip(offsets, special_tokens_mask))
        if not int(special)
        and int(offset[1]) > int(offset[0])
        and int(offset[0]) < end
        and int(offset[1]) > start
    )
    if not indices:
        raise TransformerCacheError("tokenizer produced no recoverable target tokens")
    return indices


def mean_pool_subwords(hidden_states: np.ndarray, indices: Iterable[int]) -> np.ndarray:
    """Mean-pool the selected target subwords using one fixed rule."""
    selected = hidden_states[np.asarray(tuple(indices), dtype=int)]
    if selected.ndim != 2 or not len(selected):
        raise TransformerCacheError("target-token hidden states are empty or invalid")
    vector = np.mean(selected, axis=0)
    if not np.isfinite(vector).all() or np.linalg.norm(vector) == 0:
        raise TransformerCacheError("pooled transformer vector must be finite and nonzero")
    return vector.astype(np.float32)


def extract_embeddings(
    vocabulary: tuple[str, ...],
    variant: str,
    *,
    batch_size: int = 32,
    model_cache: Path | None = None,
) -> tuple[dict[str, np.ndarray], dict[str, str], dict[str, int]]:
    """Run the pinned frozen model; imported lazily to keep normal tests light."""
    try:
        import torch
        import transformers
        from transformers import AutoModel, AutoTokenizer
    except ImportError as error:
        raise TransformerCacheError(
            "install requirements-transformer.txt to regenerate Space 4"
        ) from error
    if transformers.__version__ != TRANSFORMERS_VERSION:
        raise TransformerCacheError(
            f"transformers {TRANSFORMERS_VERSION} required; found {transformers.__version__}"
        )
    if torch.__version__.split("+")[0] != TORCH_VERSION:
        raise TransformerCacheError(f"torch {TORCH_VERSION} required; found {torch.__version__}")
    kwargs = {"revision": MODEL_REVISION}
    if model_cache is not None:
        kwargs["cache_dir"] = str(model_cache)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, use_fast=True, **kwargs)
    model = AutoModel.from_pretrained(MODEL_ID, **kwargs)
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad_(False)

    results: dict[str, np.ndarray] = {}
    failures: dict[str, str] = {}
    token_counts: dict[str, int] = {}
    for offset in range(0, len(vocabulary), batch_size):
        words = vocabulary[offset : offset + batch_size]
        inputs_and_spans = [variant_input(word, variant) for word in words]
        texts = [item[0] for item in inputs_and_spans]
        encoded = tokenizer(
            texts,
            padding=True,
            return_tensors="pt",
            return_offsets_mapping=True,
            return_special_tokens_mask=True,
        )
        offsets = encoded.pop("offset_mapping").cpu().numpy()
        masks = encoded.pop("special_tokens_mask").cpu().numpy()
        with torch.no_grad():
            hidden = model(**encoded).last_hidden_state.cpu().numpy()
        for index, (word, (_, span)) in enumerate(zip(words, inputs_and_spans)):
            try:
                indices = target_token_indices(offsets[index], masks[index], span)
                results[word] = mean_pool_subwords(hidden[index], indices)
                token_counts[word] = len(indices)
            except (TransformerCacheError, ValueError) as error:
                failures[word] = str(error)
    return results, failures, token_counts


def _matrix(results: dict[str, np.ndarray], dimensions: int) -> tuple[list[str], np.ndarray]:
    tokens = sorted(results)
    matrix = (
        np.stack([results[token] for token in tokens]).astype(np.float32)
        if tokens
        else np.empty((0, dimensions), dtype=np.float32)
    )
    if matrix.shape != (len(tokens), dimensions) or not np.isfinite(matrix).all():
        raise TransformerCacheError("transformer cache has an invalid matrix")
    if len(matrix) and np.any(np.linalg.norm(matrix.astype(np.float64), axis=1) == 0):
        raise TransformerCacheError("transformer cache contains a zero-norm vector")
    return tokens, matrix


def write_cache(
    rows: list[dict[str, str]],
    bare_results: dict[str, np.ndarray],
    carrier_results: dict[str, np.ndarray],
    bare_failures: dict[str, str],
    carrier_failures: dict[str, str],
    token_counts: dict[str, dict[str, int]],
    output_dir: Path,
    creation_command: str,
    *,
    dimensions: int = DIMENSIONS,
    appendix_a: Path = ROOT / "data/v1.0/appendix_a.csv",
    appendix_b: Path = ROOT / "data/v1.0/appendix_b.csv",
) -> dict[str, object]:
    vocabulary = build_vocabulary(rows)
    bare_tokens, bare_matrix = _matrix(bare_results, dimensions)
    carrier_tokens, carrier_matrix = _matrix(carrier_results, dimensions)
    if not set(bare_tokens).issubset(vocabulary) or not set(carrier_tokens).issubset(vocabulary):
        raise TransformerCacheError("result tokens must belong to the source vocabulary")
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_path = output_dir / "required_vectors.npz"
    width = max(map(len, vocabulary), default=1)
    np.savez_compressed(
        cache_path,
        vocabulary=np.asarray(vocabulary, dtype=f"<U{width}"),
        bare_tokens=np.asarray(bare_tokens, dtype=f"<U{width}"),
        bare_vectors=bare_matrix,
        carrier_tokens=np.asarray(carrier_tokens, dtype=f"<U{width}"),
        carrier_vectors=carrier_matrix,
    )
    coverage_path = output_dir / "coverage.csv"
    fieldnames = [
        "row_type", "list", "position", "source_word", "normalized_word",
        "bare_status", "bare_target_tokens", "bare_error",
        "carrier_status", "carrier_target_tokens", "carrier_error",
    ]
    with coverage_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            word = normalize_word(row["source_word"])
            writer.writerow({
                **row,
                "normalized_word": word,
                "bare_status": "represented" if word in bare_results else "failed",
                "bare_target_tokens": token_counts.get("bare", {}).get(word, ""),
                "bare_error": bare_failures.get(word, ""),
                "carrier_status": "represented" if word in carrier_results else "failed",
                "carrier_target_tokens": token_counts.get("carrier", {}).get(word, ""),
                "carrier_error": carrier_failures.get(word, ""),
            })

    # Use the public loader/report code so metadata and runtime reporting cannot drift.
    from similarity.transformer_embeddings import (
        compare_transformer_variants,
        transformer_coverage_report,
    )
    coverage = transformer_coverage_report(cache_path, appendix_a, appendix_b).to_dict()
    agreement = compare_transformer_variants(
        cache_path,
        appendix_a,
        appendix_b,
        dimensions=dimensions,
        verify_metadata=False,
    ).to_dict()
    agreement_path = output_dir / "agreement.csv"
    with agreement_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=["word", "bare_carrier_cosine"], lineterminator="\n"
        )
        writer.writeheader()
        for word in sorted(set(bare_results) & set(carrier_results)):
            bare_vector = bare_results[word].astype(np.float64)
            carrier_vector = carrier_results[word].astype(np.float64)
            cosine = np.dot(bare_vector, carrier_vector) / (
                np.linalg.norm(bare_vector) * np.linalg.norm(carrier_vector)
            )
            writer.writerow({"word": word, "bare_carrier_cosine": repr(float(cosine))})
    metadata = {
        "model": {
            "identifier": MODEL_ID,
            "revision": MODEL_REVISION,
            "source_url": f"https://huggingface.co/{MODEL_ID}",
            "license": "Apache-2.0",
            "approved_model_previously_present": False,
            "scientifically_confirmed_choice": False,
        },
        "libraries": {"transformers": TRANSFORMERS_VERSION, "torch": TORCH_VERSION},
        "extraction": {
            "layer": "last_hidden_state (final DistilBERT transformer layer)",
            "pooling": "arithmetic mean of target-word subword token vectors",
            "multi_subword_treatment": "mean",
            "special_tokens_excluded": True,
            "carrier_uses_target_tokens_only": True,
            "dimensions": dimensions,
            "stored_dtype": "float32",
            "normalization": "L2-normalized at cache load before cosine dot product",
            "bare_input": "{normalized_word}",
            "carrier_template": f"{CARRIER_PREFIX}{{normalized_word}}{CARRIER_SUFFIX}",
            "target_recovery": "fast-tokenizer character offsets overlapping the known target span",
        },
        "primary_representation": {
            "variant": PRIMARY_VARIANT,
            "fixed_independently_of_outcomes": True,
            "reason": (
                "DRM stimuli are isolated study words; bare encoding introduces the fewest "
                "additional semantic assumptions. Carrier encoding is a prespecified robustness check."
            ),
        },
        "source_columns": {
            "appendix_a": ["list", "position", "word"],
            "appendix_b": ["critical_item"],
            "outcomes_used": False,
        },
        "source_data": {
            provenance_path(appendix_a): sha256_file(appendix_a),
            provenance_path(appendix_b): sha256_file(appendix_b),
        },
        "creation_date": date.today().isoformat(),
        "creation_command": creation_command,
        "coverage": coverage,
        "agreement": agreement,
        "cache": {
            "file": cache_path.name,
            "sha256": sha256_file(cache_path),
            "size_bytes": cache_path.stat().st_size,
            "vocabulary_count": len(vocabulary),
            "bare_shape": list(bare_matrix.shape),
            "carrier_shape": list(carrier_matrix.shape),
        },
        "coverage_file": {
            "file": coverage_path.name,
            "sha256": sha256_file(coverage_path),
        },
        "agreement_file": {
            "file": agreement_path.name,
            "sha256": sha256_file(agreement_path),
            "rows": len(set(bare_results) & set(carrier_results)),
        },
    }
    (output_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix-a", type=Path, default=ROOT / "data/v1.0/appendix_a.csv")
    parser.add_argument("--appendix-b", type=Path, default=ROOT / "data/v1.0/appendix_b.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/transformer")
    parser.add_argument("--model-cache", type=Path, default=ROOT / "data/transformer/.cache")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()
    rows = load_source_rows(args.appendix_a, args.appendix_b)
    vocabulary = build_vocabulary(rows)
    bare, bare_failures, bare_counts = extract_embeddings(
        vocabulary, "bare", batch_size=args.batch_size, model_cache=args.model_cache
    )
    carrier, carrier_failures, carrier_counts = extract_embeddings(
        vocabulary, "carrier", batch_size=args.batch_size, model_cache=args.model_cache
    )
    command = " ".join(shlex.quote(part) for part in [sys.executable, *sys.argv])
    metadata = write_cache(
        rows, bare, carrier, bare_failures, carrier_failures,
        {"bare": bare_counts, "carrier": carrier_counts}, args.output_dir, command,
        appendix_a=args.appendix_a,
        appendix_b=args.appendix_b,
    )
    print(json.dumps({"coverage": metadata["coverage"], "agreement": metadata["agreement"]}, indent=2))


if __name__ == "__main__":
    main()
