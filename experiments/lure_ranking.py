"""Task D: across-list false-recall ranking and closed-set lure identification."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr

from eval.bootstrap import (
    DEFAULT_RESAMPLES,
    DEFAULT_SEED,
    interval_summary,
    resample_indices,
)
from eval.cross_validation import leave_one_list_out_predictions
from models.echo import TRACE_COUNT, echo_intensity
from models.support import SUPPORT_INPUT_PATHS, complete_list_support, load_support_spaces
from similarity.common import DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B, ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER, load_pairs, score_pairs


DEFAULT_OUTPUT = ROOT / "results/task_d"
NON_BAS_SPACES = tuple(name for name in ORDER if name != "bas")
SPACE_LABELS = {
    "bas": "BAS",
    "lsa": "LSA",
    "glove": "GloVe",
    "transformer": "DistilBERT",
    "phonological": "Phonological",
}


def _rank_correlation(left, right, metric: str) -> float:
    x, y = np.asarray(left, dtype=float), np.asarray(right, dtype=float)
    if x.shape != y.shape or x.ndim != 1 or len(x) < 2:
        return np.nan
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        return np.nan
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan
    if metric == "spearman_rho":
        return float(spearmanr(x, y).statistic)
    if metric == "kendall_tau_b":
        return float(kendalltau(x, y, variant="b").statistic)
    raise ValueError(f"Unknown rank metric: {metric}")


def _correlation_bootstrap(left, right, indices):
    x, y = np.asarray(left, dtype=float), np.asarray(right, dtype=float)
    distributions = {
        "spearman_rho": np.empty(len(indices), dtype=float),
        "kendall_tau_b": np.empty(len(indices), dtype=float),
    }
    for number, row in enumerate(indices):
        distributions["spearman_rho"][number] = _rank_correlation(
            x[row], y[row], "spearman_rho"
        )
        distributions["kendall_tau_b"][number] = _rank_correlation(
            x[row], y[row], "kendall_tau_b"
        )
    return distributions


def _tie_counts(values) -> tuple[int, int]:
    counts = Counter(float(value) for value in values)
    tied = sum(count for count in counts.values() if count > 1)
    return len(counts), tied


def _load_outcomes() -> pd.DataFrame:
    outcomes = pd.read_csv(
        DEFAULT_APPENDIX_B,
        usecols=["critical_item", "false_recall"],
        keep_default_na=False,
    )
    outcomes["list_key"] = outcomes["critical_item"].map(normalize_word)
    if (
        len(outcomes) != 55
        or outcomes["list_key"].duplicated().any()
        or not np.isfinite(outcomes["false_recall"].to_numpy(dtype=float)).all()
    ):
        raise ValueError("Expected 55 unique finite published false-recall outcomes")
    return outcomes.set_index("list_key")


def build_list_echo_table(pairs, spaces):
    """Compute complete-list cubic echoes without reading outcome values."""

    scored = score_pairs(pairs, spaces)
    support = complete_list_support(scored)
    records = []
    for list_name, group in scored.groupby("list", sort=True):
        group = group.sort_values("position")
        record = {
            "list": list_name,
            "critical_lure": group["critical_lure"].iloc[0],
        }
        for space in ORDER:
            values = group[space].to_numpy(dtype=float)
            record[f"{space}_available_pairs"] = int(np.isfinite(values).sum())
            record[f"{space}_complete"] = bool(support.loc[list_name, space])
            record[f"{space}_echo"] = (
                echo_intensity(values) if support.loc[list_name, space] else np.nan
            )
        records.append(record)
    table = pd.DataFrame.from_records(records).sort_values("list").reset_index(drop=True)
    table["five_space_common"] = support.all(axis=1).reindex(table["list"]).to_numpy()
    return table, scored, support


def build_across_list_analysis(
    echoes,
    support,
    *,
    n_resamples=DEFAULT_RESAMPLES,
    seed=DEFAULT_SEED,
):
    outcomes = _load_outcomes()
    echo_table = echoes.copy()
    echo_table["list_key"] = echo_table["critical_lure"].map(normalize_word)
    echo_table["observed_false_recall"] = echo_table["list_key"].map(
        outcomes["false_recall"]
    )
    if echo_table["observed_false_recall"].isna().any():
        raise ValueError("Every stimulus list must join to false recall")

    common_lists = sorted(support.index[support.all(axis=1)])
    common_indices = resample_indices(
        len(common_lists), n_resamples=n_resamples, seed=seed
    )
    metric_rows = []
    prediction_rows = []
    distributions = {}

    for support_number, support_type in enumerate(
        ("primary_five_space_common", "secondary_space_specific")
    ):
        for space_number, space in enumerate(ORDER):
            eligible = support.all(axis=1) if support_type.startswith("primary") else support[space]
            lists = sorted(eligible.index[eligible])
            analysis = echo_table.set_index("list").loc[lists].reset_index()
            x = analysis[f"{space}_echo"].to_numpy(dtype=float)
            y = analysis["observed_false_recall"].to_numpy(dtype=float)
            folds = leave_one_list_out_predictions(x, y, lists)
            analysis = analysis.merge(folds, on="list", validate="one_to_one")
            indices = (
                common_indices
                if support_type.startswith("primary")
                else resample_indices(
                    len(lists),
                    n_resamples=n_resamples,
                    seed=seed + 100 + space_number,
                )
            )

            for series_name, values, interpretation in (
                (
                    "heldout_prediction",
                    analysis["heldout_prediction"].to_numpy(),
                    "leave-one-list-out calibrated prediction",
                ),
                (
                    "fixed_echo_score",
                    x,
                    "fixed-score association; not a cross-validated prediction",
                ),
                (
                    "training_mean_benchmark",
                    analysis["training_mean_prediction"].to_numpy(),
                    "leave-one-list-out intercept-only benchmark",
                ),
            ):
                boot = _correlation_bootstrap(values, y, indices)
                for metric in ("spearman_rho", "kendall_tau_b"):
                    distribution = boot[metric]
                    distributions[(support_type, space, series_name, metric)] = distribution
                    unique, tied = _tie_counts(values)
                    metric_rows.append(
                        {
                            "analysis": "across_list_ranking",
                            "support_type": support_type,
                            "space": space,
                            "comparison_space": "",
                            "score_type": series_name,
                            "metric": metric,
                            "estimate": _rank_correlation(values, y, metric),
                            **interval_summary(distribution),
                            "n_lists": len(lists),
                            "n_candidates_min": np.nan,
                            "n_candidates_max": np.nan,
                            "baseline_estimate": np.nan,
                            "baseline_ci_low": np.nan,
                            "baseline_ci_high": np.nan,
                            "n_unique_predictions": unique,
                            "n_tied_predictions": tied,
                            "zero_slope_folds": int(analysis["zero_slope"].sum()),
                            "lists_with_any_candidate_tie": np.nan,
                            "critical_lure_tie_count": np.nan,
                            "status": "available",
                            "interpretation": interpretation,
                            "interval_method": (
                                "paired list bootstrap conditional on fixed out-of-fold "
                                "predictions; calibration was not refit"
                                if series_name != "fixed_echo_score"
                                else "paired list bootstrap of fixed echo-score association"
                            ),
                        }
                    )

            eligible_set = set(lists)
            missing_this = sorted(support.index[~support[space]])
            missing_any = sorted(support.index[~support.all(axis=1)])
            by_list = analysis.set_index("list")
            for row in echo_table.itertuples(index=False):
                included = row.list in eligible_set
                fold = by_list.loc[row.list] if included else None
                if included:
                    reason = ""
                elif support_type.startswith("primary"):
                    reason = "incomplete required space(s): " + ",".join(
                        name for name in ORDER if not support.loc[row.list, name]
                    )
                else:
                    reason = f"incomplete {space} similarity coverage"
                prediction_rows.append(
                    {
                        "list": row.list,
                        "critical_lure": row.critical_lure,
                        "observed_false_recall": row.observed_false_recall,
                        "space": space,
                        "support_type": support_type,
                        "included": included,
                        "available_pairs": getattr(row, f"{space}_available_pairs"),
                        "coverage_complete": getattr(row, f"{space}_complete"),
                        "echo_score": getattr(row, f"{space}_echo"),
                        "fold_id": fold["fold_id"] if included else "",
                        "training_n": fold["training_n"] if included else np.nan,
                        "calibration_intercept": fold["intercept"] if included else np.nan,
                        "calibration_slope": fold["slope"] if included else np.nan,
                        "zero_slope": fold["zero_slope"] if included else np.nan,
                        "heldout_prediction": fold["heldout_prediction"] if included else np.nan,
                        "training_mean_prediction": (
                            fold["training_mean_prediction"] if included else np.nan
                        ),
                        "prediction_source": (
                            "training_mean_fallback"
                            if included and bool(fold["zero_slope"])
                            else "positive_slope_affine_calibration"
                            if included
                            else ""
                        ),
                        "matches_training_mean_benchmark": (
                            bool(
                                fold["heldout_prediction"]
                                == fold["training_mean_prediction"]
                            )
                            if included
                            else np.nan
                        ),
                        "artifact_flag": (
                            "training_mean_fallback_fold"
                            if included and bool(fold["zero_slope"])
                            else ""
                        ),
                        "excluded_lists_for_scope": ";".join(
                            missing_any if support_type.startswith("primary") else missing_this
                        ),
                        "exclusion_reason": reason,
                    }
                )

    for first_number, first in enumerate(ORDER):
        for second in ORDER[first_number + 1 :]:
            for metric in ("spearman_rho", "kendall_tau_b"):
                key_a = (
                    "primary_five_space_common",
                    first,
                    "heldout_prediction",
                    metric,
                )
                key_b = (
                    "primary_five_space_common",
                    second,
                    "heldout_prediction",
                    metric,
                )
                difference = distributions[key_a] - distributions[key_b]
                estimate_a = next(
                    row["estimate"]
                    for row in metric_rows
                    if row["support_type"] == "primary_five_space_common"
                    and row["space"] == first
                    and row["score_type"] == "heldout_prediction"
                    and row["metric"] == metric
                )
                estimate_b = next(
                    row["estimate"]
                    for row in metric_rows
                    if row["support_type"] == "primary_five_space_common"
                    and row["space"] == second
                    and row["score_type"] == "heldout_prediction"
                    and row["metric"] == metric
                )
                metric_rows.append(
                    {
                        "analysis": "across_list_paired_comparison",
                        "support_type": "primary_five_space_common",
                        "space": first,
                        "comparison_space": second,
                        "score_type": "heldout_prediction",
                        "metric": f"difference_{metric}",
                        "estimate": estimate_a - estimate_b,
                        **interval_summary(difference),
                        "n_lists": len(common_lists),
                        "n_candidates_min": np.nan,
                        "n_candidates_max": np.nan,
                        "baseline_estimate": np.nan,
                        "baseline_ci_low": np.nan,
                        "baseline_ci_high": np.nan,
                        "n_unique_predictions": np.nan,
                        "n_tied_predictions": np.nan,
                        "zero_slope_folds": np.nan,
                        "lists_with_any_candidate_tie": np.nan,
                        "critical_lure_tie_count": np.nan,
                        "status": "available",
                        "interpretation": f"paired difference: {first} minus {second}",
                        "interval_method": "paired list bootstrap on identical 51-list resamples",
                    }
                )
    return (
        pd.DataFrame.from_records(prediction_rows),
        metric_rows,
        distributions,
    )


def _score_candidate(space, studied_words, candidate):
    """Use the established studied-word-first direction and fixed cubic echo."""

    return echo_intensity(
        [space.checked_score(studied_word, candidate) for studied_word in studied_words]
    )


def build_candidate_analysis(pairs, spaces):
    """Rank a fixed 55-lure vocabulary, never adding a target's answer ad hoc."""

    published_lures = tuple(
        sorted(pairs["critical_lure"].unique(), key=lambda value: value.casefold())
    )
    if len(published_lures) != 55:
        raise ValueError("Closed-set vocabulary must contain 55 unique published lures")

    ranking_rows = []
    coverage_rows = []
    list_rows = []
    candidate_sets = {}
    grouped = list(pairs.groupby("list", sort=True))
    for space_name, space in spaces.items():
        for list_name, group in grouped:
            group = group.sort_values("position")
            studied_words = tuple(group["study_word"])
            studied_keys = {normalize_word(word) for word in studied_words}
            critical_lure = group["critical_lure"].iloc[0]
            pool = tuple(
                candidate
                for candidate in published_lures
                if normalize_word(candidate) not in studied_keys
            )
            scoreable = tuple(
                candidate
                for candidate in pool
                if all(space.can_score(word, candidate) for word in studied_words)
            )
            answer_indexed_bas = space_name == "bas"
            critical_eligible = critical_lure in scoreable
            list_eligible = (
                not answer_indexed_bas and critical_eligible and len(scoreable) >= 1
            )
            if answer_indexed_bas:
                reason = (
                    "published BAS contains only each list's studied-word to known-lure "
                    "pairs; the sole scoreable candidate is answer-indexed"
                )
            elif not critical_eligible:
                reason = "published critical lure lacks complete 15-pair coverage"
            else:
                reason = ""
            coverage_rows.append(
                {
                    "list": list_name,
                    "critical_lure": critical_lure,
                    "space": space_name,
                    "published_candidate_vocabulary": len(published_lures),
                    "studied_words": len(studied_words),
                    "candidates_excluded_because_studied": len(published_lures) - len(pool),
                    "candidate_count_after_studied_exclusion": len(pool),
                    "fully_scoreable_candidates": len(scoreable),
                    "critical_lure_eligible": critical_eligible,
                    "list_eligible": list_eligible,
                    "exclusion_reason": reason,
                }
            )
            candidate_sets[(space_name, list_name)] = frozenset(scoreable)

            if not list_eligible:
                ranking_rows.append(
                    {
                        "list": list_name,
                        "space": space_name,
                        "candidate": critical_lure,
                        "score": np.nan,
                        "rank": np.nan,
                        "rank_min": np.nan,
                        "rank_max": np.nan,
                        "tie_count": np.nan,
                        "critical_lure": True,
                        "candidate_count": len(scoreable),
                        "candidate_eligible": critical_eligible,
                        "list_eligible": False,
                        "fold_id": "fixed_scorer_no_fit",
                        "exclusion_reason": reason,
                    }
                )
                list_rows.append(
                    {
                        "list": list_name,
                        "space": space_name,
                        "eligible": False,
                        "candidate_count": len(scoreable),
                        "critical_lure_rank": np.nan,
                        "top1": np.nan,
                        "top3": np.nan,
                        "top5": np.nan,
                        "reciprocal_rank": np.nan,
                        "tie_aware_top1": np.nan,
                        "has_any_tie": np.nan,
                        "critical_lure_tied": np.nan,
                    }
                )
                continue

            scores = {
                candidate: _score_candidate(space, studied_words, candidate)
                for candidate in scoreable
            }
            ordered = sorted(scores, key=lambda candidate: (-scores[candidate], candidate.casefold()))
            score_counts = Counter(scores.values())
            score_rank_min = {}
            score_rank_max = {}
            for rank, candidate in enumerate(ordered, start=1):
                score = scores[candidate]
                score_rank_min.setdefault(score, rank)
                score_rank_max[score] = rank
            for rank, candidate in enumerate(ordered, start=1):
                score = scores[candidate]
                ranking_rows.append(
                    {
                        "list": list_name,
                        "space": space_name,
                        "candidate": candidate,
                        "score": score,
                        "rank": rank,
                        "rank_min": score_rank_min[score],
                        "rank_max": score_rank_max[score],
                        "tie_count": score_counts[score],
                        "critical_lure": normalize_word(candidate)
                        == normalize_word(critical_lure),
                        "candidate_count": len(ordered),
                        "candidate_eligible": True,
                        "list_eligible": True,
                        "fold_id": "fixed_scorer_no_fit",
                        "exclusion_reason": "",
                    }
                )
            critical_rank = ordered.index(critical_lure) + 1
            critical_score = scores[critical_lure]
            top_tie = score_rank_min[critical_score] == 1
            list_rows.append(
                {
                    "list": list_name,
                    "space": space_name,
                    "eligible": True,
                    "candidate_count": len(ordered),
                    "critical_lure_rank": critical_rank,
                    "top1": float(critical_rank <= 1),
                    "top3": float(critical_rank <= 3),
                    "top5": float(critical_rank <= 5),
                    "reciprocal_rank": 1.0 / critical_rank,
                    "tie_aware_top1": (
                        1.0 / score_counts[critical_score] if top_tie else 0.0
                    ),
                    "has_any_tie": any(count > 1 for count in score_counts.values()),
                    "critical_lure_tied": score_counts[critical_score] > 1,
                }
            )

    coverage = pd.DataFrame.from_records(coverage_rows)
    ranking = pd.DataFrame.from_records(ranking_rows)
    list_metrics = pd.DataFrame.from_records(list_rows)
    common_lists = []
    for list_name, _ in grouped:
        eligible = all(
            bool(
                coverage.loc[
                    (coverage["space"] == space) & (coverage["list"] == list_name),
                    "list_eligible",
                ].iloc[0]
            )
            for space in NON_BAS_SPACES
        )
        if eligible:
            sets = [candidate_sets[(space, list_name)] for space in NON_BAS_SPACES]
            if not all(candidate_set == sets[0] for candidate_set in sets[1:]):
                raise ValueError("Four-space common candidate sets differ")
            common_lists.append(list_name)
    coverage["four_space_common_list"] = coverage["list"].isin(common_lists)
    ranking["four_space_common_list"] = ranking["list"].isin(common_lists)
    list_metrics["four_space_common_list"] = list_metrics["list"].isin(common_lists)
    return ranking, coverage, list_metrics, tuple(sorted(common_lists))


def _uniform_baseline(metric, candidate_counts):
    counts = np.asarray(candidate_counts, dtype=int)
    if metric in ("top1", "tie_aware_top1"):
        return 1.0 / counts
    if metric == "top3":
        return np.minimum(3, counts) / counts
    if metric == "top5":
        return np.minimum(5, counts) / counts
    if metric == "mean_reciprocal_rank":
        return np.asarray(
            [sum(1.0 / rank for rank in range(1, count + 1)) / count for count in counts]
        )
    raise ValueError(metric)


def build_identification_metrics(
    list_metrics,
    common_lists,
    *,
    n_resamples=DEFAULT_RESAMPLES,
    seed=DEFAULT_SEED,
):
    rows = []
    distributions = {}
    baseline_distributions = {}
    common_indices = resample_indices(
        len(common_lists), n_resamples=n_resamples, seed=seed
    )
    metric_columns = {
        "top1": "top1",
        "top3": "top3",
        "top5": "top5",
        "mean_reciprocal_rank": "reciprocal_rank",
        "tie_aware_top1": "tie_aware_top1",
    }
    for support_type in (
        "primary_four_space_common",
        "secondary_space_specific",
    ):
        for space_number, space in enumerate(ORDER):
            if space == "bas":
                for metric in metric_columns:
                    rows.append(
                        {
                            "analysis": "within_list_identification",
                            "support_type": support_type,
                            "space": space,
                            "comparison_space": "",
                            "score_type": "fixed_candidate_ranking",
                            "metric": metric,
                            "estimate": np.nan,
                            "ci_low": np.nan,
                            "ci_high": np.nan,
                            "bootstrap_resamples": n_resamples,
                            "undefined_bootstrap": n_resamples,
                            "undefined_bootstrap_frequency": 1.0,
                            "n_lists": 0,
                            "n_candidates_min": np.nan,
                            "n_candidates_max": np.nan,
                            "baseline_estimate": np.nan,
                            "baseline_ci_low": np.nan,
                            "baseline_ci_high": np.nan,
                            "n_unique_predictions": np.nan,
                            "n_tied_predictions": np.nan,
                            "zero_slope_folds": np.nan,
                            "lists_with_any_candidate_tie": np.nan,
                            "critical_lure_tie_count": np.nan,
                            "status": "unavailable_answer_indexed_bas_coverage",
                            "interpretation": "BAS cannot rank a label-independent candidate set",
                            "interval_method": "not estimable",
                        }
                    )
                continue

            subset = list_metrics[
                (list_metrics["space"] == space) & list_metrics["eligible"]
            ].copy()
            if support_type.startswith("primary"):
                subset = subset[subset["list"].isin(common_lists)]
            subset = subset.sort_values("list")
            indices = (
                common_indices
                if support_type.startswith("primary")
                else resample_indices(
                    len(subset),
                    n_resamples=n_resamples,
                    seed=seed + 200 + space_number,
                )
            )
            candidate_counts = subset["candidate_count"].to_numpy(dtype=int)
            for metric, column in metric_columns.items():
                values = subset[column].to_numpy(dtype=float)
                baseline = _uniform_baseline(metric, candidate_counts)
                distribution = values[indices].mean(axis=1)
                baseline_distribution = baseline[indices].mean(axis=1)
                distributions[(support_type, space, metric)] = distribution
                baseline_distributions[(support_type, space, metric)] = baseline_distribution
                interval = interval_summary(distribution)
                baseline_interval = interval_summary(baseline_distribution)
                rows.append(
                    {
                        "analysis": "within_list_identification",
                        "support_type": support_type,
                        "space": space,
                        "comparison_space": "",
                        "score_type": "fixed_candidate_ranking",
                        "metric": metric,
                        "estimate": float(values.mean()),
                        **interval,
                        "n_lists": len(subset),
                        "n_candidates_min": int(candidate_counts.min()),
                        "n_candidates_max": int(candidate_counts.max()),
                        "baseline_estimate": float(baseline.mean()),
                        "baseline_ci_low": baseline_interval["ci_low"],
                        "baseline_ci_high": baseline_interval["ci_high"],
                        "n_unique_predictions": np.nan,
                        "n_tied_predictions": np.nan,
                        "zero_slope_folds": np.nan,
                        "lists_with_any_candidate_tie": int(subset["has_any_tie"].sum()),
                        "critical_lure_tie_count": int(
                            subset["critical_lure_tied"].sum()
                        ),
                        "status": "available",
                        "interpretation": (
                            "alphabetical candidate tie-break independent of critical-lure label"
                            if metric != "tie_aware_top1"
                            else "expected top-1 credit under random resolution of a top-score tie"
                        ),
                        "interval_method": "paired list bootstrap of fixed, unfitted rankings",
                    }
                )

    for first_number, first in enumerate(NON_BAS_SPACES):
        for second in NON_BAS_SPACES[first_number + 1 :]:
            for metric in ("top1", "mean_reciprocal_rank"):
                key_a = ("primary_four_space_common", first, metric)
                key_b = ("primary_four_space_common", second, metric)
                difference = distributions[key_a] - distributions[key_b]
                estimate_a = next(
                    row["estimate"]
                    for row in rows
                    if row["support_type"] == "primary_four_space_common"
                    and row["space"] == first
                    and row["metric"] == metric
                )
                estimate_b = next(
                    row["estimate"]
                    for row in rows
                    if row["support_type"] == "primary_four_space_common"
                    and row["space"] == second
                    and row["metric"] == metric
                )
                rows.append(
                    {
                        "analysis": "within_list_paired_comparison",
                        "support_type": "primary_four_space_common",
                        "space": first,
                        "comparison_space": second,
                        "score_type": "fixed_candidate_ranking",
                        "metric": f"difference_{metric}",
                        "estimate": estimate_a - estimate_b,
                        **interval_summary(difference),
                        "n_lists": len(common_lists),
                        "n_candidates_min": np.nan,
                        "n_candidates_max": np.nan,
                        "baseline_estimate": np.nan,
                        "baseline_ci_low": np.nan,
                        "baseline_ci_high": np.nan,
                        "n_unique_predictions": np.nan,
                        "n_tied_predictions": np.nan,
                        "zero_slope_folds": np.nan,
                        "lists_with_any_candidate_tie": np.nan,
                        "critical_lure_tie_count": np.nan,
                        "status": "available",
                        "interpretation": f"paired difference: {first} minus {second}",
                        "interval_method": "paired list bootstrap on identical 51-list resamples",
                    }
                )
    return rows


def comparison_figure(metrics, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    across = metrics[
        (metrics["analysis"] == "across_list_ranking")
        & (metrics["support_type"] == "primary_five_space_common")
        & (metrics["score_type"] == "heldout_prediction")
        & (metrics["metric"] == "spearman_rho")
    ].set_index("space")
    within = metrics[
        (metrics["analysis"] == "within_list_identification")
        & (metrics["support_type"] == "primary_four_space_common")
        & (metrics["metric"] == "top1")
    ].set_index("space")
    colors = ["#355C7D", "#6C5B7B", "#C06C84", "#F67280", "#2A9D8F"]
    x = np.arange(len(ORDER))
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "svg.hashsalt": "drm-task-d",
        }
    ):
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
        values = across.loc[list(ORDER), "estimate"].to_numpy(dtype=float)
        low = across.loc[list(ORDER), "ci_low"].to_numpy(dtype=float)
        high = across.loc[list(ORDER), "ci_high"].to_numpy(dtype=float)
        axes[0].bar(x, values, color=colors, width=0.7)
        axes[0].errorbar(
            x,
            values,
            yerr=np.vstack([values - low, high - values]),
            fmt="none",
            color="black",
            capsize=4,
            linewidth=1,
        )
        axes[0].axhline(0, color="black", linewidth=0.8)
        across_labels = [SPACE_LABELS[name] for name in ORDER]
        across_labels[-1] += "*"
        axes[0].set(
            title=(
                "Across-list false-recall ranking\n"
                "*Phonology is a training-mean fallback artifact"
            ),
            ylabel="LOO prediction Spearman ρ (95% bootstrap CI)",
            xticks=x,
            xticklabels=across_labels,
            ylim=(-1, 1),
        )
        axes[0].tick_params(axis="x", rotation=30)
        phonological_zero_folds = int(
            across.loc["phonological", "zero_slope_folds"]
        )
        axes[0].text(
            x[-1],
            -0.88,
            f"{phonological_zero_folds}/51\nzero-slope\nfolds",
            ha="center",
            va="center",
            color="white",
            fontsize=9,
        )

        non_bas_x = x[1:]
        within_values = within.loc[list(NON_BAS_SPACES), "estimate"].to_numpy(dtype=float)
        within_low = within.loc[list(NON_BAS_SPACES), "ci_low"].to_numpy(dtype=float)
        within_high = within.loc[list(NON_BAS_SPACES), "ci_high"].to_numpy(dtype=float)
        axes[1].bar(non_bas_x, within_values, color=colors[1:], width=0.7)
        axes[1].errorbar(
            non_bas_x,
            within_values,
            yerr=np.vstack([within_values - within_low, within_high - within_values]),
            fmt="none",
            color="black",
            capsize=4,
            linewidth=1,
        )
        random_top1 = float(
            within.loc[NON_BAS_SPACES[0], "baseline_estimate"]
        )
        axes[1].axhline(
            random_top1,
            color="#555555",
            linestyle="--",
            linewidth=1,
            label=f"Uniform random ≈ {random_top1:.3f}",
        )
        axes[1].text(0, 0.03, "BAS\nN/A", ha="center", va="bottom", color="#555555")
        for position, value in zip(non_bas_x, within_values):
            count = int(round(value * 51))
            axes[1].text(
                position,
                value - 0.055 if value > 0.15 else value + 0.025,
                f"{count}/51",
                ha="center",
                va="center" if value > 0.15 else "bottom",
                color="white" if value > 0.15 else "black",
                fontsize=9,
                fontweight="bold",
            )
        axes[1].set(
            title=(
                "Within-list closed-set critical-lure identification\n"
                "55 published-lure vocabulary · fixed scorer"
            ),
            ylabel="Top-1 accuracy (95% bootstrap CI)",
            xticks=x,
            xticklabels=[SPACE_LABELS[name] for name in ORDER],
            ylim=(0, 1),
        )
        axes[1].tick_params(axis="x", rotation=30)
        axes[1].legend(loc="upper right", frameon=False)
        fig.suptitle(
            "Different questions: ranking list susceptibility vs. identifying the lure",
            fontsize=13,
        )
        fig.savefig(
            output / "task_d_comparison.png",
            dpi=300,
            metadata={"Software": "drm-similarity-memory"},
        )
        svg_path = output / "task_d_comparison.svg"
        fig.savefig(svg_path, metadata={"Date": None})
        svg_text = svg_path.read_text(encoding="utf-8")
        svg_path.write_text(
            "\n".join(line.rstrip() for line in svg_text.splitlines()) + "\n",
            encoding="utf-8",
        )
        plt.close(fig)


def _format_interval(row):
    return f"{row.estimate:.3f} [{row.ci_low:.3f}, {row.ci_high:.3f}]"


def _format_accuracy(row):
    count = int(round(row.estimate * row.n_lists))
    return (
        f"{count}/{int(row.n_lists)} ({100 * row.estimate:.1f}%) "
        f"[{100 * row.ci_low:.1f}%, {100 * row.ci_high:.1f}%]"
    )


def _paired_difference(metrics, first, second, metric):
    rows = metrics[
        (metrics.analysis == "within_list_paired_comparison")
        & (metrics.metric == metric)
        & (
            ((metrics.space == first) & (metrics.comparison_space == second))
            | ((metrics.space == second) & (metrics.comparison_space == first))
        )
    ]
    if len(rows) != 1:
        raise ValueError(f"Expected one paired comparison for {first}, {second}, {metric}")
    row = rows.iloc[0]
    if row.space == first:
        return float(row.estimate), float(row.ci_low), float(row.ci_high)
    return -float(row.estimate), -float(row.ci_high), -float(row.ci_low)


def write_report(metrics, predictions, support, coverage, common_lists, output, seed):
    across_all = metrics[
        (metrics.analysis == "across_list_ranking")
        & (metrics.support_type == "primary_five_space_common")
    ]
    across = across_all[
        (across_all.score_type == "heldout_prediction")
        & (across_all.metric == "spearman_rho")
    ].set_index("space")
    within = metrics[
        (metrics.analysis == "within_list_identification")
        & (metrics.support_type == "primary_four_space_common")
        & (metrics.metric.isin(["top1", "mean_reciprocal_rank"]))
        & (metrics.space != "bas")
    ]
    complete_counts = {name: int(support[name].sum()) for name in ORDER}
    exclusions = {
        name: sorted(support.index[~support[name]]) for name in ORDER
    }
    across_lines = []
    for name in ORDER:
        prediction_spearman = across.loc[name]
        prediction_kendall = across_all[
            (across_all.space == name)
            & (across_all.score_type == "heldout_prediction")
            & (across_all.metric == "kendall_tau_b")
        ].iloc[0]
        raw_spearman = across_all[
            (across_all.space == name)
            & (across_all.score_type == "fixed_echo_score")
            & (across_all.metric == "spearman_rho")
        ].iloc[0]
        across_lines.append(
            f"| {SPACE_LABELS[name]} | {_format_interval(prediction_spearman)} | "
            f"{_format_interval(prediction_kendall)} | {_format_interval(raw_spearman)} | "
            f"{int(prediction_spearman.n_lists)} | "
            f"{int(prediction_spearman.zero_slope_folds)} | "
            f"{'**training-mean fallback artifact**' if name == 'phonological' else ''} |"
        )
    within_lines = []
    for name in NON_BAS_SPACES:
        top1 = within[(within.space == name) & (within.metric == "top1")].iloc[0]
        top3 = metrics[
            (metrics.analysis == "within_list_identification")
            & (metrics.support_type == "primary_four_space_common")
            & (metrics.space == name)
            & (metrics.metric == "top3")
        ].iloc[0]
        top5 = metrics[
            (metrics.analysis == "within_list_identification")
            & (metrics.support_type == "primary_four_space_common")
            & (metrics.space == name)
            & (metrics.metric == "top5")
        ].iloc[0]
        mrr = within[
            (within.space == name) & (within.metric == "mean_reciprocal_rank")
        ].iloc[0]
        within_lines.append(
            f"| {SPACE_LABELS[name]} | {_format_accuracy(top1)} | "
            f"{_format_accuracy(top3)} | {_format_accuracy(top5)} | "
            f"{_format_interval(mrr)} | "
            f"{int(top1.n_lists)} | "
            f"{int(top1.n_candidates_min)}–{int(top1.n_candidates_max)} |"
        )
    phonology_predictions = predictions[
        (predictions.support_type == "primary_five_space_common")
        & (predictions.space == "phonological")
        & predictions.included
    ]
    phonology_zero = phonology_predictions.zero_slope.astype(bool)
    phonology_matches = (
        phonology_predictions.heldout_prediction
        == phonology_predictions.training_mean_prediction
    )
    if int(phonology_zero.sum()) != 50 or not phonology_matches[phonology_zero].all():
        raise ValueError("Phonology fallback audit changed")
    prediction_benchmark_rho = _rank_correlation(
        phonology_predictions.heldout_prediction,
        phonology_predictions.training_mean_prediction,
        "spearman_rho",
    )
    benchmark_outcome_rho = _rank_correlation(
        phonology_predictions.training_mean_prediction,
        phonology_predictions.observed_false_recall,
        "spearman_rho",
    )
    studied_exclusions = int(
        coverage.loc[
            (coverage.space == NON_BAS_SPACES[0]) & coverage.four_space_common_list,
            "candidates_excluded_because_studied",
        ].sum()
    )
    glove_transformer = _paired_difference(
        metrics, "glove", "transformer", "difference_top1"
    )
    glove_lsa = _paired_difference(metrics, "glove", "lsa", "difference_top1")
    bootstrap_resamples = int(metrics["bootstrap_resamples"].max())
    phonology_prediction = across.loc["phonological"]
    phonology_raw = across_all[
        (across_all.space == "phonological")
        & (across_all.score_type == "fixed_echo_score")
        & (across_all.metric == "spearman_rho")
    ].iloc[0]
    text = f"""# Task D: Critical-lure ranking and identification

## Scope and data audit

This analysis answers two different questions. **Across-list ranking** asks which DRM lists a similarity space predicts will have higher published critical-lure false recall. **Within-list identification** asks whether a fixed scorer selects the published critical lure from a specified set of unstudied candidates. Success on the first task is not item-level lure identification.

The authoritative stimuli are the 55 lists and 825 studied-word rows in `data/v1.0/appendix_a.csv`; every list has positions 1–15 exactly once. The authoritative outcome is `false_recall` in `data/v1.0/appendix_b.csv`, the verified transcription of Roediger, Watson, McDermott, and Gallo (2001), Appendix B. Appendix B contains 55 unique critical lures and 55 finite false-recall rates. The release checksum was verified before analysis.

Complete-list counts were BAS {complete_counts['bas']}, LSA {complete_counts['lsa']}, GloVe {complete_counts['glove']}, DistilBERT {complete_counts['transformer']}, and phonology {complete_counts['phonological']}. The dynamically recomputed five-space intersection is **{int(support.all(axis=1).sum())} lists**. Exclusions are Army, Citizen, City, and Rubber: Army/Citizen/City are incomplete in LSA, GloVe, and phonology; Rubber is incomplete in phonology. No missing similarities were set to zero, partially summed, or adjusted by 15/k. Space-specific secondary samples use {complete_counts['bas']}, {complete_counts['lsa']}, {complete_counts['glove']}, {complete_counts['transformer']}, and {complete_counts['phonological']} lists, respectively.

## Confidence intervals

All reported 95% intervals are nonparametric percentile intervals from **{bootstrap_resamples:,} list-level resamples with replacement**, using fixed seed **{seed}** and the 2.5th and 97.5th percentiles. Spaces on common support use the same resampled list indices, including the reported top-1 differences; these are paired intervals. The intervals are pointwise and are not adjusted for multiple comparisons. For held-out prediction correlations, the bootstrap conditions on the saved out-of-fold predictions and does **not** refit calibration, so it captures list-sampling variation in the reported correlation but not all calibration-training uncertainty. Undefined bootstrap correlations and their frequencies are retained in `ranking_metrics.csv` rather than silently discarded.

## Across-list ranking

For every complete list and space, the fixed score is `E = sum_i s(c, w_i)^3` over exactly 15 studied words. Cubing preserves negative cosine similarities. BAS uses the project direction `BAS(studied word → lure)`. Leave-one-list-out (LOO) calibration fits `y_hat = a + bE`, with `b >= 0`, on the other lists only. A negative unconstrained slope becomes zero with the training mean as intercept; predictions are not clipped. The table reports the requested primary Spearman correlation between held-out predictions and observed false recall, with a list-bootstrap 95% interval; Kendall tau-b, fixed-score associations, the LOO training-mean benchmark, prediction ties, and fold details are in `ranking_metrics.csv` and `list_lure_predictions.csv`.

| Space | LOO Spearman ρ [95% CI] | LOO Kendall τ-b [95% CI] | Fixed-echo Spearman ρ [95% CI] | N | Zero-slope folds | Flag |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
{chr(10).join(across_lines)}

The phonological calibration collapsed to the nonnegative-slope fallback in **50 of 51 folds**. Its saved prediction equals the saved LOO training-mean benchmark exactly in all 50 zero-slope folds; only the Health fold has a positive slope. Across all 51 lists, phonological predictions correlate {prediction_benchmark_rho:.3f} with that benchmark, while the benchmark itself correlates {benchmark_outcome_rho:.3f} with the held-out outcomes. An intercept-only LOO prediction is the mean of all *other* outcomes, so this produces the mechanically negative **{phonology_prediction.estimate:.3f}** prediction correlation. It is explicitly flagged as a **training-mean fallback artifact**, not evidence of meaningful inverse prediction. The unfitted phonological echo has a separate raw association of **{_format_interval(phonology_raw)}**, which provides no evidence of a stable monotonic relationship.

## Within-list closed-set identification

The candidate vocabulary is fixed before scoring as the **55 unique published critical lures** across the norms. For each target list, any candidate that appears among that list's 15 studied words is removed; this removed {studied_exclusions} list-candidate occurrences across the 51 common lists. The target answer is never added separately. This is a **closed-set identification benchmark among known published candidates**, not unrestricted generation and not validation on arbitrary intrusion words.

A five-space shared benchmark is unavailable because published BAS is not an arbitrary association matrix: it contains the 15 studied-word → known-lure values for each list. Consequently, each list has exactly one fully BAS-scoreable candidate—the published answer itself. Treating that answer-indexed singleton as a candidate pool would manufacture 100% accuracy, so BAS identification is reported as **unavailable (NA), not zero accuracy**. The remaining four spaces were verified to use the identical set of **{len(common_lists)} eligible lists** and, within every list, identical candidate identities. Their larger space-specific samples are LSA 52, GloVe 52, DistilBERT 55, and phonology 51 lists.

Candidates are ranked by fixed cubic echo with **no learned identification parameters**. Holding out a list therefore does not train, tune, or change the scorer; it only designates the list being evaluated. Positive affine calibration cannot change candidate order, while a zero slope would make every candidate tie and is not used for identification. Primary ties are resolved alphabetically, a rule independent of the target label, and the same rule is used for every space. Semantic spaces had no tied critical lures; phonology had 13 tied critical-lure scores, so `tie_aware_top1` reports expected top-1 credit under random resolution of a top-score tie. Uniform-random baselines use each list's actual candidate count: `1/N` for top-1, `min(k,N)/N` for top-k, and `H_N/N` for mean reciprocal rank.

| Space | Top-1 [95% CI] | Top-3 | Top-5 | MRR [95% CI] | N lists | Candidates/list |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(within_lines)}

Top-3, top-5, tie-aware top-1, random baselines, tie counts, and paired four-space comparisons are in `ranking_metrics.csv`. `candidate_rankings.csv` reports every scored candidate plus an explicit critical-lure placeholder for every ineligible list; `candidate_coverage.csv` reports candidate counts and critical-lure eligibility for every list and space.

### Paired top-1 comparisons

Using the same {bootstrap_resamples:,} resampled 51-list indices for both spaces, GloVe minus DistilBERT is **{100 * glove_transformer[0]:.1f} percentage points [95% CI {100 * glove_transformer[1]:.1f}, {100 * glove_transformer[2]:.1f}]**. This interval includes zero, so GloVe should not be described as reliably better than DistilBERT merely because its point estimate is higher. GloVe minus LSA is **{100 * glove_lsa[0]:.1f} percentage points [95% CI {100 * glove_lsa[1]:.1f}, {100 * glove_lsa[2]:.1f}]**; this paired interval excludes zero for this prespecified closed-set sample, but it does not establish superiority for unrestricted lure generation or arbitrary intrusions.

## Files and limitations

- `list_lure_predictions.csv`: coverage, echo scores, LOO folds, calibration, held-out predictions, and the training-mean benchmark.
- `candidate_rankings.csv`: candidate scores, ranks, tie ranges, critical-lure flags, eligibility, and candidate totals.
- `candidate_coverage.csv`: per-list audit of the fixed vocabulary, studied-word exclusions, scoreable candidates, and answer eligibility.
- `ranking_metrics.csv`: point estimates, 5,000-resample intervals, support, baselines, ties, zero-slope folds, undefined-bootstrap counts, and paired differences.
- `task_d_comparison.png` / `.svg`: the five-space across-list result beside the four-space identification result.
- `provenance.json`: fixed seed, analysis definitions, package versions, hashes, and exclusions.

The identification vocabulary comes from the same published norms that define the answers, so it is easier and narrower than open-vocabulary retrieval. No claim is made about arbitrary intrusions because no observed intrusion outcomes are used. BAS identification is blocked by unavailable cross-candidate association data, not by model performance. The simple list bootstrap does not model uncertainty in the pretrained representations or published criterion values, and the conditional LOO intervals do not include calibration-refitting uncertainty.

## Plain-language interpretation

Across-list prediction asks, “Which study lists are likely to cause **more** false recall than other lists?” Within-list identification asks, “Given these studied words and this fixed menu of possible lures, **which unstudied word** is the published lure?” The first ranks lists using each list's already known lure as the probe; the second ranks candidate words within a list. They are distinct abilities, and evidence for one should not be described as evidence for the other.
"""
    (output / "TASK_D.md").write_text(text, encoding="utf-8")


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(
    output=DEFAULT_OUTPUT,
    *,
    n_resamples=DEFAULT_RESAMPLES,
    seed=DEFAULT_SEED,
):
    subprocess.run(
        [
            str(ROOT / ".venv/bin/python"),
            str(ROOT / "tools/verify_checksums.py"),
            str(ROOT / "data/v1.0/SHA256SUMS"),
        ],
        check=True,
    )
    pairs = load_pairs()
    spaces = load_support_spaces()
    echoes, _, support = build_list_echo_table(pairs, spaces)
    predictions, across_rows, _ = build_across_list_analysis(
        echoes, support, n_resamples=n_resamples, seed=seed
    )
    rankings, coverage, identification_lists, common_lists = build_candidate_analysis(
        pairs, spaces
    )
    identification_rows = build_identification_metrics(
        identification_lists,
        common_lists,
        n_resamples=n_resamples,
        seed=seed,
    )
    metrics = pd.DataFrame.from_records(across_rows + identification_rows)
    metrics["zero_slope_frequency"] = np.where(
        (metrics["analysis"] == "across_list_ranking")
        & metrics["n_lists"].gt(0)
        & metrics["zero_slope_folds"].notna(),
        metrics["zero_slope_folds"] / metrics["n_lists"],
        np.nan,
    )
    metrics["artifact_flag"] = ""
    fallback = (
        (metrics["analysis"] == "across_list_ranking")
        & (metrics["score_type"] == "heldout_prediction")
        & metrics["zero_slope_folds"].gt(0)
    )
    metrics.loc[fallback, "artifact_flag"] = metrics.loc[fallback].apply(
        lambda row: (
            "training_mean_fallback_artifact:"
            f"{int(row.zero_slope_folds)}_of_{int(row.n_lists)}_folds"
        ),
        axis=1,
    )
    benchmark = (
        (metrics["analysis"] == "across_list_ranking")
        & (metrics["score_type"] == "training_mean_benchmark")
    )
    metrics.loc[benchmark, "artifact_flag"] = "diagnostic_training_mean_benchmark"
    unavailable = metrics["status"].str.startswith("unavailable", na=False)
    metrics.loc[unavailable, "artifact_flag"] = "unavailable_not_zero_accuracy"
    metrics = metrics.sort_values(
        ["analysis", "support_type", "metric", "space", "comparison_space"]
    ).reset_index(drop=True)

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(
        output / "list_lure_predictions.csv",
        index=False,
        float_format="%.17g",
        na_rep="NA",
    )
    rankings.to_csv(
        output / "candidate_rankings.csv",
        index=False,
        float_format="%.17g",
        na_rep="NA",
    )
    coverage.to_csv(output / "candidate_coverage.csv", index=False, na_rep="NA")
    metrics.to_csv(
        output / "ranking_metrics.csv",
        index=False,
        float_format="%.17g",
        na_rep="NA",
    )
    comparison_figure(metrics, output)
    write_report(metrics, predictions, support, coverage, common_lists, output, seed)

    source_paths = [
        *SUPPORT_INPUT_PATHS,
        ROOT / "data/v1.0/SHA256SUMS",
        ROOT / "models/SPEC.md",
        ROOT / "models/echo.py",
        ROOT / "models/global_matching.py",
        ROOT / "models/support.py",
        ROOT / "eval/cross_validation.py",
        ROOT / "eval/bootstrap.py",
        ROOT / "experiments/lure_ranking.py",
    ]
    provenance = {
        "analysis": "Task D: across-list ranking and closed-set lure identification",
        "bootstrap": {
            "confidence_interval": "percentile 95%",
            "resamples": n_resamples,
            "seed": seed,
            "unit": "DRM list",
            "heldout_prediction_intervals": (
                "conditional on existing OOF predictions; calibration not refit"
            ),
        },
        "calibration": (
            "LOO training-only nonnegative-slope affine fit; negative slope or "
            "constant echo gives slope zero and training-mean intercept; no clipping"
        ),
        "candidate_pool": (
            "55 unique published critical lures fixed globally; target-list studied "
            "words excluded; no answer added"
        ),
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "command": ".venv/bin/python -m experiments.lure_ranking",
        "common_identification_lists": list(common_lists),
        "common_identification_spaces": list(NON_BAS_SPACES),
        "complete_list_counts": {
            space: int(support[space].sum()) for space in ORDER
        },
        "five_space_common_lists": sorted(support.index[support.all(axis=1)]),
        "identification_tie_rule": (
            "descending echo, then alphabetical candidate; tie-aware top1 uses "
            "expected credit under random top-tie resolution"
        ),
        "packages": {
            name: importlib.metadata.version(name)
            for name in ["numpy", "pandas", "scipy", "matplotlib"]
        },
        "similarity": (
            "fixed cubic echo over 15 native scores; BAS direction studied word to lure; "
            "negative similarities retained"
        ),
        "source": (
            "data/v1.0/appendix_b.csv:false_recall; Roediger et al. (2001) Appendix B"
        ),
        "hashes": {
            str(path.relative_to(ROOT)): _sha256(path) for path in source_paths
        },
    }
    (output / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--bootstrap-resamples", type=int, default=DEFAULT_RESAMPLES)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    if args.bootstrap_resamples < DEFAULT_RESAMPLES:
        raise ValueError("Task D requires at least 5,000 bootstrap resamples")
    metrics = run(
        args.output_dir,
        n_resamples=args.bootstrap_resamples,
        seed=args.seed,
    )
    selected = metrics[
        ((metrics.analysis == "across_list_ranking") & (metrics.metric == "spearman_rho"))
        | ((metrics.analysis == "within_list_identification") & (metrics.metric == "top1"))
    ]
    print(selected.to_string(index=False))


if __name__ == "__main__":
    main()
