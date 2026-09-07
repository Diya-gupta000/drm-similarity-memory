"""Space 5: normalized phoneme edit-distance similarity.

Words use the stress-stripped primary ARPAbet transcription in
``data/phonemes.csv``. Missing transcriptions are never guessed or imputed.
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


DEFAULT_PHONEMES = ROOT / "data/phonemes.csv"


def phoneme_edit_distance(left: tuple[str, ...], right: tuple[str, ...]) -> int:
    """Return token-level Levenshtein distance using unit edit costs."""
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row_number, left_phone in enumerate(left, start=1):
        current = [row_number]
        for column_number, right_phone in enumerate(right, start=1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[column_number] + 1,
                    previous[column_number - 1] + (left_phone != right_phone),
                )
            )
        previous = current
    return previous[-1]


def normalized_phoneme_similarity(
    left: tuple[str, ...], right: tuple[str, ...]
) -> float:
    """Map phoneme edit distance to [0, 1] by the longer sequence length."""
    if not left or not right:
        raise ValueError("phoneme sequences must not be empty")
    return 1.0 - normalized_phoneme_edit_distance(left, right)


def normalized_phoneme_edit_distance(
    left: tuple[str, ...], right: tuple[str, ...]
) -> float:
    """Return token edit distance divided by the longer sequence length."""
    if not left or not right:
        raise ValueError("phoneme sequences must not be empty")
    return phoneme_edit_distance(left, right) / max(len(left), len(right))


class PhonologicalSpace(SimilaritySpace):
    """Symmetric normalized edit similarity over primary ARPAbet forms."""

    name = "phonological_normalized_edit"

    def __init__(self, transcription_path: Path = DEFAULT_PHONEMES) -> None:
        self.transcription_path = Path(transcription_path)
        with self.transcription_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        required = {"word", "phonemes_no_stress", "status"}
        if not rows or not required.issubset(rows[0]):
            raise ValueError("phoneme transcription file has an invalid schema")
        self._forms: dict[str, tuple[str, ...]] = {}
        self._display_words: dict[str, str] = {}
        seen: set[str] = set()
        for row in rows:
            key = normalize_word(row["word"])
            if key in seen:
                raise ValueError(f"duplicate phoneme transcription for {key!r}")
            seen.add(key)
            transcription = row["phonemes_no_stress"].strip()
            if transcription:
                if row["status"] == "missing":
                    raise ValueError(f"missing row {key!r} has a transcription")
                self._forms[key] = tuple(transcription.split())
                self._display_words[key] = row["word"].strip()
            elif row["status"] != "missing":
                raise ValueError(f"scoreable row {key!r} has no transcription")

    def can_score_word(self, word: str, role: WordRole) -> bool:
        del role
        return normalize_word(word) in self._forms

    def phonemes(self, word: str) -> tuple[str, ...]:
        key = normalize_word(word)
        try:
            return self._forms[key]
        except KeyError as error:
            raise UnscorablePairError(
                f"phonological space has no transcription for {key!r}"
            ) from error

    def similarity(self, word_a: str, word_b: str) -> float:
        return normalized_phoneme_similarity(
            self.phonemes(word_a), self.phonemes(word_b)
        )

    def scoreable_words(self) -> tuple[str, ...]:
        """Return the scoreable transcription vocabulary in stable order."""
        return tuple(
            self._display_words[key]
            for key in sorted(self._forms, key=lambda value: value.casefold())
        )

    def nearest_neighbors(
        self, word: str, *, limit: int = 5
    ) -> tuple[tuple[str, float], ...]:
        """Return deterministic nearest neighbors from the transcription file."""
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError("limit must be a positive integer")
        key, query = normalize_word(word), self.phonemes(word)
        candidates = (
            (self._display_words[k], normalized_phoneme_similarity(query, form))
            for k, form in self._forms.items()
            if k != key
        )
        ordered = sorted(candidates, key=lambda item: (-item[1], item[0].casefold()))
        return tuple(ordered[:limit])


PhonemeEditDistanceSpace = PhonologicalSpace
