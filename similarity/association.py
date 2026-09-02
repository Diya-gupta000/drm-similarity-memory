"""Backward associative strength from the acquired USF norms.

The call ``similarity(word_a, word_b)`` returns the USF forward strength of the
directional ``word_a -> word_b`` pair. For DRM, callers use
``similarity(studied_word, critical_lure)``; that direction is backward
associative strength (BAS) for the list. A
missing target among an otherwise normed cue's responses is a measured zero;
an unnormed studied-word cue is unscoreable and is never silently imputed.
"""

from __future__ import annotations

import csv
from pathlib import Path

from similarity.common import (
    ROOT,
    SimilaritySpace,
    UnscorablePairError,
    WordRole,
    normalize_word,
)


DEFAULT_BAS_CACHE = ROOT / "data/bas/required_associations.csv"


class USFBASSpace(SimilaritySpace):
    """Directional BAS representation backed by a DRM-only USF cache."""

    name = "usf_bas"

    def __init__(self, cache_path: Path = DEFAULT_BAS_CACHE) -> None:
        self.cache_path = Path(cache_path)
        self._scores: dict[tuple[str, str], float] = {}
        self._studied_vocabulary: set[str] = set()
        self._lure_vocabulary: set[str] = set()
        with self.cache_path.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        required = {"critical_lure", "studied_word", "status", "similarity"}
        if not rows or not required.issubset(rows[0]):
            raise ValueError(f"invalid BAS cache: {self.cache_path}")
        for row in rows:
            lure = normalize_word(row["critical_lure"])
            studied = normalize_word(row["studied_word"])
            if row["status"] != "unavailable_cue":
                score = float(row["similarity"])
                if not 0.0 <= score <= 1.0:
                    raise ValueError("BAS cache scores must be between zero and one")
                self._scores[(studied, lure)] = score
                self._studied_vocabulary.add(studied)
            self._lure_vocabulary.add(lure)

    def can_score_word(self, word: str, role: WordRole) -> bool:
        normalized = normalize_word(word)
        vocabulary = (
            self._lure_vocabulary if role == "critical_lure" else self._studied_vocabulary
        )
        return normalized in vocabulary

    def can_score(self, word_a: str, word_b: str) -> bool:
        return (normalize_word(word_a), normalize_word(word_b)) in self._scores

    def similarity(self, word_a: str, word_b: str) -> float:
        key = (normalize_word(word_a), normalize_word(word_b))
        try:
            return self._scores[key]
        except KeyError as error:
            raise UnscorablePairError(
                f"USF BAS cannot score cue {word_a!r} -> response {word_b!r}"
            ) from error


BASSpace = USFBASSpace
