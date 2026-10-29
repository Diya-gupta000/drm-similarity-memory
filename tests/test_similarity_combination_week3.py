"""Week 3 tests for diagnostic error complementarity."""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd
import pytest

from experiments import similarity_combination_week3 as week3


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    output = tmp_path_factory.mktemp("similarity-combination-week3")
    week1_before = week3.week2.WEEK1_INPUT.read_bytes()
    result = week3.run(output)
    assert week3.week2.WEEK1_INPUT.read_bytes() == week1_before
    return output, result


def test_week1_hash_and_week2_metrics_reproduce(generated):
    _, result = generated
    assert hashlib.sha256(week3.week2.WEEK1_INPUT.read_bytes()).hexdigest() == (
        week3.week2.WEEK1_INPUT_SHA256
    )
    metrics = result["metric_verification"]
    comparisons = result["comparison_verification"]
    assert len(metrics) == 16
    assert len(comparisons) == 16
    assert (metrics.rmse_absolute_difference == 0).all()
    assert (metrics.mae_absolute_difference == 0).all()
    assert (comparisons.rmse_absolute_difference == 0).all()
    assert (comparisons.mae_absolute_difference == 0).all()


def test_signed_absolute_and_squared_errors(generated):
    _, result = generated
    table = result["list_level_errors"]
    np.testing.assert_array_equal(table.signed_error, table.prediction - table.observed)
    np.testing.assert_array_equal(table.absolute_error, np.abs(table.signed_error))
    np.testing.assert_array_equal(table.squared_error, table.signed_error**2)


def test_every_model_has_identical_list_alignment(generated):
    _, result = generated
    table = result["list_level_errors"]
    expected_models = set(week3.MODEL_ORDER)
    for outcome, _, _ in week3.week2.OUTCOMES:
        block = table.loc[table.outcome == outcome]
        assert set(block.model_id) == expected_models
        reference = None
        for model in week3.MODEL_ORDER:
            model_block = block.loc[block.model_id == model].sort_values("list_index")
            assert len(model_block) == 51
            assert not model_block.isna().any().any()
            if reference is None:
                reference = model_block.list_id.tolist()
            assert model_block.list_id.tolist() == reference


def test_correlations_and_covariances_match_direct_calculation(generated):
    _, result = generated
    errors = result["list_level_errors"]
    diagnostics = result["complementarity"].set_index(["outcome", "pair_id"])
    for outcome, _, _ in week3.week2.OUTCOMES:
        for pair_id, _, a_id, b_id in week3.week2.COMBINATIONS:
            a = week3._model_block(errors, outcome, a_id).signed_error.to_numpy()
            b = week3._model_block(errors, outcome, b_id).signed_error.to_numpy()
            row = diagnostics.loc[(outcome, pair_id)]
            assert row.pearson_error_correlation == pytest.approx(
                np.corrcoef(a, b)[0, 1]
            )
            assert row.error_covariance_population == pytest.approx(
                np.mean((a - a.mean()) * (b - b.mean()))
            )
            assert row.error_covariance_sample == pytest.approx(
                np.cov(a, b, ddof=1)[0, 1]
            )


def test_mse_and_error_moment_identities(generated):
    _, result = generated
    diagnostics = result["complementarity"]
    residual_columns = [
        "mse_component_a_moment_identity_residual",
        "mse_component_b_moment_identity_residual",
        "mse_hybrid_moment_identity_residual",
        "error_cross_moment_identity_residual",
        "hybrid_mse_decomposition_residual",
    ]
    assert np.abs(diagnostics[residual_columns].to_numpy()).max() < 1e-15
    np.testing.assert_allclose(
        diagnostics.mse_hybrid,
        diagnostics.hybrid_mse_from_component_moments,
        rtol=0,
        atol=1e-15,
    )


def test_focus_squared_error_reductions_and_categories(generated):
    _, result = generated
    focus = result["focus"]
    np.testing.assert_array_equal(
        focus.squared_error_reduction_vs_bas,
        focus.bas_squared_error - focus.hybrid_squared_error,
    )
    np.testing.assert_array_equal(
        focus.squared_error_reduction_vs_distilbert,
        focus.distilbert_squared_error - focus.hybrid_squared_error,
    )
    improves_both = (
        (focus.squared_error_reduction_vs_bas > 0)
        & (focus.squared_error_reduction_vs_distilbert > 0)
    )
    assert (
        focus.loc[improves_both, "comparison_category"] == "improves_on_both"
    ).all()


def test_week2_bootstrap_is_retained_byte_identically(generated):
    output, _ = generated
    assert (
        output / "week2_bootstrap_rmse_differences.csv"
    ).read_bytes() == (
        week3.WEEK2_DIR / "bootstrap_rmse_differences.csv"
    ).read_bytes()


def test_all_tables_and_plots_are_byte_reproducible(generated, tmp_path):
    output, _ = generated
    week3.run(tmp_path)
    names = sorted(path.name for path in output.iterdir())
    assert names == sorted(path.name for path in tmp_path.iterdir())
    for name in names:
        assert (output / name).read_bytes() == (tmp_path / name).read_bytes(), name
    for stem in (
        "recognition_individual_hybrid_rmse",
        "recall_individual_hybrid_rmse",
        "recognition_bas_distilbert_signed_errors",
        "recognition_bas_distilbert_squared_error_reduction",
    ):
        assert (output / f"{stem}.png").stat().st_size > 10_000
        assert (output / f"{stem}.svg").stat().st_size > 5_000
