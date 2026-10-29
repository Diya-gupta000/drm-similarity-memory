"""Week 2 tests for frozen 50/50 similarity combinations."""

from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd
import pytest

from experiments import similarity_combination_week2 as week2


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    output = tmp_path_factory.mktemp("similarity-combination-week2")
    frozen_before = week2.WEEK1_INPUT.read_bytes()
    results = week2.run(output)
    frozen_after = week2.WEEK1_INPUT.read_bytes()
    assert frozen_after == frozen_before
    return output, *results


def test_frozen_week1_hash_and_baselines_remain_exact(generated):
    assert hashlib.sha256(week2.WEEK1_INPUT.read_bytes()).hexdigest() == (
        week2.WEEK1_INPUT_SHA256
    )
    table = week2.load_week1_input()
    metrics = week2.verify_baseline_metrics(table)
    expected = {
        ("false_recognition_2025", "bas"): 0.11143037644246261,
        ("false_recognition_2025", "distilbert"): 0.11121749221018901,
        ("false_recognition_2025", "glove"): 0.11717907158168818,
        ("false_recognition_2025", "lsa"): 0.1215831185045624,
        ("false_recall_2001", "bas"): 0.15206835892830997,
        ("false_recall_2001", "distilbert"): 0.19274567853131105,
        ("false_recall_2001", "glove"): 0.19129756735696818,
        ("false_recall_2001", "lsa"): 0.19816610980491522,
    }
    actual = metrics.set_index(["outcome", "model_id"]).rmse
    for key, value in expected.items():
        assert actual.loc[key] == value


def test_every_hybrid_is_exact_arithmetic_mean_and_all_pairs_present(generated):
    _, hybrids, _, _, _ = generated
    assert set(hybrids.hybrid_id) == {item[0] for item in week2.COMBINATIONS}
    assert len(hybrids) == 51 * 4 * 2
    np.testing.assert_array_equal(
        hybrids.hybrid_prediction,
        0.5 * hybrids.component_a_prediction + 0.5 * hybrids.component_b_prediction,
    )


def test_identical_list_order_and_no_missing_rows(generated):
    _, hybrids, _, _, _ = generated
    source = week2.load_week1_input()
    for outcome, _, _ in week2.OUTCOMES:
        for hybrid_id, _, _, _ in week2.COMBINATIONS:
            block = hybrids.loc[
                (hybrids.outcome == outcome) & (hybrids.hybrid_id == hybrid_id)
            ].sort_values("list_index")
            assert len(block) == 51
            assert block.list_id.tolist() == source.list_id.tolist()
            assert block.critical_lure.tolist() == source.critical_lure.tolist()
            assert not block.isna().any().any()


def test_rmse_and_mae_formulas_are_correct(generated):
    _, hybrids, performance, _, _ = generated
    indexed = performance.set_index(["outcome", "model_id"])
    for outcome, _, _ in week2.OUTCOMES:
        for hybrid_id, _, _, _ in week2.COMBINATIONS:
            block = hybrids.loc[
                (hybrids.outcome == outcome) & (hybrids.hybrid_id == hybrid_id)
            ]
            error = block.hybrid_prediction.to_numpy() - block.observed.to_numpy()
            row = indexed.loc[(outcome, hybrid_id)]
            assert row.rmse == pytest.approx(np.sqrt(np.mean(error**2)))
            assert row.mae == pytest.approx(np.mean(np.abs(error)))


def test_paired_bootstrap_uses_the_same_list_indices():
    observed = np.array([0.0, 1.0, 3.0])
    hybrid = np.array([0.2, 0.8, 2.5])
    component = np.array([0.5, 1.5, 2.0])
    indices = np.array([[0, 1, 2], [2, 2, 0]], dtype=int)
    actual = week2.paired_rmse_difference_distribution(
        observed, hybrid, component, indices
    )
    expected = []
    for sample in indices:
        hybrid_rmse = np.sqrt(np.mean((hybrid[sample] - observed[sample]) ** 2))
        component_rmse = np.sqrt(
            np.mean((component[sample] - observed[sample]) ** 2)
        )
        expected.append(hybrid_rmse - component_rmse)
    np.testing.assert_allclose(actual, expected)


def test_fixed_seed_bootstrap_and_outputs_are_reproducible(generated, tmp_path):
    output, _, _, _, bootstrap = generated
    first = week2.bootstrap_indices()
    second = week2.bootstrap_indices()
    np.testing.assert_array_equal(first, second)
    week2.run(tmp_path)
    reloaded = pd.read_csv(
        output / "bootstrap_rmse_differences.csv", float_precision="round_trip"
    )
    pd.testing.assert_frame_equal(reloaded, bootstrap)
    for name in [
        "hybrid_predictions.csv",
        "performance.csv",
        "component_comparisons.csv",
        "bootstrap_rmse_differences.csv",
        "README.md",
        "provenance.json",
    ]:
        assert (output / name).read_bytes() == (tmp_path / name).read_bytes()
