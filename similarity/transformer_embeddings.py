"""Frozen DistilBERT lexical/contextual cosine spaces for DRM Space 4."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from similarity.common import (
    DEFAULT_APPENDIX_A,
    DEFAULT_APPENDIX_B,
    ROOT,
    SimilarityError,
    SimilaritySpace,
    UnscorablePairError,
    WordRole,
    normalize_word,
)


MODEL_ID = "distilbert/distilbert-base-uncased"
MODEL_REVISION = "12040accade4e8a0f71eabdb258fecc2e7e948be"
DIMENSIONS = 768
CARRIER_PREFIX = "The word is "
CARRIER_SUFFIX = "."
PRIMARY_VARIANT = "bare"
DEFAULT_CACHE = ROOT / "data/transformer/required_vectors.npz"
DEFAULT_METADATA = ROOT / "data/transformer/metadata.json"
Variant = Literal["bare", "carrier"]


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class TransformerVariantCoverage:
    total_vocabulary_words: int
    represented_words: int
    failures: tuple[str, ...]
    study_rows: int
    represented_study_rows: int
    critical_lures: int
    represented_critical_lures: int
    drm_pairs: int
    represented_drm_pairs: int


@dataclass(frozen=True)
class TransformerCoverageReport:
    """Separate coverage accounting for both prespecified variants."""

    space_name: str
    bare: TransformerVariantCoverage
    carrier: TransformerVariantCoverage

    @property
    def complete(self) -> bool:
        return not self.bare.failures and not self.carrier.failures

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["complete"] = self.complete
        return result


@dataclass(frozen=True)
class TransformerAgreementReport:
    vocabulary_items_in_both: int
    drm_pairs_in_both: int
    within_word_cosine_mean: float
    within_word_cosine_median: float
    within_word_cosine_sd: float
    within_word_cosine_min: float
    within_word_cosine_max: float
    drm_pairwise_similarity_correlation: float

    def to_dict(self) -> dict[str, int | float]:
        return asdict(self)


class TransformerEmbeddingSpace(SimilaritySpace):
    """One prespecified view of the same validated two-variant cache."""

    def __init__(
        self,
        variant: Variant = PRIMARY_VARIANT,
        cache_path: Path = DEFAULT_CACHE,
        *,
        dimensions: int | None = DIMENSIONS,
        metadata_path: Path | None = None,
        verify_metadata: bool = True,
    ) -> None:
        if variant not in ("bare", "carrier"):
            raise ValueError("transformer variant must be 'bare' or 'carrier'")
        self.variant = variant
        self.name = f"distilbert_{variant}"
        self.cache_path = Path(cache_path)
        if verify_metadata and metadata_path is None and self.cache_path == DEFAULT_CACHE:
            metadata_path = DEFAULT_METADATA
        if verify_metadata and metadata_path is not None:
            self._verify_metadata(Path(metadata_path), dimensions)

        with np.load(self.cache_path, allow_pickle=False) as cache:
            vocabulary = [str(value) for value in cache["vocabulary"]]
            tokens = [str(value) for value in cache[f"{variant}_tokens"]]
            vectors = cache[f"{variant}_vectors"].astype(np.float64)
        if vocabulary != sorted(set(vocabulary)):
            raise ValueError("transformer vocabulary must be unique and sorted")
        if tokens != sorted(set(tokens)) or not set(tokens).issubset(vocabulary):
            raise ValueError(f"transformer {variant} tokens must be unique and sorted")
        if vectors.ndim != 2 or vectors.shape[0] != len(tokens):
            raise ValueError(f"invalid transformer {variant} cache")
        if dimensions is not None and vectors.shape[1] != dimensions:
            raise ValueError(
                f"transformer vectors must have {dimensions} dimensions; "
                f"found {vectors.shape[1]}"
            )
        norms = np.linalg.norm(vectors, axis=1)
        if not np.isfinite(vectors).all() or np.any(norms == 0):
            raise ValueError("transformer vectors must be finite and nonzero")
        self.vocabulary = tuple(vocabulary)
        self._vectors = {
            token: vector / norm for token, vector, norm in zip(tokens, vectors, norms)
        }

    def _verify_metadata(self, path: Path, dimensions: int | None) -> None:
        try:
            metadata = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"invalid transformer metadata: {path}") from error
        if metadata.get("model", {}).get("identifier") != MODEL_ID:
            raise ValueError("transformer metadata names an unexpected model")
        if metadata.get("model", {}).get("revision") != MODEL_REVISION:
            raise ValueError("transformer metadata names an unexpected revision")
        if dimensions is not None and metadata.get("extraction", {}).get("dimensions") != dimensions:
            raise ValueError("transformer metadata dimensionality does not match")
        expected = metadata.get("cache", {}).get("sha256")
        if not expected:
            raise ValueError("transformer metadata does not record the cache SHA-256")
        actual = _sha256_file(self.cache_path)
        if actual != expected:
            raise ValueError(
                f"transformer cache checksum mismatch: expected {expected}, got {actual}"
            )

    def can_score_word(self, word: str, role: WordRole) -> bool:
        del role
        return normalize_word(word) in self._vectors

    def vector(self, word: str) -> np.ndarray:
        token = normalize_word(word)
        try:
            return self._vectors[token].copy()
        except KeyError as error:
            raise UnscorablePairError(f"{self.name} has no vector for {word!r}") from error

    def similarity(self, word_a: str, word_b: str) -> float:
        return float(np.dot(self.vector(word_a), self.vector(word_b)))

    def coverage_report(
        self,
        appendix_a: Path = DEFAULT_APPENDIX_A,
        appendix_b: Path = DEFAULT_APPENDIX_B,
    ) -> TransformerCoverageReport:
        return transformer_coverage_report(self.cache_path, appendix_a, appendix_b)


class BareTransformerSpace(TransformerEmbeddingSpace):
    """Primary Space 4 representation for isolated experimental words."""

    def __init__(self, cache_path: Path = DEFAULT_CACHE, **kwargs: object) -> None:
        super().__init__("bare", cache_path, **kwargs)


class CarrierTransformerSpace(TransformerEmbeddingSpace):
    """Prespecified neutral-carrier robustness representation."""

    def __init__(self, cache_path: Path = DEFAULT_CACHE, **kwargs: object) -> None:
        super().__init__("carrier", cache_path, **kwargs)


def _source_words(
    appendix_a: Path, appendix_b: Path
) -> tuple[list[dict[str, str]], list[str]]:
    from tools.cache_transformer_embeddings import load_source_rows

    rows = load_source_rows(appendix_a, appendix_b)
    studied = [row for row in rows if row["row_type"] == "studied_word"]
    lures = [row["source_word"] for row in rows if row["row_type"] == "critical_lure"]
    return studied, lures


def _variant_coverage(
    available: set[str], vocabulary: tuple[str, ...], studied: list[dict[str, str]], lures: list[str]
) -> TransformerVariantCoverage:
    failures = tuple(word for word in vocabulary if word not in available)
    represented_rows = sum(normalize_word(row["source_word"]) in available for row in studied)
    represented_lures = sum(normalize_word(word) in available for word in lures)
    represented_pairs = sum(
        normalize_word(row["source_word"]) in available
        and normalize_word(row["list"]) in available
        for row in studied
    )
    return TransformerVariantCoverage(
        total_vocabulary_words=len(vocabulary),
        represented_words=len(available),
        failures=failures,
        study_rows=len(studied),
        represented_study_rows=represented_rows,
        critical_lures=len(lures),
        represented_critical_lures=represented_lures,
        drm_pairs=len(studied),
        represented_drm_pairs=represented_pairs,
    )


def transformer_coverage_report(
    cache_path: Path = DEFAULT_CACHE,
    appendix_a: Path = DEFAULT_APPENDIX_A,
    appendix_b: Path = DEFAULT_APPENDIX_B,
) -> TransformerCoverageReport:
    with np.load(cache_path, allow_pickle=False) as cache:
        vocabulary = tuple(str(value) for value in cache["vocabulary"])
        bare = {str(value) for value in cache["bare_tokens"]}
        carrier = {str(value) for value in cache["carrier_tokens"]}
    studied, lures = _source_words(appendix_a, appendix_b)
    return TransformerCoverageReport(
        space_name="distilbert_bare_and_carrier",
        bare=_variant_coverage(bare, vocabulary, studied, lures),
        carrier=_variant_coverage(carrier, vocabulary, studied, lures),
    )


def compare_transformer_variants(
    cache_path: Path = DEFAULT_CACHE,
    appendix_a: Path = DEFAULT_APPENDIX_A,
    appendix_b: Path = DEFAULT_APPENDIX_B,
    *,
    dimensions: int | None = DIMENSIONS,
    verify_metadata: bool = True,
) -> TransformerAgreementReport:
    bare = BareTransformerSpace(
        cache_path, dimensions=dimensions, verify_metadata=verify_metadata
    )
    carrier = CarrierTransformerSpace(
        cache_path, dimensions=dimensions, verify_metadata=verify_metadata
    )
    both = sorted(set(bare._vectors) & set(carrier._vectors))
    if not both:
        raise SimilarityError("no vocabulary items are represented in both variants")
    within = np.asarray([np.dot(bare._vectors[word], carrier._vectors[word]) for word in both])
    studied, _ = _source_words(appendix_a, appendix_b)
    pairs = [
        (row["source_word"], row["list"])
        for row in studied
        if bare.can_score(row["source_word"], row["list"])
        and carrier.can_score(row["source_word"], row["list"])
    ]
    bare_scores = np.asarray([bare.similarity(a, b) for a, b in pairs])
    carrier_scores = np.asarray([carrier.similarity(a, b) for a, b in pairs])
    if len(pairs) < 2 or np.std(bare_scores) == 0 or np.std(carrier_scores) == 0:
        correlation = float("nan")
    else:
        correlation = float(np.corrcoef(bare_scores, carrier_scores)[0, 1])
    return TransformerAgreementReport(
        vocabulary_items_in_both=len(both),
        drm_pairs_in_both=len(pairs),
        within_word_cosine_mean=float(np.mean(within)),
        within_word_cosine_median=float(np.median(within)),
        within_word_cosine_sd=float(np.std(within, ddof=0)),
        within_word_cosine_min=float(np.min(within)),
        within_word_cosine_max=float(np.max(within)),
        drm_pairwise_similarity_correlation=correlation,
    )


TransformerSpace = BareTransformerSpace
