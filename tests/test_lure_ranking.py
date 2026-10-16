import numpy as np
import pandas as pd
import pytest

from eval.bootstrap import interval_summary, resample_indices
from eval.cross_validation import leave_one_list_out_predictions
from experiments.lure_ranking import (
    NON_BAS_SPACES,
    _score_candidate,
    build_candidate_analysis,
    build_list_echo_table,
    run,
)
from models.support import load_support_spaces
from tools.correlate_similarity_spaces import load_pairs


def test_leave_one_list_out_fit_never_uses_heldout_outcome():
    x = np.array([0.0, 1.0, 2.0, 3.0])
    y = np.array([0.1, 0.2, 0.5, 0.9])
    first = leave_one_list_out_predictions(x, y, ["a", "b", "c", "d"])
    changed = y.copy()
    changed[2] = 99.0
    second = leave_one_list_out_predictions(x, changed, ["a", "b", "c", "d"])
    held_out = first.set_index("list").loc["c"]
    changed_held_out = second.set_index("list").loc["c"]
    assert held_out.heldout_prediction == pytest.approx(
        changed_held_out.heldout_prediction
    )
    assert held_out.intercept == pytest.approx(changed_held_out.intercept)
    assert held_out.slope == pytest.approx(changed_held_out.slope)
    assert held_out.training_n == 3


def test_negative_fold_slopes_use_training_mean_and_unclipped_predictions():
    folds = leave_one_list_out_predictions(
        [0.0, 1.0, 2.0, 3.0], [4.0, 3.0, 2.0, 1.0], ["a", "b", "c", "d"]
    )
    assert folds.zero_slope.all()
    assert folds.slope.eq(0).all()
    assert folds.heldout_prediction.to_numpy() == pytest.approx(
        folds.training_mean_prediction.to_numpy()
    )


def test_echo_support_and_missing_coverage_are_dynamic():
    echoes, _, support = build_list_echo_table(load_pairs(), load_support_spaces())
    assert len(echoes) == 55
    assert support.sum().to_dict() == {
        "bas": 55,
        "lsa": 52,
        "glove": 52,
        "transformer": 55,
        "phonological": 51,
    }
    assert set(support.index[~support.all(axis=1)]) == {
        "Army",
        "Citizen",
        "City",
        "Rubber",
    }
    assert np.isfinite(echoes.loc[echoes.bas_complete, "bas_echo"]).all()
    assert echoes.loc[~echoes.phonological_complete, "phonological_echo"].isna().all()


def test_candidate_pool_excludes_studied_words_and_does_not_manufacture_bas():
    pairs = load_pairs()
    rankings, coverage, lists, common = build_candidate_analysis(
        pairs, load_support_spaces()
    )
    assert len(common) == 51
    assert set(common) == set(
        coverage.loc[
            (coverage.space == "phonological") & coverage.four_space_common_list,
            "list",
        ]
    )
    eligible = rankings[rankings.list_eligible]
    studied = {
        list_name: set(group.study_word.str.casefold())
        for list_name, group in pairs.groupby("list")
    }
    assert all(
        row.candidate.casefold() not in studied[row.list]
        for row in eligible.itertuples()
    )
    bas = coverage[coverage.space == "bas"]
    assert bas.fully_scoreable_candidates.eq(1).all()
    assert bas.critical_lure_eligible.all()
    assert not bas.list_eligible.any()
    assert not lists.loc[lists.space == "bas", "eligible"].any()
    for space, expected in zip(NON_BAS_SPACES, (52, 52, 55, 51)):
        assert lists.loc[(lists.space == space) & lists.eligible, "list"].nunique() == expected
    for list_name in common:
        candidate_sets = [
            frozenset(
                rankings.loc[
                    (rankings.space == space)
                    & (rankings["list"] == list_name)
                    & rankings.list_eligible,
                    "candidate",
                ].str.casefold()
            )
            for space in NON_BAS_SPACES
        ]
        assert all(candidate_set == candidate_sets[0] for candidate_set in candidate_sets[1:])


def test_candidate_scoring_keeps_studied_word_first_direction():
    class DirectionalSpace:
        def __init__(self):
            self.calls = []

        def checked_score(self, first, second):
            self.calls.append((first, second))
            return 0.5

    space = DirectionalSpace()
    score = _score_candidate(space, [f"study-{n}" for n in range(15)], "candidate")
    assert score == pytest.approx(15 * 0.5**3)
    assert space.calls == [(f"study-{n}", "candidate") for n in range(15)]


def test_candidate_ties_use_label_independent_alphabetical_order():
    rankings, _, _, _ = build_candidate_analysis(load_pairs(), load_support_spaces())
    tied = rankings[(rankings.list_eligible) & (rankings.tie_count > 1)]
    assert not tied.empty
    for (_, _, score), group in tied.groupby(["space", "list", "score"]):
        ordered = group.sort_values("rank").candidate.str.casefold().tolist()
        assert ordered == sorted(ordered)
        assert group.rank_min.nunique() == 1
        assert group.rank_max.nunique() == 1


def test_bootstrap_is_reproducible_and_reports_undefined_draws():
    first = resample_indices(4, n_resamples=20, seed=7)
    second = resample_indices(4, n_resamples=20, seed=7)
    assert np.array_equal(first, second)
    summary = interval_summary([0.1, np.nan, 0.3, np.nan])
    assert summary["undefined_bootstrap"] == 2
    assert summary["undefined_bootstrap_frequency"] == 0.5


def test_review_outputs_flag_fallback_and_keep_bas_unavailable(tmp_path):
    run(tmp_path, n_resamples=20)
    predictions = pd.read_csv(tmp_path / "list_lure_predictions.csv")
    metrics = pd.read_csv(tmp_path / "ranking_metrics.csv")
    phonology = predictions[
        (predictions.support_type == "primary_five_space_common")
        & (predictions.space == "phonological")
        & predictions.included
    ]
    assert phonology.zero_slope.sum() == 50
    fallback = phonology[phonology.zero_slope]
    assert (fallback.heldout_prediction == fallback.training_mean_prediction).all()
    assert fallback.prediction_source.eq("training_mean_fallback").all()
    flagged = metrics[
        (metrics.analysis == "across_list_ranking")
        & (metrics.support_type == "primary_five_space_common")
        & (metrics.space == "phonological")
        & (metrics.score_type == "heldout_prediction")
    ]
    assert flagged.artifact_flag.str.contains("50_of_51").all()
    bas = metrics[
        (metrics.analysis == "within_list_identification")
        & (metrics.space == "bas")
    ]
    assert bas.estimate.isna().all()
    assert bas.artifact_flag.eq("unavailable_not_zero_accuracy").all()
    report = (tmp_path / "TASK_D.md").read_text(encoding="utf-8")
    assert "training-mean fallback artifact" in report
    assert "45/51 (88.2%)" in report
    assert "unavailable (NA), not zero accuracy" in report
    assert "20 list-level resamples with replacement" in report
