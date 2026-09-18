import numpy as np
import pandas as pd
import pytest

from experiments.bas_echo import run
from models.echo import echo_intensity, trace_activation


def test_cubic_echo_matches_manual_calculation_and_preserves_sign():
    similarities = [-0.5, 0.4, 0.3, 0.2, 0.1] + [0.0] * 10
    manual = (-0.5) ** 3 + 0.4**3 + 0.3**3 + 0.2**3 + 0.1**3
    assert trace_activation(-0.5) == pytest.approx(-0.125)
    assert echo_intensity(similarities) == pytest.approx(manual)
    assert echo_intensity(similarities) != pytest.approx(sum(similarities) ** 3)


@pytest.mark.parametrize("bad", [[0.1] * 14, [0.1] * 14 + [np.nan]])
def test_echo_requires_exactly_15_finite_similarities(bad):
    with pytest.raises(ValueError, match="Exactly 15 finite similarities required"):
        echo_intensity(bad)


def test_bas_only_analysis_outputs_are_auditable_and_reproducible(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"
    run(first)
    run(second)
    assert {path.name: path.read_bytes() for path in first.iterdir()} == {
        path.name: path.read_bytes() for path in second.iterdir()
    }

    traces = pd.read_csv(first / "trace_activations.csv", float_precision="round_trip")
    lists = pd.read_csv(first / "list_echoes.csv", float_precision="round_trip")
    comparison = pd.read_csv(
        first / "false_recall_comparison.csv", float_precision="round_trip"
    )
    summary = pd.read_csv(first / "summary_statistics.csv", float_precision="round_trip")

    assert len(traces) == 825
    assert len(lists) == 55
    assert len(comparison) == 51
    assert traces.groupby("list").size().eq(15).all()
    assert lists["n_traces"].eq(15).all() and lists["bas_complete"].all()
    assert not (
        traces["studied_word"].str.casefold()
        == traces["critical_lure"].str.casefold()
    ).any()
    assert traces["trace_activation"].to_numpy() == pytest.approx(
        traces["bas_similarity"].to_numpy() ** 3
    )

    manual = traces.groupby("list", sort=True)["trace_activation"].sum()
    reported = lists.set_index("list")["lure_echo"]
    assert reported.loc[manual.index].to_numpy() == pytest.approx(manual.to_numpy())
    assert set(lists.loc[~lists["primary_common_support"], "list"]) == {
        "Army",
        "Citizen",
        "City",
        "Rubber",
    }
    assert comparison["list"].is_unique
    assert comparison["false_recall"].notna().all()
    assert summary.loc[0, "n_lists"] == 51
    assert summary.loc[0, "activation_exponent"] == 3
    assert "not performed" in summary.loc[0, "calibration"]
