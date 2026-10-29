import hashlib
import json

import pandas as pd
import pytest

from experiments import similarity_combination_week4 as week4


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    output = tmp_path_factory.mktemp("week4")
    week4.run(output, reports_source=week4.OUTPUT)
    return output


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_frozen_design_and_prior_provenance_are_verified():
    rows = week4.verify_prior_provenance()
    assert len(rows) == 9
    assert {row["status"] for row in rows} == {"passed"}
    scientific, whiskey = week4.verify_scientific_results()
    values = {row["check"]: row["value"] for row in scientific}
    assert values["included_drm_lists"] == 51
    assert values["predetermined_equal_weight_pairs"] == 4
    assert values["week2_performance_rows_reproduced_exactly"] == 16
    assert values["week2_bootstrap_rows_retained"] == 16
    assert values["week3_list_model_error_rows_reproduced_exactly"] == 816
    assert values["bas_distilbert_recognition_error_correlation"] == pytest.approx(
        0.79455401672481285
    )
    assert values["bas_distilbert_recognition_lists_improved_on_both"] == 6
    assert whiskey.list_id == "Whiskey"


def test_reused_figures_are_byte_identical(generated):
    figures = generated / "figures"
    for destination, source in week4.REUSED_FIGURES.items():
        for suffix in ("png", "svg"):
            assert _sha(figures / f"{destination}.{suffix}") == _sha(
                week4.WEEK3 / f"{source}.{suffix}"
            )


def test_selected_list_figure_uses_frozen_values(generated):
    focus = pd.read_csv(
        week4.WEEK3 / "bas_distilbert_recognition_lists.csv",
        float_precision="round_trip",
    )
    whiskey = focus.loc[focus.list_id == "Whiskey"].iloc[0]
    assert whiskey.observed == pytest.approx(0.63204910063198805)
    assert whiskey.bas_prediction == pytest.approx(0.54567922458322304)
    assert whiskey.distilbert_prediction == pytest.approx(0.72747987163482664)
    assert whiskey.hybrid_prediction == pytest.approx(0.63657954810902484)
    assert whiskey.hybrid_prediction == pytest.approx(
        (whiskey.bas_prediction + whiskey.distilbert_prediction) / 2
    )
    assert (generated / "figures/figure_4_whiskey_averaging_illustration.png").stat().st_size > 20_000
    assert (generated / "figures/figure_4_whiskey_averaging_illustration.svg").stat().st_size > 5_000


def test_required_numerical_claims_are_in_final_report():
    report = (week4.OUTPUT / "final_scientific_report.md").read_text()
    for value in (
        "0.105450",
        "0.111430",
        "0.111217",
        "0.152068",
        "0.794554",
        "54.6%",
        "50.1%",
        "20261029",
    ):
        assert value in report
    for pair in ("BAS + DistilBERT", "BAS + GloVe", "DistilBERT + GloVe", "BAS + LSA"):
        assert pair in report
    assert report.count("| Primary recognition |") == 8
    assert report.count("| Secondary recall |") == 8

    performance = pd.read_csv(
        week4.WEEK2 / "performance.csv", float_precision="round_trip"
    )
    outcome_labels = {
        "false_recognition_2025": "Primary: 2025 false recognition (`CD_Raw`)",
        "false_recall_2001": "Secondary: 2001 false recall",
    }
    for row in performance.itertuples(index=False):
        expected = (
            f"| {outcome_labels[row.outcome]} | {row.model_label} | "
            f"{row.model_type.title()} | {row.rmse:.6f} | {row.mae:.6f} |"
        )
        assert expected in report

    bootstrap = pd.read_csv(
        week4.WEEK2 / "bootstrap_rmse_differences.csv",
        float_precision="round_trip",
    )
    bootstrap_labels = {
        "false_recognition_2025": "Primary recognition",
        "false_recall_2001": "Secondary recall",
    }
    for row in bootstrap.itertuples(index=False):
        expected = (
            f"| {bootstrap_labels[row.outcome]} | {row.hybrid_label} | "
            f"{row.component_label} | {row.estimate:.6f} | {row.ci_lower:.6f} | "
            f"{row.ci_upper:.6f} |"
        )
        assert expected in report

    influence = pd.read_csv(
        week4.WEEK3 / "bas_distilbert_recognition_influence.csv",
        float_precision="round_trip",
    ).set_index("component")
    assert f"{influence.loc['bas', 'top_5_share_of_positive_reduction']:.1%}" in report
    assert f"{influence.loc['distilbert', 'top_5_share_of_positive_reduction']:.1%}" in report


def test_abstract_word_count_and_guarded_interpretation():
    summary = (week4.OUTPUT / "research_summary.md").read_text()
    abstract = summary.split("## Abstract\n\n", 1)[1].split("\n\n## ", 1)[0]
    normalized = " ".join(abstract.split())
    words = normalized.split()
    assert 150 <= len(words) <= 250
    assert "did not establish superiority" in normalized
    assert "biological mechanism" in summary
    assert "External replication is needed" in normalized


def test_manifest_and_validation_are_complete(generated):
    manifest = pd.read_csv(generated / "figure_manifest.csv")
    validation = pd.read_csv(generated / "validation_summary.csv")
    assert len(manifest) == 8
    assert set(manifest.figure) == {1, 2, 3, 4}
    assert set(manifest.format) == {"png", "svg"}
    assert set(validation.status) == {"passed"}
    assert validation.check.is_unique


def test_generated_assets_are_byte_reproducible(generated, tmp_path):
    second = tmp_path / "second"
    second.mkdir()
    week4.run(second, reports_source=week4.OUTPUT)
    compared = ["validation_summary.csv", "figure_manifest.csv"]
    compared.extend(path.name for path in (generated / "figures").iterdir())
    for name in compared:
        first_path = generated / name if "/" not in name and name.endswith(".csv") else generated / "figures" / name
        second_path = second / name if "/" not in name and name.endswith(".csv") else second / "figures" / name
        assert first_path.read_bytes() == second_path.read_bytes(), name


def test_provenance_matches_generated_outputs(generated):
    provenance = json.loads((generated / "provenance.json").read_text())
    assert provenance["reporting_only"] is True
    assert provenance["methods_changed"] is False
    assert provenance["models_refit"] is False
    assert provenance["weights_changed"] is False
    assert provenance["included_list_count"] == 51
    assert provenance["predetermined_pair_count"] == 4
    assert provenance["bootstrap_n"] == 10_000
    assert provenance["bootstrap_seed"] == 20_261_029
    assert provenance["week1_input_sha256"] == week4.week2.WEEK1_INPUT_SHA256
