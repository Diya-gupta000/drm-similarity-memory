"""Cosine similarity in Günther et al.'s pretrained 300d TASA LSA space."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from similarity.common import (
    ROOT,
    SimilaritySpace,
    UnscorablePairError,
    WordRole,
    normalize_word,
)


DEFAULT_LSA_CACHE = ROOT / "data/lsa/required_vectors.npz"


class TasaLSASpace(SimilaritySpace):
    """Actual pretrained TASA LSA vectors, not an LSA-family stand-in."""

    name = "tasa_lsa_300d"

    def __init__(self, cache_path: Path = DEFAULT_LSA_CACHE) -> None:
        self.cache_path = Path(cache_path)
        with np.load(self.cache_path, allow_pickle=False) as cache:
            tokens = cache["tokens"]
            vectors = cache["vectors"].astype(np.float64)
        if vectors.ndim != 2 or len(tokens) != len(vectors):
            raise ValueError(f"invalid TASA LSA cache: {self.cache_path}")
        norms = np.linalg.norm(vectors, axis=1)
        if not np.isfinite(vectors).all() or np.any(norms == 0):
            raise ValueError("TASA LSA vectors must be finite and nonzero")
        self._vectors = {
            str(token): vector / norm
            for token, vector, norm in zip(tokens, vectors, norms)
        }

    def can_score_word(self, word: str, role: WordRole) -> bool:
        del role
        return normalize_word(word) in self._vectors

    def similarity(self, word_a: str, word_b: str) -> float:
        token_a, token_b = normalize_word(word_a), normalize_word(word_b)
        try:
            return float(np.dot(self._vectors[token_a], self._vectors[token_b]))
        except KeyError as error:
            missing = token_a if token_a not in self._vectors else token_b
            raise UnscorablePairError(f"TASA LSA has no vector for {missing!r}") from error


LSASpace = TasaLSASpace
