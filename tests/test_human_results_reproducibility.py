"""Focused checks for the benchmark-inclusive human reproducibility package."""

import numpy as np
import pandas as pd
import pytest

from similarity.common import ROOT
from tools import reproduce_human_results as reproduction
from tools.correlate_similarity_spaces import ORDER


@pytest.mark.parametrize("behavior", reproduction.BEHAVIORS)
def test_fold_audit_reconstructs_every_approved_fit(behavior):
    directory = ROOT / "results" / f"{behavior}_cv"
    audit, observed, predictions = reproduction.audit_folds(behavior, directory)
    assert len(audit) == 51 * 5
    assert not audit.duplicated(["space", "held_out_list"]).any()
    assert (audit.training_count == 50).all()
    assert audit.prediction_abs_difference.max() <= reproduction.NUMERIC_TOLERANCE
    assert observed.index.tolist() == predictions.index.tolist()
    assert predictions.columns.tolist() == list(ORDER)


@pytest.mark.parametrize(
    "behavior,expected_benchmark_rmse,expected_best",
    [
        ("recall", 0.190782598787, "bas"),
        ("recognition", 0.121742964432, "transformer"),
    ],
)
def test_benchmark_and_rankings(behavior, expected_benchmark_rmse, expected_best):
    directory = ROOT / "results" / f"{behavior}_cv"
    _, observed, predictions = reproduction.audit_folds(behavior, directory)
    table, paired = reproduction.benchmark_comparison(
        behavior, observed, predictions, reproduction.read_csv(directory / "metrics.csv")
    )
    assert table.method.tolist() == list(ORDER) + ["training_mean"]
    assert table.loc[table.method == "training_mean", "rmse"].iloc[0] == pytest.approx(
        expected_benchmark_rmse, abs=5e-13
    )
    assert table.loc[table.method_type == "representation"].sort_values("rmse").method.iloc[0] == expected_best
    assert len(paired) == 5 and (paired.model_better_list_count + paired.equal_absolute_error_count
                                 + paired.benchmark_better_list_count == 51).all()


def test_plot_reads_serialized_source_table(tmp_path):
    rows = []
    for behavior in reproduction.BEHAVIORS:
        directory = ROOT / "results" / f"{behavior}_cv"
        _, observed, predictions = reproduction.audit_folds(behavior, directory)
        table, _ = reproduction.benchmark_comparison(
            behavior, observed, predictions, reproduction.read_csv(directory / "metrics.csv")
        )
        rows.append(table)
    source = tmp_path / "source.csv"
    reproduction.write_csv(pd.concat(rows, ignore_index=True), source)
    plotted = reproduction.plot_headline(source, tmp_path / "figure.png", tmp_path / "figure.svg")
    pd.testing.assert_frame_equal(reproduction.read_csv(source), plotted)
    assert (tmp_path / "figure.png").stat().st_size > 100_000
    assert (tmp_path / "figure.svg").stat().st_size > 10_000
    assert np.isfinite(plotted[["rmse", "rmse_ci_lower", "rmse_ci_upper"]]).all().all()
