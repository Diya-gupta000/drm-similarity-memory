"""Residual arithmetic, source joins, ranking and reproducibility checks."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

from eval.error_analysis import rank_absolute_residuals
from experiments import residual_analysis as runner
from similarity.common import ROOT
from tools.correlate_similarity_spaces import ORDER


def test_absolute_error_ranking_breaks_ties_by_list_name():
    frame = pd.DataFrame(
        {
            "list_id": ["Beta", "Alpha", "Gamma"],
            "space": ["x"] * 3,
            "outcome": ["y"] * 3,
            "observed_rate": [0.4, 0.0, 0.2],
            "heldout_prediction": [0.2, 0.2, 0.2],
            "benchmark_prediction": [0.3, 0.3, 0.3],
        }
    )
    result = rank_absolute_residuals(frame).set_index("list_id")
    assert result.loc["Alpha", "error_rank"] == 1
    assert result.loc["Beta", "error_rank"] == 2
    assert result.loc["Gamma", "error_rank"] == 3
    assert result.loc["Alpha", "residual"] == pytest.approx(-0.2)
    assert result.loc["Beta", "residual"] == pytest.approx(0.2)


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    directory = tmp_path_factory.mktemp("residual-analysis")
    item_path = directory / "item_level.csv"
    note_path = directory / "residuals.md"
    item, correlations = runner.run(item_path, note_path)
    return directory, item, correlations


def test_item_level_schema_support_and_arithmetic(generated):
    _, item, _ = generated
    assert len(item) == 550
    assert not item.duplicated(["list_id", "space", "outcome"]).any()
    assert set(item.space) == set(ORDER)
    assert set(item.outcome) == set(runner.OUTCOMES)
    assert set(item.loc[~item.five_space_common_support, "list_id"]) == {
        "Army",
        "Citizen",
        "City",
        "Rubber",
    }
    eligible = item[item.five_space_common_support]
    assert len(eligible) == 510
    np.testing.assert_allclose(
        eligible.residual,
        eligible.observed_rate - eligible.heldout_prediction,
        rtol=0,
        atol=5e-16,
    )
    np.testing.assert_allclose(eligible.absolute_residual, eligible.residual.abs())
    excluded = item[~item.five_space_common_support]
    assert excluded.heldout_prediction.isna().all()
    assert excluded.error_rank.isna().all()
    for _, block in eligible.groupby(["outcome", "space"]):
        assert sorted(block.error_rank.astype(int)) == list(range(1, 52))
        assert block.worst_five.sum() == 5


def test_predictions_and_benchmarks_match_validated_sources(generated):
    _, item, _ = generated
    eligible = item[item.five_space_common_support]
    for outcome, config in runner.OUTCOMES.items():
        source = pd.read_csv(
            Path(config["directory"]) / "fold_predictions.csv", float_precision="round_trip"
        ).rename(
            columns={
                "held_out_list": "list_id",
                config["predicted"]: "expected_prediction",
            }
        )
        merged = eligible[eligible.outcome == outcome].merge(
            source[["list_id", "space", "expected_prediction"]],
            on=["list_id", "space"],
            validate="one_to_one",
        )
        np.testing.assert_array_equal(merged.heldout_prediction, merged.expected_prediction)
        reference = eligible[(eligible.outcome == outcome) & (eligible.space == "bas")]
        for row in reference.itertuples():
            expected = reference.loc[
                reference.list_id != row.list_id, "observed_rate"
            ].mean()
            assert row.benchmark_prediction == pytest.approx(expected)
        benchmark_counts = (
            eligible[eligible.outcome == outcome]
            .groupby("list_id")
            .benchmark_prediction.nunique()
        )
        assert benchmark_counts.eq(1).all()


def test_gist_join_percentiles_and_correlations(generated):
    _, item, correlations = generated
    source = pd.read_csv(ROOT / "data/criterion/chang_2025.csv")
    expected = source.set_index(source.critical_item.str.casefold()).mean_gist_strength
    unique = item.drop_duplicates("list_id").copy()
    unique.index = unique.list_id.str.casefold()
    np.testing.assert_allclose(unique.sort_index().gist_rating_2025, expected.sort_index())
    common = item[item.five_space_common_support].drop_duplicates("list_id")
    assert len(common) == 51 and common.gist_rating_2025.notna().all()
    assert common.gist_percentile_common_support.min() == 0
    assert common.gist_percentile_common_support.max() == 100
    assert len(correlations) == 20
    assert correlations.n_lists.eq(51).all()
    assert correlations.bootstrap_resamples.eq(runner.RESIDUAL_BOOTSTRAP_RESAMPLES).all()
    assert correlations.bootstrap_seed.eq(runner.RESIDUAL_BOOTSTRAP_SEED).all()
    for row in correlations.itertuples():
        block = item[(item.outcome == row.outcome) & (item.space == row.space)]
        block = block[block.five_space_common_support]
        column = "residual" if row.residual_type == "signed_residual" else "absolute_residual"
        expected_rho = spearmanr(block.gist_rating_2025, block[column]).statistic
        assert row.spearman_rho == pytest.approx(expected_rho)


def test_fallbacks_equal_training_mean_and_are_flagged_in_note(generated):
    directory, item, _ = generated
    fallback = item[item.zero_slope_fallback == True]  # noqa: E712
    assert not fallback.empty
    np.testing.assert_allclose(
        fallback.heldout_prediction, fallback.benchmark_prediction, rtol=0, atol=5e-16
    )
    assert not fallback.model_improves_on_benchmark.any()
    phonology = item[
        item.five_space_common_support & (item.space == "phonological")
    ]
    assert phonology.zero_slope_fallback.any()
    note = (directory / "residuals.md").read_text(encoding="utf-8")
    assert "training-mean error" in note
    assert "not evidence for a phonological mechanism" in note
    assert "list-level critical-lure outcomes" in note


def test_generated_files_are_byte_deterministic(generated, tmp_path):
    directory, _, _ = generated
    second_item = tmp_path / "item_level.csv"
    second_note = tmp_path / "residuals.md"
    runner.run(second_item, second_note)
    assert (directory / "item_level.csv").read_bytes() == second_item.read_bytes()
    assert (directory / "residuals.md").read_bytes() == second_note.read_bytes()


def test_removed_website_notification_workflow_stays_absent():
    assert not (ROOT / ".github/workflows/notify-website.yml").exists()
