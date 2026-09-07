"""Tests for Space 5 normalized phoneme edit distance."""

import tempfile
import unittest
from pathlib import Path

from similarity import PhonologicalSpace, SimilaritySpace, UnscorablePairError
from similarity.phonological import (
    normalized_phoneme_edit_distance,
    normalized_phoneme_similarity,
    phoneme_edit_distance,
)
from tools.qc_phonological_space import PROBE_COUNT, render_report, select_probes


ROOT = Path(__file__).parents[1]


class PhonologicalSpaceTests(unittest.TestCase):
    def test_token_edit_distance_and_normalization(self) -> None:
        cat, bat = ("K", "AE", "T"), ("B", "AE", "T")
        self.assertEqual(phoneme_edit_distance(cat, bat), 1)
        self.assertAlmostEqual(normalized_phoneme_edit_distance(cat, bat), 1 / 3)
        self.assertAlmostEqual(normalized_phoneme_similarity(cat, bat), 2 / 3)
        self.assertEqual(normalized_phoneme_similarity(cat, cat), 1.0)

    def test_space_is_symmetric_and_uses_stress_free_primary(self) -> None:
        space = PhonologicalSpace()
        self.assertIsInstance(space, SimilaritySpace)
        self.assertEqual(space.phonemes("ANGER"), ("AE", "NG", "G", "ER"))
        self.assertAlmostEqual(space.similarity("bed", "red"), 2 / 3)
        self.assertEqual(space.similarity("bed", "red"), space.similarity("red", "bed"))

    def test_missing_transcription_is_unscorable(self) -> None:
        space = PhonologicalSpace()
        self.assertFalse(space.can_score_word("springy", "studied_word"))
        with self.assertRaisesRegex(UnscorablePairError, "springy"):
            space.similarity("springy", "spring")

    def test_canonical_coverage(self) -> None:
        report = PhonologicalSpace().coverage_report()
        self.assertEqual(report.scored_studied_word_rows, 820)
        self.assertEqual(report.scored_critical_lures, 55)
        self.assertEqual(report.unscored_pair_count, 5)
        self.assertEqual({row.word for row in report.unscored_study_words},
                         {"United States", "Air Force", "New York", "springy"})

    def test_nearest_neighbors_are_stable_and_exclude_probe(self) -> None:
        space = PhonologicalSpace()
        neighbors = space.nearest_neighbors("cat", limit=3)
        self.assertEqual(len(neighbors), 3)
        self.assertNotIn("cat", {word.casefold() for word, _ in neighbors})
        self.assertEqual(neighbors, space.nearest_neighbors("cat", limit=3))

    def test_qc_probes_are_seeded_unique_scoreable_and_reproducible(self) -> None:
        space = PhonologicalSpace()
        probes = select_probes(space)
        self.assertEqual(len(probes), PROBE_COUNT)
        self.assertEqual(len(set(probes)), PROBE_COUNT)
        self.assertEqual(probes, select_probes(space))
        self.assertTrue(
            all(space.can_score_word(probe, "studied_word") for probe in probes)
        )

    def test_checked_qc_report_is_byte_deterministic_and_has_neighbor_phones(self) -> None:
        space = PhonologicalSpace()
        report = render_report(space)
        self.assertEqual(report, render_report(PhonologicalSpace()))
        self.assertEqual(
            report,
            (ROOT / "data/qc/phonological_neighbors.md").read_text(encoding="utf-8"),
        )
        for probe in select_probes(space):
            for neighbor, _ in space.nearest_neighbors(probe, limit=3):
                transcription = " ".join(space.phonemes(neighbor))
                self.assertIn(f"{neighbor} (`{transcription}`", report)

    def test_invalid_transcription_schema_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "bad.csv"
            path.write_text("word\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid schema"):
                PhonologicalSpace(path)


if __name__ == "__main__":
    unittest.main()
