"""Week 1 guardrails for the similarity-combination analysis input."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from eval.bootstrap import resample_indices
from experiments import similarity_combination_week1 as week1
from models.echo import echo_intensity
from models.global_matching import fit_calibration


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    output = tmp_path_factory.mktemp("similarity-combination-week1")
    input_table, verification = week1.run(output)
    return output, input_table, verification


def test_analysis_input_is_complete_unique_and_aligned(generated):
    output, table, verification = generated
    assert len(table) == 51
    assert table.list_id.is_unique
    assert not table.isna().any().any()
    assert np.isfinite(table.select_dtypes(include=[np.number]).to_numpy()).all()
    assert table.observed_false_recognition_2025.between(0, 1).all()
    assert table.observed_false_recall_2001.between(0, 1).all()
    assert len(verification) == 8
    assert verification.saved_fold_predictions_exact_match.all()
    assert (verification.rmse_absolute_difference == 0).all()
    assert (verification.mae_absolute_difference == 0).all()
    reloaded = pd.read_csv(output / "analysis_input.csv", float_precision="round_trip")
    pd.testing.assert_frame_equal(reloaded, table)


def test_analysis_input_matches_each_regenerated_fold(generated):
    _, table, _ = generated
    _, scores, recall, recognition, recall_folds, recognition_folds = (
        week1.regenerate_baselines()
    )
    assert table.list_id.tolist() == scores.index.tolist()
    np.testing.assert_array_equal(table.observed_false_recall_2001, recall)
    np.testing.assert_array_equal(table.observed_false_recognition_2025, recognition)
    for space in week1.SPACES:
        token = week1.OUTPUT_NAMES[space]
        recall_block = recall_folds.loc[recall_folds.space == space].sort_values(
            "held_out_list"
        )
        recognition_block = recognition_folds.loc[
            recognition_folds.space == space
        ].sort_values("held_out_list")
        np.testing.assert_array_equal(
            table[f"{token}_oof_pred_false_recall_2001"],
            recall_block.predicted_false_recall,
        )
        np.testing.assert_array_equal(
            table[f"{token}_oof_pred_false_recognition_2025"],
            recognition_block.predicted_false_recognition,
        )


def test_echo_is_exact_signed_cube_sum_of_15_terms():
    values = np.linspace(-0.8, 0.9, 15)
    assert echo_intensity(values) == pytest.approx(sum(value**3 for value in values))
    with pytest.raises(ValueError):
        echo_intensity(values[:-1])


def test_every_requested_fold_excludes_held_out_outcome():
    _, scores, recall, recognition, recall_folds, recognition_folds = (
        week1.regenerate_baselines()
    )
    for outcomes, folds, prediction_column in (
        (recall, recall_folds, "predicted_false_recall"),
        (recognition, recognition_folds, "predicted_false_recognition"),
    ):
        for space in week1.SPACES:
            x = scores[space].to_numpy()
            y = outcomes.to_numpy()
            block = folds.loc[folds.space == space].set_index("held_out_list")
            for held, name in enumerate(scores.index):
                train = np.arange(len(scores)) != held
                fit = fit_calibration(x[train], y[train])
                row = block.loc[name]
                assert row.training_count == 50
                assert row.slope >= 0
                assert row[prediction_column] == pytest.approx(fit.predict(x[held]))
                changed = y.copy()
                changed[held] += 1
                changed_fit = fit_calibration(x[train], changed[train])
                assert changed_fit == fit


def test_proposed_seed_is_reproducible_without_running_hybrids():
    first = resample_indices(
        51, n_resamples=100, seed=week1.PROPOSED_BOOTSTRAP_SEED
    )
    second = resample_indices(
        51, n_resamples=100, seed=week1.PROPOSED_BOOTSTRAP_SEED
    )
    np.testing.assert_array_equal(first, second)


def test_output_is_byte_deterministic(generated, tmp_path):
    output, _, _ = generated
    week1.run(tmp_path)
    for name in ["analysis_input.csv", "baseline_verification.csv", "README.md", "provenance.json"]:
        assert (output / name).read_bytes() == (tmp_path / name).read_bytes()
