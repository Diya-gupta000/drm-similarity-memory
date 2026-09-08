"""Offline contract and scientific-guardrail tests for transformer Space 4."""

import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from similarity import (
    BareTransformerSpace,
    CarrierTransformerSpace,
    SimilaritySpace,
)
from similarity.transformer_embeddings import (
    CARRIER_PREFIX,
    CARRIER_SUFFIX,
    DIMENSIONS,
    MODEL_ID,
    MODEL_REVISION,
    PRIMARY_VARIANT,
    compare_transformer_variants,
)
from tools.cache_transformer_embeddings import (
    TORCH_VERSION,
    TRANSFORMERS_VERSION,
    build_vocabulary,
    load_source_rows,
    mean_pool_subwords,
    target_token_indices,
    variant_input,
    write_cache as write_generated_cache,
)


ROOT = Path(__file__).parents[1]
APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"


def write_cache(path: Path, dimensions: int = 3) -> Path:
    vocabulary = build_vocabulary(load_source_rows(APPENDIX_A, APPENDIX_B))
    bare = np.empty((len(vocabulary), dimensions), dtype=np.float32)
    carrier = np.empty_like(bare)
    for index in range(len(vocabulary)):
        bare[index] = [1.0 + index, 2.0 + (index % 7), 3.0 + (index % 11)][:dimensions]
        carrier[index] = [2.0 + index, 1.0 + (index % 5), 4.0 + (index % 13)][:dimensions]
    np.savez_compressed(
        path,
        vocabulary=np.asarray(vocabulary),
        bare_tokens=np.asarray(vocabulary),
        bare_vectors=bare,
        carrier_tokens=np.asarray(vocabulary),
        carrier_vectors=carrier,
    )
    return path


class TransformerEmbeddingTests(unittest.TestCase):
    def test_vocabulary_is_deterministic_sorted_and_outcome_free(self) -> None:
        rows = load_source_rows(APPENDIX_A, APPENDIX_B)
        self.assertEqual(build_vocabulary(rows), build_vocabulary(reversed(rows)))
        self.assertEqual(len(build_vocabulary(rows)), 779)
        self.assertEqual(set(rows[0]), {"row_type", "list", "position", "source_word"})

    def test_inputs_and_target_offsets_are_exact(self) -> None:
        self.assertEqual(variant_input("sleep", "bare"), ("sleep", (0, 5)))
        self.assertEqual(
            variant_input("sleep", "carrier"),
            ("The word is sleep.", (12, 17)),
        )
        offsets = [(0, 0), (0, 3), (4, 8), (9, 11), (12, 14), (14, 17), (17, 18), (0, 0)]
        special = [1, 0, 0, 0, 0, 0, 0, 1]
        self.assertEqual(target_token_indices(offsets, special, (12, 17)), (4, 5))

    def test_multi_subword_pooling_is_arithmetic_mean(self) -> None:
        hidden = np.asarray([[9, 9], [1, 3], [5, 7], [8, 8]], dtype=np.float32)
        np.testing.assert_array_equal(mean_pool_subwords(hidden, (1, 2)), [3, 5])

    def test_separate_variants_interface_dimension_cosine_and_symmetry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = write_cache(Path(temporary) / "cache.npz")
            bare = BareTransformerSpace(cache, dimensions=3)
            carrier = CarrierTransformerSpace(cache, dimensions=3)
            self.assertIsInstance(bare, SimilaritySpace)
            self.assertEqual(bare.vector("sleep").shape, (3,))
            self.assertAlmostEqual(bare.similarity("sleep", "sleep"), 1.0, places=12)
            self.assertAlmostEqual(
                bare.similarity("sleep", "bed"), bare.similarity("bed", "sleep"), places=12
            )
            self.assertFalse(np.array_equal(bare.vector("sleep"), carrier.vector("sleep")))

    def test_loading_and_scores_are_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = write_cache(Path(temporary) / "cache.npz")
            first = BareTransformerSpace(cache, dimensions=3)
            second = BareTransformerSpace(cache, dimensions=3)
            np.testing.assert_array_equal(first.vector("sleep"), second.vector("sleep"))
            self.assertEqual(first.similarity("sleep", "bed"), second.similarity("sleep", "bed"))

    def test_coverage_and_agreement_statistics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = write_cache(Path(temporary) / "cache.npz")
            report = BareTransformerSpace(cache, dimensions=3).coverage_report()
            self.assertTrue(report.complete)
            for variant in (report.bare, report.carrier):
                self.assertEqual(variant.total_vocabulary_words, 779)
                self.assertEqual(variant.represented_words, 779)
                self.assertEqual(variant.represented_study_rows, 825)
                self.assertEqual(variant.represented_critical_lures, 55)
                self.assertEqual(variant.represented_drm_pairs, 825)
            agreement = compare_transformer_variants(cache, dimensions=3)
            self.assertEqual(agreement.vocabulary_items_in_both, 779)
            self.assertEqual(agreement.drm_pairs_in_both, 825)
            self.assertLessEqual(agreement.within_word_cosine_min, agreement.within_word_cosine_mean)
            self.assertLessEqual(agreement.within_word_cosine_mean, agreement.within_word_cosine_max)
            self.assertTrue(np.isfinite(agreement.drm_pairwise_similarity_correlation))

    def test_checksum_corruption_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            cache = write_cache(directory / "cache.npz")
            metadata = directory / "metadata.json"
            metadata.write_text(json.dumps({
                "model": {"identifier": MODEL_ID, "revision": MODEL_REVISION},
                "extraction": {"dimensions": 3},
                "cache": {"sha256": hashlib.sha256(cache.read_bytes()).hexdigest()},
            }))
            BareTransformerSpace(cache, dimensions=3, metadata_path=metadata)
            with np.load(cache, allow_pickle=False) as loaded:
                altered = {key: loaded[key].copy() for key in loaded.files}
            altered["bare_vectors"][0, 0] += np.float32(0.125)
            np.savez_compressed(cache, **altered)
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                BareTransformerSpace(cache, dimensions=3, metadata_path=metadata)

    def test_outcomes_cannot_change_cache_consumers_or_statistics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            changed_b = directory / "appendix_b.csv"
            data_b = pd.read_csv(APPENDIX_B, dtype=str, keep_default_na=False)
            data_b["false_recall"] = "unused-change"
            data_b["false_recognition"] = "unused-change"
            data_b.to_csv(changed_b, index=False)
            original_rows = load_source_rows(APPENDIX_A, APPENDIX_B)
            changed_rows = load_source_rows(APPENDIX_A, changed_b)
            self.assertEqual(original_rows, changed_rows)
            vocabulary = build_vocabulary(original_rows)
            bare_results = {
                word: np.asarray(
                    [index + 1, index % 7 + 2, index % 11 + 3], dtype=np.float32
                )
                for index, word in enumerate(vocabulary)
            }
            carrier_results = {
                word: np.asarray(
                    [index + 2, index % 5 + 1, index % 13 + 4], dtype=np.float32
                )
                for index, word in enumerate(vocabulary)
            }
            original_dir, changed_dir = directory / "original", directory / "changed"
            for rows, appendix_b, output in (
                (original_rows, APPENDIX_B, original_dir),
                (changed_rows, changed_b, changed_dir),
            ):
                write_generated_cache(
                    rows=rows,
                    bare_results=bare_results,
                    carrier_results=carrier_results,
                    bare_failures={},
                    carrier_failures={},
                    token_counts={"bare": {}, "carrier": {}},
                    output_dir=output,
                    creation_command="fixture",
                    dimensions=3,
                    appendix_a=APPENDIX_A,
                    appendix_b=appendix_b,
                )
            original_cache = original_dir / "required_vectors.npz"
            changed_cache = changed_dir / "required_vectors.npz"
            with np.load(original_cache) as original, np.load(changed_cache) as changed:
                self.assertEqual(set(original.files), set(changed.files))
                for key in original.files:
                    np.testing.assert_array_equal(original[key], changed[key])
            space = BareTransformerSpace(original_cache, dimensions=3)
            changed_space = BareTransformerSpace(changed_cache, dimensions=3)
            self.assertEqual(
                space.coverage_report(APPENDIX_A, APPENDIX_B),
                changed_space.coverage_report(APPENDIX_A, changed_b),
            )
            self.assertEqual(
                compare_transformer_variants(
                    original_cache, APPENDIX_A, APPENDIX_B, dimensions=3
                ),
                compare_transformer_variants(
                    changed_cache, APPENDIX_A, changed_b, dimensions=3
                ),
            )
            self.assertEqual(
                space.similarity("sleep", "bed"),
                changed_space.similarity("sleep", "bed"),
            )

    def test_primary_designation_is_fixed_not_performance_selected(self) -> None:
        self.assertEqual(MODEL_ID, "distilbert/distilbert-base-uncased")
        self.assertEqual(
            MODEL_REVISION, "12040accade4e8a0f71eabdb258fecc2e7e948be"
        )
        self.assertEqual(f"{CARRIER_PREFIX}{{target}}{CARRIER_SUFFIX}", "The word is {target}.")
        self.assertEqual(TRANSFORMERS_VERSION, "4.57.6")
        self.assertEqual(TORCH_VERSION, "2.8.0")
        self.assertEqual(PRIMARY_VARIANT, "bare")

    def test_public_agreement_verifies_default_cache_metadata(self) -> None:
        with mock.patch(
            "similarity.transformer_embeddings._sha256_file",
            return_value="unexpected-cache-digest",
        ):
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                compare_transformer_variants()

    def test_committed_cache_has_expected_dimension(self) -> None:
        bare = BareTransformerSpace()
        carrier = CarrierTransformerSpace()
        self.assertEqual(bare.vector("sleep").shape, (DIMENSIONS,))
        with (ROOT / "data/transformer/agreement.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 779)
        sleep = next(row for row in rows if row["word"] == "sleep")
        self.assertAlmostEqual(
            float(sleep["bare_carrier_cosine"]),
            float(np.dot(bare.vector("sleep"), carrier.vector("sleep"))),
            places=12,
        )


if __name__ == "__main__":
    unittest.main()
