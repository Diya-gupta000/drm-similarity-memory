"""Shared interface and DRM coverage reporting for similarity spaces."""

from __future__ import annotations

import csv
import math
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
DEFAULT_APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"
WordRole = Literal["critical_lure", "studied_word"]


class SimilarityError(ValueError):
    """Base error raised by similarity representations."""


class UnscorablePairError(SimilarityError):
    """Raised when a representation cannot score a requested word pair."""


def normalize_word(value: str) -> str:
    """Normalize DRM and resource terms without stemming or substitutions."""
    if not isinstance(value, str):
        raise TypeError("words must be strings")
    normalized = " ".join(value.strip().casefold().split())
    if not normalized:
        raise ValueError("words must not be blank")
    return normalized


@dataclass(frozen=True)
class UnscoredStudyWord:
    """One DRM studied-word row unavailable to a representation."""

    list_name: str
    position: int
    word: str
    critical_lure: str


@dataclass(frozen=True)
class CoverageReport:
    """Coverage of the canonical 55-list DRM vocabulary for one space."""

    space_name: str
    studied_word_rows: int
    scored_studied_word_rows: int
    critical_lures: int
    scored_critical_lures: int
    unscored_study_words: tuple[UnscoredStudyWord, ...]
    unscored_critical_lures: tuple[str, ...]

    @property
    def unscored_pair_count(self) -> int:
        return len(self.unscored_study_words)

    @property
    def complete(self) -> bool:
        return not self.unscored_study_words and not self.unscored_critical_lures

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["unscored_pair_count"] = self.unscored_pair_count
        result["complete"] = self.complete
        return result


def _load_drm_rows(
    appendix_a: Path = DEFAULT_APPENDIX_A,
    appendix_b: Path = DEFAULT_APPENDIX_B,
) -> tuple[list[dict[str, str]], dict[str, str]]:
    """Load and cross-check the immutable canonical DRM vocabulary."""
    with appendix_a.open(encoding="utf-8-sig", newline="") as stream:
        studied = list(csv.DictReader(stream))
    with appendix_b.open(encoding="utf-8-sig", newline="") as stream:
        lures = list(csv.DictReader(stream))

    required_a = {"list", "position", "word"}
    if len(studied) != 825 or not studied or not required_a.issubset(studied[0]):
        raise SimilarityError("Appendix A must contain the canonical 825 study rows")
    if len(lures) != 55 or not lures or "critical_item" not in lures[0]:
        raise SimilarityError("Appendix B must contain the canonical 55 critical lures")

    lure_by_key = {
        normalize_word(row["critical_item"]): row["critical_item"].strip()
        for row in lures
    }
    if len(lure_by_key) != 55:
        raise SimilarityError("Appendix B critical lures must be unique")
    if {normalize_word(row["list"]) for row in studied} != set(lure_by_key):
        raise SimilarityError("Appendix A lists and Appendix B lures do not match")
    return studied, lure_by_key


class SimilaritySpace(ABC):
    """Common interface for independently callable similarity representations.

    The call order is ``similarity(word_a, word_b)``. Directional spaces
    interpret that as ``word_a -> word_b``; symmetric spaces are unaffected by
    argument order. For DRM BAS, callers therefore pass the studied word first
    and its critical lure second.
    """

    name: str

    @abstractmethod
    def similarity(self, word_a: str, word_b: str) -> float:
        """Return one finite similarity score for ``word_a`` and ``word_b``."""

    @abstractmethod
    def can_score_word(self, word: str, role: WordRole) -> bool:
        """Return whether a word is available in the resource for this role."""

    def can_score(self, word_a: str, word_b: str) -> bool:
        """Return whether the canonical studied-word/lure pair is scoreable."""
        return self.can_score_word(word_a, "studied_word") and self.can_score_word(
            word_b, "critical_lure"
        )

    def checked_score(self, word_a: str, word_b: str) -> float:
        value = float(self.similarity(word_a, word_b))
        if not math.isfinite(value):
            raise SimilarityError(f"{self.name} returned a non-finite similarity")
        return value

    def coverage_report(
        self,
        appendix_a: Path = DEFAULT_APPENDIX_A,
        appendix_b: Path = DEFAULT_APPENDIX_B,
    ) -> CoverageReport:
        """Report unscoreable words in the canonical 55-list DRM vocabulary."""
        studied, lure_by_key = _load_drm_rows(appendix_a, appendix_b)
        unscored_study: list[UnscoredStudyWord] = []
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
        return CoverageReport(
            space_name=self.name,
            studied_word_rows=len(studied),
            scored_studied_word_rows=len(studied) - len(unscored_study),
            critical_lures=len(lure_values),
            scored_critical_lures=len(lure_values) - len(unscored_lures),
            unscored_study_words=tuple(unscored_study),
            unscored_critical_lures=unscored_lures,
        )
