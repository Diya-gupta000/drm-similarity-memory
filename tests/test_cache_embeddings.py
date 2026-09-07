"""Tests for deterministic required-vector coverage and caching."""

import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

from tools.cache_embeddings import build_cache, normalize_token, read_required_vectors


ROOT = Path(__file__).parents[1]


def vector_line(token: str, dimensions: int = 3) -> str:
    return token + " " + " ".join(str(index / 10) for index in range(dimensions)) + "\n"


class EmbeddingCacheTests(unittest.TestCase):
    def test_normalization_is_casefold_only(self) -> None:
        self.assertEqual(normalize_token("Navy"), "navy")
        self.assertEqual(normalize_token("United States"), "united states")
        self.assertEqual(normalize_token(" rock "), " rock ")

    def test_tiny_model_preserves_rows_and_reports_all_match_types(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            embeddings = directory / "tiny.txt"
            embeddings.write_text(
                vector_line("mad") + vector_line("navy") + vector_line("anger")
            )
            output = directory / "output"
            metadata = build_cache(
                ROOT / "data/verified/appendix_a.csv",
                ROOT / "data/verified/appendix_b.csv",
                embeddings,
                output,
                "fixture command",
                model_name="tiny-fixture",
                dimensions=3,
            )
            self.assertEqual(metadata["coverage"]["row_total"], 880)
            self.assertGreater(metadata["coverage"]["row_exact"], 0)
            self.assertGreater(metadata["coverage"]["row_normalized"], 0)
            self.assertGreater(metadata["coverage"]["row_oov"], 0)
            with (output / "coverage.csv").open(newline="") as stream:
                coverage = list(csv.DictReader(stream))
            self.assertEqual(len(coverage), 880)
            navy = next(
                row for row in coverage
                if row["row_type"] == "studied_word" and row["source_token"] == "Navy"
            )
            self.assertEqual((navy["list"], navy["position"]), ("Army", "1"))
            self.assertEqual((navy["lookup_token"], navy["match_type"]), ("navy", "normalized"))
            with np.load(output / "required_vectors.npz") as cache:
                self.assertEqual(cache["vectors"].shape, (3, 3))
                self.assertTrue(np.isfinite(cache["vectors"]).all())
            self.assertRegex(metadata["cache"]["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(metadata["cache"]["all_norms_nonzero"])
            self.assertRegex(metadata["coverage_file"]["sha256"], r"^[0-9a-f]{64}$")

    def test_invalid_vector_dimension_fails(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "bad.txt"
            path.write_text("word 1 2\n")
            with self.assertRaisesRegex(ValueError, "must have 3 finite"):
                read_required_vectors(path, {"word"}, dimensions=3)

    def test_zero_norm_vector_is_not_cached(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            embeddings = directory / "zero.txt"
            embeddings.write_text("mad 0 0 0\nnavy 0 0 0\nanger 0 0 0\n")
            with self.assertRaisesRegex(ValueError, "nonzero norms"):
                build_cache(
                    ROOT / "data/verified/appendix_a.csv",
                    ROOT / "data/verified/appendix_b.csv",
                    embeddings,
                    directory / "output",
                    "fixture command",
                    model_name="tiny-fixture",
                    dimensions=3,
                )


if __name__ == "__main__":
    unittest.main()
