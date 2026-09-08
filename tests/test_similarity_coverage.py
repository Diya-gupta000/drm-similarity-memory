"""Focused tests for the reproducible similarity-space coverage audit."""

import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

from tools.audit_similarity_coverage import (
    audit_bas,
    audit_phonemes,
    audit_transformer_space,
    audit_vector_space,
    build_canonical_vocabulary,
    build_missing_rows,
    normalize_word,
)


ROOT = Path(__file__).parents[1]
APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"
EXPECTED_V1_HASHES = {
    "appendix_a.csv": "baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1",
    "appendix_b.csv": "24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36",
}


class SimilarityCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.vocabulary = build_canonical_vocabulary(APPENDIX_A, APPENDIX_B)
        cls.bas = audit_bas(cls.vocabulary, ROOT / "data/bas/required_associations.csv")
        cls.lsa = audit_vector_space(
            cls.vocabulary,
            ROOT / "data/lsa/coverage.csv",
            ROOT / "data/lsa/metadata.json",
            "space",
        )
        cls.static = audit_vector_space(
            cls.vocabulary,
            ROOT / "data/embeddings/coverage.csv",
            ROOT / "data/embeddings/metadata.json",
            "model",
        )
        cls.transformer = audit_transformer_space(
            cls.vocabulary,
            ROOT / "data/transformer/required_vectors.npz",
            ROOT / "data/transformer/metadata.json",
            APPENDIX_A,
            APPENDIX_B,
        )
        cls.phonological = audit_phonemes(cls.vocabulary, ROOT / "data/phonemes.csv")

    def test_canonical_vocabulary_counts_and_order_independence(self) -> None:
        self.assertEqual(len(self.vocabulary.studied_rows), 825)
        self.assertEqual(len(self.vocabulary.studied_words), 743)
        self.assertEqual(len(self.vocabulary.lure_words), 55)
        self.assertEqual(len(self.vocabulary.all_words), 779)
        with tempfile.TemporaryDirectory() as temporary:
            reversed_a = Path(temporary) / "appendix_a.csv"
            with APPENDIX_A.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.reader(stream))
            with reversed_a.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream, lineterminator="\n").writerows(
                    [rows[0], *reversed(rows[1:])]
                )
            rebuilt = build_canonical_vocabulary(reversed_a, APPENDIX_B)
            self.assertEqual(rebuilt.all_words, self.vocabulary.all_words)

    def test_bas_is_directional_and_missing_cues_are_not_zeros(self) -> None:
        self.assertEqual(self.bas["required_pairs"], 825)
        self.assertEqual(self.bas["covered_pairs"], 723)
        self.assertEqual(len(self.bas["missing_pairs"]), 102)
        self.assertEqual(len(self.bas["missing_words"]), 101)
        directed = self.bas["directed_pairs"]
        self.assertIn((normalize_word("fear"), normalize_word("Anger")), directed)
        self.assertNotIn((normalize_word("ire"), normalize_word("Anger")), directed)
        self.assertNotIn((normalize_word("Anger"), normalize_word("mad")), directed)

    def test_vector_space_counts_agree_with_missing_items(self) -> None:
        for result in (self.lsa, self.static):
            self.assertEqual(result["required_words"], 779)
            self.assertEqual(result["covered_words"], 776)
            self.assertEqual(len(result["missing_words"]), 3)
            self.assertEqual(result["required_pairs"], 825)
            self.assertEqual(result["covered_pairs"], 821)
            self.assertEqual(len(result["missing_pair_rows"]), 4)
            self.assertEqual(
                result["missing_words"],
                {"air force", "new york", "united states"},
            )

    def test_missing_output_has_no_duplicate_rows(self) -> None:
        rows = build_missing_rows(
            self.vocabulary,
            {
                "bas_usf": self.bas,
                "lsa_tasa": self.lsa,
                "static_glove": self.static,
                "transformer": self.transformer,
                "phonological_cmudict": self.phonological,
            },
        )
        keys = [tuple(row.items()) for row in rows]
        self.assertEqual(len(keys), len(set(keys)))
        missing_words = [
            (row["space"], row["word"])
            for row in rows
            if row["item_kind"] == "unique_word"
        ]
        self.assertEqual(len(missing_words), len(set(missing_words)))
        self.assertEqual(len(missing_words), 111)

    def test_transformer_space_has_complete_two_variant_coverage(self) -> None:
        self.assertEqual(self.transformer["required_words"], 779)
        self.assertEqual(self.transformer["covered_words"], 779)
        self.assertEqual(self.transformer["required_pairs"], 825)
        self.assertEqual(self.transformer["covered_pairs"], 825)
        self.assertFalse(self.transformer["missing_words"])
        self.assertFalse(self.transformer["missing_pair_rows"])
        for variant in (self.transformer["bare"], self.transformer["carrier"]):
            self.assertEqual(variant.represented_study_rows, 825)
            self.assertEqual(variant.represented_critical_lures, 55)
            self.assertEqual(variant.represented_drm_pairs, 825)
            self.assertFalse(variant.failures)

    def test_coverage_proportions_are_bounded(self) -> None:
        for covered, required in (
            (self.bas["covered_pairs"], self.bas["required_pairs"]),
            (self.lsa["covered_words"], self.lsa["required_words"]),
            (self.lsa["covered_pairs"], self.lsa["required_pairs"]),
            (self.static["covered_words"], self.static["required_words"]),
            (self.static["covered_pairs"], self.static["required_pairs"]),
        ):
            self.assertGreaterEqual(covered / required, 0)
            self.assertLessEqual(covered / required, 1)

    def test_phoneme_coverage_uses_canonical_vocabulary(self) -> None:
        self.assertEqual(self.phonological["required_words"], 779)
        self.assertEqual(self.phonological["covered_words"], 775)
        self.assertEqual(
            self.phonological["missing_words"],
            {"air force", "new york", "springy", "united states"},
        )
        self.assertEqual(len(self.phonological["multiple_words"]), 74)

    def test_frozen_v1_files_retain_release_hashes(self) -> None:
        for filename, expected in EXPECTED_V1_HASHES.items():
            actual = hashlib.sha256((ROOT / "data/v1.0" / filename).read_bytes()).hexdigest()
            self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
