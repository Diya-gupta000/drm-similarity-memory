"""Contract, score, and canonical coverage tests for BAS and TASA LSA."""

import math
import unittest

from similarity import BASSpace, LSASpace, SimilaritySpace, UnscorablePairError
from similarity.common import normalize_word


class SimilaritySpaceTests(unittest.TestCase):
    def test_normalization_is_conservative(self) -> None:
        self.assertEqual(normalize_word("  United   STATES "), "united states")

    def test_bas_uses_backward_direction_and_normed_cue_zero(self) -> None:
        space = BASSpace()
        self.assertIsInstance(space, SimilaritySpace)
        self.assertEqual(space.similarity("rage", "anger"), 0.541)
        self.assertEqual(space.similarity("happy", "anger"), 0.0)
        with self.assertRaises(UnscorablePairError):
            space.similarity("ire", "anger")

    def test_bas_is_directional(self) -> None:
        space = BASSpace()
        self.assertEqual(space.similarity("bed", "sleep"), 0.638)
        with self.assertRaises(UnscorablePairError):
            space.similarity("sleep", "bed")

    def test_bas_canonical_coverage(self) -> None:
        report = BASSpace().coverage_report()
        self.assertEqual(report.studied_word_rows, 825)
        self.assertEqual(report.scored_studied_word_rows, 723)
        self.assertEqual(report.scored_critical_lures, 55)
        self.assertEqual(report.unscored_pair_count, 102)
        self.assertIn("ire", {row.word.casefold() for row in report.unscored_study_words})

    def test_lsa_cosine_is_symmetric_and_finite(self) -> None:
        space = LSASpace()
        forward = space.similarity("anger", "rage")
        reverse = space.similarity("rage", "anger")
        self.assertTrue(math.isfinite(forward))
        self.assertAlmostEqual(forward, reverse, places=12)
        self.assertAlmostEqual(space.similarity("anger", "anger"), 1.0, places=12)
        with self.assertRaises(UnscorablePairError):
            space.similarity("United States", "army")

    def test_lsa_canonical_coverage(self) -> None:
        report = LSASpace().coverage_report()
        self.assertEqual(report.scored_studied_word_rows, 821)
        self.assertEqual(report.scored_critical_lures, 55)
        self.assertEqual(report.unscored_pair_count, 4)
        missing = {
            (row.list_name, row.position, row.word)
            for row in report.unscored_study_words
        }
        self.assertEqual(
            missing,
            {
                ("Army", 3, "United States"),
                ("Army", 5, "Air Force"),
                ("Citizen", 1, "United States"),
                ("City", 8, "New York"),
            },
        )


if __name__ == "__main__":
    unittest.main()
