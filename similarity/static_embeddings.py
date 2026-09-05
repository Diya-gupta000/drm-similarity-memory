"""Cosine similarity in the pretrained GloVe 6B 300d static space.

Each token has one fixed, context-independent vector. Lookup preserves the
source-token distinction recorded by the cache pipeline: an exact lookup is
attempted first, followed only by Unicode case-folding. Missing tokens are
unscoreable; vectors are never synthesized or imputed.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd

from similarity.common import (
    DEFAULT_APPENDIX_A,
    DEFAULT_APPENDIX_B,
    ROOT,
    CoverageReport,
    SimilarityError,
    SimilaritySpace,
    UnscoredStudyWord,
    UnscorablePairError,
    WordRole,
    normalize_word,
)


DEFAULT_GLOVE_CACHE = ROOT / "data/embeddings/required_vectors.npz"
DEFAULT_GLOVE_METADATA = ROOT / "data/embeddings/metadata.json"
GLOVE_DIMENSIONS = 300
MatchType = Literal["exact", "normalized", "unavailable"]
EXPECTED_STUDIED_ROWS = 825
EXPECTED_LURE_ROWS = 55


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_glove_token_rows(
    appendix_a: Path, appendix_b: Path
) -> tuple[list[dict[str, str]], dict[str, str]]:
    """Load only identifier and token fields needed for GloVe coverage."""
    try:
        studied_frame = pd.read_csv(
            appendix_a,
            usecols=["list", "position", "word"],
            dtype=str,
            keep_default_na=False,
        )
        lure_frame = pd.read_csv(
            appendix_b,
            usecols=["critical_item"],
            dtype=str,
            keep_default_na=False,
        )
    except (OSError, ValueError) as error:
        raise SimilarityError("could not load canonical GloVe token fields") from error

    studied = studied_frame.to_dict("records")
    lure_values = lure_frame["critical_item"].tolist()
    if len(studied) != EXPECTED_STUDIED_ROWS:
        raise SimilarityError("Appendix A must contain the canonical 825 study rows")
    if len(lure_values) != EXPECTED_LURE_ROWS:
        raise SimilarityError("Appendix B must contain the canonical 55 critical lures")
    lure_by_key = {
        normalize_word(lure): lure.strip()
        for lure in lure_values
    }
    if len(lure_by_key) != EXPECTED_LURE_ROWS:
        raise SimilarityError("Appendix B critical lures must be unique")
    if {normalize_word(row["list"]) for row in studied} != set(lure_by_key):
        raise SimilarityError("Appendix A lists and Appendix B lures do not match")
    return studied, lure_by_key


@dataclass(frozen=True)
class StaticEmbeddingCoverageReport(CoverageReport):
    """Common DRM coverage plus exact/normalized static-token accounting."""

    total_tokens: int
    unique_tokens: int
    exact_matches: int
    normalized_matches: int
    unavailable_tokens: int
    unique_exact_matches: int
    unique_normalized_matches: int
    unique_unavailable_tokens: int
    studied_word_exact_matches: int
    studied_word_normalized_matches: int
    studied_word_unavailable: int
    critical_lure_exact_matches: int
    critical_lure_normalized_matches: int
    critical_lure_unavailable: int


class GloveSpace(SimilaritySpace):
    """Primary static representation backed by a verified DRM-only cache."""

    name = "glove_6b_300d"

    def __init__(
        self,
        cache_path: Path = DEFAULT_GLOVE_CACHE,
        *,
        dimensions: int | None = GLOVE_DIMENSIONS,
        metadata_path: Path | None = None,
    ) -> None:
        self.cache_path = Path(cache_path)
        if metadata_path is None and self.cache_path == DEFAULT_GLOVE_CACHE:
            metadata_path = DEFAULT_GLOVE_METADATA
        if metadata_path is not None:
            self._verify_metadata(Path(metadata_path), dimensions)

        with np.load(self.cache_path, allow_pickle=False) as cache:
            tokens = cache["tokens"]
            vectors = cache["vectors"].astype(np.float64)
        if vectors.ndim != 2 or len(tokens) != len(vectors):
            raise ValueError(f"invalid GloVe cache: {self.cache_path}")
        if dimensions is not None and vectors.shape[1] != dimensions:
            raise ValueError(
                f"GloVe vectors must have {dimensions} dimensions; "
                f"found {vectors.shape[1]}"
            )
        token_values = [str(token) for token in tokens]
        if len(set(token_values)) != len(token_values):
            raise ValueError("GloVe cache tokens must be unique")
        norms = np.linalg.norm(vectors, axis=1)
        if not np.isfinite(vectors).all():
            raise ValueError("GloVe vectors must contain only finite values")
        if np.any(norms == 0):
            raise ValueError("GloVe vectors must have nonzero norms")
        self._vectors = {
            token: vector / norm
            for token, vector, norm in zip(token_values, vectors, norms)
        }

    def _verify_metadata(self, metadata_path: Path, dimensions: int | None) -> None:
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"invalid GloVe metadata: {metadata_path}") from error
        if metadata.get("model") != "glove.6B.300d":
            raise ValueError("GloVe metadata names an unexpected model")
        if dimensions is not None and metadata.get("dimensions") != dimensions:
            raise ValueError("GloVe metadata dimensionality does not match")
        expected = metadata.get("cache", {}).get("sha256")
        if not expected:
            raise ValueError("GloVe metadata does not record the cache SHA-256")
        actual = _sha256_file(self.cache_path)
        if actual != expected:
            raise ValueError(
                f"GloVe cache checksum mismatch: expected {expected}, got {actual}"
            )

    @staticmethod
    def _validate_word(word: str) -> str:
        if not isinstance(word, str):
            raise TypeError("words must be strings")
        if not word.strip():
            raise ValueError("words must not be blank")
        return word

    def _lookup(self, word: str) -> tuple[str | None, MatchType]:
        source = self._validate_word(word)
        if source in self._vectors:
            return source, "exact"
        normalized = source.casefold()
        if normalized in self._vectors:
            return normalized, "normalized"
        return None, "unavailable"

    def match_type(self, word: str) -> MatchType:
        """Classify lookup without conflating exact and normalized matches."""
        return self._lookup(word)[1]

    def can_score_word(self, word: str, role: WordRole) -> bool:
        del role
        return self._lookup(word)[0] is not None

    def similarity(self, word_a: str, word_b: str) -> float:
        token_a, _ = self._lookup(word_a)
        token_b, _ = self._lookup(word_b)
        if token_a is None or token_b is None:
            missing = word_a if token_a is None else word_b
            raise UnscorablePairError(f"GloVe 6B 300d has no vector for {missing!r}")
        return float(np.dot(self._vectors[token_a], self._vectors[token_b]))

    def coverage_report(
        self,
        appendix_a: Path = DEFAULT_APPENDIX_A,
        appendix_b: Path = DEFAULT_APPENDIX_B,
    ) -> StaticEmbeddingCoverageReport:
        """Audit canonical rows, preserving exact and normalized categories."""
        studied, lure_by_key = _load_glove_token_rows(appendix_a, appendix_b)
        unscored_study = []
        for row in studied:
            lure = lure_by_key[normalize_word(row["list"])]
            if not self.can_score(row["word"], lure):
                unscored_study.append(
                    UnscoredStudyWord(
                        list_name=row["list"].strip(),
                        position=int(row["position"]),
                        word=row["word"].strip(),
                        critical_lure=lure,
                    )
                )
        lure_values = tuple(lure_by_key.values())
        unscored_lures = tuple(
            lure
            for lure in lure_values
            if not self.can_score_word(lure, "critical_lure")
        )
        rows = [
            ("studied_word", row["word"], self.match_type(row["word"]))
            for row in studied
        ]
        rows.extend(
            ("critical_lure", lure, self.match_type(lure))
            for lure in lure_by_key.values()
        )
        row_counts = Counter(status for _, _, status in rows)
        role_counts = {
            role: Counter(status for row_role, _, status in rows if row_role == role)
            for role in ("studied_word", "critical_lure")
        }
        status_by_source = {source: status for _, source, status in rows}
        unique_counts = Counter(status_by_source.values())
        return StaticEmbeddingCoverageReport(
            space_name=self.name,
            studied_word_rows=len(studied),
            scored_studied_word_rows=len(studied) - len(unscored_study),
            critical_lures=len(lure_values),
            scored_critical_lures=len(lure_values) - len(unscored_lures),
            unscored_study_words=tuple(unscored_study),
            unscored_critical_lures=unscored_lures,
            total_tokens=len(rows),
            unique_tokens=len(status_by_source),
            exact_matches=row_counts["exact"],
            normalized_matches=row_counts["normalized"],
            unavailable_tokens=row_counts["unavailable"],
            unique_exact_matches=unique_counts["exact"],
            unique_normalized_matches=unique_counts["normalized"],
            unique_unavailable_tokens=unique_counts["unavailable"],
            studied_word_exact_matches=role_counts["studied_word"]["exact"],
            studied_word_normalized_matches=role_counts["studied_word"]["normalized"],
            studied_word_unavailable=role_counts["studied_word"]["unavailable"],
            critical_lure_exact_matches=role_counts["critical_lure"]["exact"],
            critical_lure_normalized_matches=role_counts["critical_lure"]["normalized"],
            critical_lure_unavailable=role_counts["critical_lure"]["unavailable"],
        )


GloVeSpace = GloveSpace
StaticEmbeddingSpace = GloveSpace
