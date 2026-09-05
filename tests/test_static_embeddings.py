"""Contract, cosine, lookup, cache, and coverage tests for GloVe Space 3."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from similarity import GloVeSpace, SimilaritySpace, UnscorablePairError
from tools.cache_embeddings import load_source_rows


ROOT = Path(__file__).parents[1]


def write_cache(path: Path, vectors: dict[str, list[float]]) -> Path:
    tokens = list(vectors)
    matrix = np.asarray([vectors[token] for token in tokens], dtype=np.float32)
    np.savez_compressed(path, tokens=np.asarray(tokens), vectors=matrix)
    return path


class StaticEmbeddingSpaceTests(unittest.TestCase):
    def make_space(self, directory: Path) -> GloVeSpace:
        cache = write_cache(
            directory / "tiny.npz",
            {
                "alpha": [3.0, 4.0, 0.0],
                "beta": [4.0, 3.0, 0.0],
                "navy": [0.0, 0.0, 2.0],
            },
        )
        return GloVeSpace(cache, dimensions=3)

    def test_interface_identical_word_expected_cosine_and_symmetry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            space = self.make_space(Path(temporary))
            self.assertIsInstance(space, SimilaritySpace)
            self.assertAlmostEqual(space.similarity("alpha", "alpha"), 1.0, places=12)
            self.assertAlmostEqual(space.similarity("alpha", "beta"), 0.96, places=12)
            self.assertAlmostEqual(
                space.similarity("alpha", "beta"),
                space.similarity("beta", "alpha"),
                places=12,
            )

    def test_missing_token_behavior_and_normalization_categories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            space = self.make_space(Path(temporary))
            self.assertEqual(space.match_type("navy"), "exact")
            self.assertEqual(space.match_type("Navy"), "normalized")
            self.assertEqual(space.match_type(" navy "), "unavailable")
            self.assertEqual(space.similarity("Navy", "navy"), 1.0)
            with self.assertRaisesRegex(UnscorablePairError, "no vector"):
                space.similarity("missing", "navy")

    def test_zero_norm_vector_is_rejected_explicitly(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = write_cache(
                Path(temporary) / "zero.npz", {"zero": [0.0, 0.0, 0.0]}
            )
            with self.assertRaisesRegex(ValueError, "nonzero norms"):
                GloVeSpace(cache, dimensions=3)

    def test_altered_cache_is_rejected_by_recorded_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            cache = write_cache(directory / "tiny.npz", {"word": [1.0, 0.0, 0.0]})
            metadata = directory / "metadata.json"
            metadata.write_text(
                json.dumps(
                    {
                        "model": "glove.6B.300d",
                        "dimensions": 3,
                        "cache": {
                            "sha256": hashlib.sha256(cache.read_bytes()).hexdigest()
                        },
                    }
                ),
                encoding="utf-8",
            )
            GloVeSpace(cache, dimensions=3, metadata_path=metadata)
            with cache.open("ab") as stream:
                stream.write(b"altered")
            with self.assertRaisesRegex(ValueError, "cache checksum mismatch"):
                GloVeSpace(cache, dimensions=3, metadata_path=metadata)

    def test_repeated_calls_are_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            space = self.make_space(Path(temporary))
            scores = [space.similarity("alpha", "beta") for _ in range(5)]
            self.assertEqual(scores, [scores[0]] * 5)

    def test_canonical_coverage_accounting_and_appendix_compatibility(self) -> None:
        report = GloVeSpace().coverage_report(
            ROOT / "data/v1.0/appendix_a.csv",
            ROOT / "data/v1.0/appendix_b.csv",
        )
        self.assertEqual(report.total_tokens, 880)
        self.assertEqual(report.unique_tokens, 779)
        self.assertEqual(
            (report.exact_matches, report.normalized_matches, report.unavailable_tokens),
            (859, 17, 4),
        )
        self.assertEqual(
            (
                report.unique_exact_matches,
                report.unique_normalized_matches,
                report.unique_unavailable_tokens,
            ),
            (760, 16, 3),
        )
        self.assertEqual(
            (
                report.studied_word_exact_matches,
                report.studied_word_normalized_matches,
                report.studied_word_unavailable,
            ),
            (804, 17, 4),
        )
        self.assertEqual(
            (
                report.critical_lure_exact_matches,
                report.critical_lure_normalized_matches,
                report.critical_lure_unavailable,
            ),
            (55, 0, 0),
        )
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
        self.assertEqual(report.scored_studied_word_rows, 821)
        self.assertEqual(report.scored_critical_lures, 55)

    def test_outcome_changes_cannot_change_vocabulary_or_coverage(self) -> None:
        appendix_a = ROOT / "data/v1.0/appendix_a.csv"
        appendix_b = ROOT / "data/v1.0/appendix_b.csv"
        with tempfile.TemporaryDirectory() as temporary:
            changed_b = Path(temporary) / "appendix_b_changed_outcomes.csv"
            data_b = pd.read_csv(appendix_b, dtype=str, keep_default_na=False)
            data_b["false_recall"] = "changed-but-unused"
            data_b["false_recognition"] = "also-unused"
            data_b.to_csv(changed_b, index=False)

            original_rows = load_source_rows(appendix_a, appendix_b)
            changed_rows = load_source_rows(appendix_a, changed_b)
            self.assertEqual(changed_rows, original_rows)
            self.assertTrue(
                all(
                    set(row)
                    == {"row_type", "list", "position", "source_token"}
                    for row in changed_rows
                )
            )
            space = GloVeSpace()
            self.assertEqual(
                space.coverage_report(appendix_a, changed_b),
                space.coverage_report(appendix_a, appendix_b),
            )


if __name__ == "__main__":
    unittest.main()
