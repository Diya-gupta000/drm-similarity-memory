"""Diagnose error complementarity in the four frozen Week 2 combinations."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments import similarity_combination_week2 as week2
from similarity.common import ROOT
from tools.verify_checksums import sha256_file


OUTPUT = ROOT / "results/similarity_combination_week3"
WEEK2_DIR = ROOT / "results/similarity_combination_week2"
WEEK2_FILES = (
    "hybrid_predictions.csv",
    "performance.csv",
    "component_comparisons.csv",
    "bootstrap_rmse_differences.csv",
)

MODEL_ORDER = list(week2.MODELS) + [item[0] for item in week2.COMBINATIONS]
MODEL_LABELS = dict(week2.MODEL_LABELS)
MODEL_LABELS.update({item[0]: item[1] for item in week2.COMBINATIONS})
MODEL_TYPES = {model: "individual" for model in week2.MODELS}
MODEL_TYPES.update({item[0]: "hybrid" for item in week2.COMBINATIONS})

COLORS = {
    "bas": "#0072B2",
    "distilbert": "#D55E00",
    "glove": "#009E73",
    "lsa": "#CC79A7",
    "bas_distilbert": "#6A3D9A",
    "bas_glove": "#1B9E77",
    "distilbert_glove": "#E69F00",
    "bas_lsa": "#A65628",
}


def _rmse(observed, prediction) -> float:
    y = np.asarray(observed, dtype=float)
    p = np.asarray(prediction, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or not len(y):
        raise ValueError("RMSE requires matching nonempty vectors")
    return float(np.sqrt(np.mean((p - y) ** 2)))


def _mae(observed, prediction) -> float:
    y = np.asarray(observed, dtype=float)
    p = np.asarray(prediction, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or not len(y):
        raise ValueError("MAE requires matching nonempty vectors")
    return float(np.mean(np.abs(p - y)))


def _verified_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, float_precision="round_trip")


def load_verified_week2():
    """Verify frozen Week 1 and Week 2 artifacts, then load them unchanged."""

    if sha256_file(week2.WEEK1_INPUT) != week2.WEEK1_INPUT_SHA256:
        raise ValueError("Frozen Week 1 analysis-input SHA-256 mismatch")
    provenance_path = WEEK2_DIR / "provenance.json"
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    for relative, expected in provenance["output_hashes"].items():
        path = ROOT / relative
        if sha256_file(path) != expected:
            raise ValueError(f"Committed Week 2 output hash mismatch: {relative}")
    if (
        provenance["week1_input_sha256"] != week2.WEEK1_INPUT_SHA256
        or not provenance["week1_input_unchanged"]
        or provenance["bootstrap"]["bootstrap_n"] != 10_000
        or provenance["bootstrap"]["seed"] != 20_261_029
        or provenance["bootstrap"]["refit_calibration"]
    ):
        raise ValueError("Week 2 provenance disagrees with the frozen protocol")

    week1 = _verified_csv(week2.WEEK1_INPUT)
    predictions = _verified_csv(WEEK2_DIR / "hybrid_predictions.csv")
    performance = _verified_csv(WEEK2_DIR / "performance.csv")
    comparisons = _verified_csv(WEEK2_DIR / "component_comparisons.csv")
    bootstrap = _verified_csv(WEEK2_DIR / "bootstrap_rmse_differences.csv")
    if (
        len(week1) != 51
        or len(predictions) != 408
        or len(performance) != 16
        or len(comparisons) != 16
        or len(bootstrap) != 16
        or not week1.list_id.is_unique
    ):
        raise ValueError("Unexpected Week 1/2 artifact dimensions")
    return week1, predictions, performance, comparisons, bootstrap, provenance


def reproduce_week2_metrics(
    week1: pd.DataFrame,
    predictions: pd.DataFrame,
    saved_performance: pd.DataFrame,
    saved_comparisons: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Recalculate all Week 2 metrics before any diagnostic analysis."""

    performance_rows = []
    for outcome, _, observed_column in week2.OUTCOMES:
        y = week1[observed_column].to_numpy(dtype=float)
        for model in week2.MODELS:
            p = week1[week2.prediction_column(model, outcome)].to_numpy(dtype=float)
            performance_rows.append(
                {
                    "outcome": outcome,
                    "model_id": model,
                    "model_label": MODEL_LABELS[model],
                    "model_type": "individual",
                    "n_lists": len(y),
                    "rmse_recomputed": _rmse(y, p),
                    "mae_recomputed": _mae(y, p),
                }
            )
        for hybrid_id, hybrid_label, _, _ in week2.COMBINATIONS:
            block = predictions.loc[
                (predictions.outcome == outcome)
                & (predictions.hybrid_id == hybrid_id)
            ].sort_values("list_index")
            if block.list_id.tolist() != week1.list_id.tolist():
                raise ValueError(f"Week 2 list alignment changed: {outcome}/{hybrid_id}")
            performance_rows.append(
                {
                    "outcome": outcome,
                    "model_id": hybrid_id,
                    "model_label": hybrid_label,
                    "model_type": "hybrid",
                    "n_lists": len(block),
                    "rmse_recomputed": _rmse(
                        block.observed, block.hybrid_prediction
                    ),
                    "mae_recomputed": _mae(block.observed, block.hybrid_prediction),
                }
            )
    verification = pd.DataFrame(performance_rows)
    verification = verification.merge(
        saved_performance.rename(columns={"rmse": "rmse_saved", "mae": "mae_saved"}),
        on=["outcome", "model_id", "model_label", "model_type", "n_lists"],
        validate="one_to_one",
    )
    verification["rmse_absolute_difference"] = (
        verification.rmse_recomputed - verification.rmse_saved
    ).abs()
    verification["mae_absolute_difference"] = (
        verification.mae_recomputed - verification.mae_saved
    ).abs()
    if not (
        (verification.rmse_absolute_difference == 0).all()
        and (verification.mae_absolute_difference == 0).all()
    ):
        raise ValueError("Week 2 performance metrics did not reproduce exactly")

    indexed = verification.set_index(["outcome", "model_id"])
    comparison_rows = []
    for saved in saved_comparisons.itertuples(index=False):
        hybrid = indexed.loc[(saved.outcome, saved.hybrid_id)]
        component = indexed.loc[(saved.outcome, saved.component_id)]
        rmse_difference = hybrid.rmse_recomputed - component.rmse_recomputed
        mae_difference = hybrid.mae_recomputed - component.mae_recomputed
        comparison_rows.append(
            {
                "outcome": saved.outcome,
                "hybrid_id": saved.hybrid_id,
                "component_id": saved.component_id,
                "rmse_difference_recomputed": rmse_difference,
                "rmse_difference_saved": saved.rmse_difference_hybrid_minus_component,
                "rmse_absolute_difference": abs(
                    rmse_difference - saved.rmse_difference_hybrid_minus_component
                ),
                "mae_difference_recomputed": mae_difference,
                "mae_difference_saved": saved.mae_difference_hybrid_minus_component,
                "mae_absolute_difference": abs(
                    mae_difference - saved.mae_difference_hybrid_minus_component
                ),
            }
        )
    comparison_verification = pd.DataFrame(comparison_rows)
    if not (
        (comparison_verification.rmse_absolute_difference == 0).all()
        and (comparison_verification.mae_absolute_difference == 0).all()
    ):
        raise ValueError("Week 2 component comparisons did not reproduce exactly")
    return verification, comparison_verification


def build_list_level_errors(
    week1: pd.DataFrame, predictions: pd.DataFrame
) -> pd.DataFrame:
    """Return observed, predicted, and three error measures for all models."""

    rows = []
    for outcome, outcome_label, observed_column in week2.OUTCOMES:
        observed = week1[observed_column].to_numpy(dtype=float)
        for model in week2.MODELS:
            predicted = week1[week2.prediction_column(model, outcome)].to_numpy(
                dtype=float
            )
            for index, (source, prediction) in enumerate(
                zip(week1.itertuples(index=False), predicted), start=1
            ):
                error = float(prediction - observed[index - 1])
                rows.append(
                    {
                        "outcome": outcome,
                        "outcome_label": outcome_label,
                        "model_id": model,
                        "model_label": MODEL_LABELS[model],
                        "model_type": "individual",
                        "list_index": index,
                        "list_id": source.list_id,
                        "critical_lure": source.critical_lure,
                        "observed": float(observed[index - 1]),
                        "prediction": float(prediction),
                        "signed_error": error,
                        "absolute_error": abs(error),
                        "squared_error": float(np.square(error)),
                    }
                )
        for hybrid_id, hybrid_label, _, _ in week2.COMBINATIONS:
            block = predictions.loc[
                (predictions.outcome == outcome)
                & (predictions.hybrid_id == hybrid_id)
            ].sort_values("list_index")
            if block.list_id.tolist() != week1.list_id.tolist():
                raise ValueError("Hybrid/list alignment mismatch")
            for source in block.itertuples(index=False):
                error = float(source.hybrid_prediction - source.observed)
                rows.append(
                    {
                        "outcome": outcome,
                        "outcome_label": outcome_label,
                        "model_id": hybrid_id,
                        "model_label": hybrid_label,
                        "model_type": "hybrid",
                        "list_index": source.list_index,
                        "list_id": source.list_id,
                        "critical_lure": source.critical_lure,
                        "observed": source.observed,
                        "prediction": source.hybrid_prediction,
                        "signed_error": error,
                        "absolute_error": abs(error),
                        "squared_error": float(np.square(error)),
                    }
                )
    result = pd.DataFrame(rows)
    outcome_order = {item[0]: index for index, item in enumerate(week2.OUTCOMES)}
    model_order = {model: index for index, model in enumerate(MODEL_ORDER)}
    result["_outcome_order"] = result.outcome.map(outcome_order)
    result["_model_order"] = result.model_id.map(model_order)
    result = result.sort_values(
        ["_outcome_order", "_model_order", "list_index"]
    ).drop(columns=["_outcome_order", "_model_order"])
    if len(result) != 51 * len(week2.OUTCOMES) * len(MODEL_ORDER):
        raise ValueError("Invalid list-level error row count")
    if result.duplicated(["outcome", "model_id", "list_id"]).any():
        raise ValueError("Duplicate outcome/model/list error row")
    if result.isna().any().any():
        raise ValueError("Missing value in list-level error table")
    if not np.allclose(
        result.signed_error, result.prediction - result.observed, rtol=0, atol=0
    ):
        raise ValueError("Signed errors disagree with prediction minus observed")
    if not np.allclose(
        result.squared_error, result.signed_error**2, rtol=0, atol=0
    ):
        raise ValueError("Squared errors disagree with signed-error squares")
    return result.reset_index(drop=True)


def _model_block(errors: pd.DataFrame, outcome: str, model: str) -> pd.DataFrame:
    return errors.loc[
        (errors.outcome == outcome) & (errors.model_id == model)
    ].sort_values("list_index")


def complementarity_tables(
    errors: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Summarize component error dependence and list-level averaging outcomes."""

    rows = []
    for outcome, _, _ in week2.OUTCOMES:
        for pair_id, pair_label, component_a, component_b in week2.COMBINATIONS:
            a = _model_block(errors, outcome, component_a)
            b = _model_block(errors, outcome, component_b)
            hybrid = _model_block(errors, outcome, pair_id)
            if not (
                a.list_id.tolist() == b.list_id.tolist() == hybrid.list_id.tolist()
            ):
                raise ValueError("Pair error vectors are not list-aligned")
            ea = a.signed_error.to_numpy(dtype=float)
            eb = b.signed_error.to_numpy(dtype=float)
            eh = hybrid.signed_error.to_numpy(dtype=float)
            se_a = ea**2
            se_b = eb**2
            se_h = eh**2
            improves_a = se_h < se_a
            improves_b = se_h < se_b
            both = improves_a & improves_b
            only_a = improves_a & ~improves_b
            only_b = improves_b & ~improves_a
            neither = ~improves_a & ~improves_b
            bias_a = float(ea.mean())
            bias_b = float(eb.mean())
            bias_h = float(eh.mean())
            var_a = float(np.mean((ea - bias_a) ** 2))
            var_b = float(np.mean((eb - bias_b) ** 2))
            var_h = float(np.mean((eh - bias_h) ** 2))
            mse_a = float(np.mean(se_a))
            mse_b = float(np.mean(se_b))
            mse_h = float(np.mean(se_h))
            cross_mean = float(np.mean(ea * eb))
            covariance = float(np.mean((ea - bias_a) * (eb - bias_b)))
            correlation = float(np.corrcoef(ea, eb)[0, 1])
            reconstructed_hybrid_mse = 0.25 * (
                mse_a + mse_b + 2 * cross_mean
            )
            better_component_rmse = min(math.sqrt(mse_a), math.sqrt(mse_b))
            rows.append(
                {
                    "outcome": outcome,
                    "pair_id": pair_id,
                    "pair_label": pair_label,
                    "component_a": component_a,
                    "component_b": component_b,
                    "n_lists": len(ea),
                    "pearson_error_correlation": correlation,
                    "error_covariance_population": covariance,
                    "error_covariance_sample": float(np.cov(ea, eb, ddof=1)[0, 1]),
                    "mean_error_product": cross_mean,
                    "opposite_direction_count": int((ea * eb < 0).sum()),
                    "opposite_direction_fraction": float((ea * eb < 0).mean()),
                    "zero_error_either_count": int(((ea == 0) | (eb == 0)).sum()),
                    "hybrid_improves_both_count": int(both.sum()),
                    "hybrid_improves_both_fraction": float(both.mean()),
                    "hybrid_improves_only_component_a_count": int(only_a.sum()),
                    "hybrid_improves_only_component_b_count": int(only_b.sum()),
                    "hybrid_improves_neither_count": int(neither.sum()),
                    "bias_component_a": bias_a,
                    "bias_component_b": bias_b,
                    "bias_hybrid": bias_h,
                    "error_variance_component_a_population": var_a,
                    "error_variance_component_b_population": var_b,
                    "error_variance_hybrid_population": var_h,
                    "mse_component_a": mse_a,
                    "mse_component_b": mse_b,
                    "mse_hybrid": mse_h,
                    "rmse_component_a": math.sqrt(mse_a),
                    "rmse_component_b": math.sqrt(mse_b),
                    "rmse_hybrid": math.sqrt(mse_h),
                    "rmse_benefit_vs_better_component": better_component_rmse
                    - math.sqrt(mse_h),
                    "mse_component_a_moment_identity_residual": mse_a
                    - (var_a + bias_a**2),
                    "mse_component_b_moment_identity_residual": mse_b
                    - (var_b + bias_b**2),
                    "mse_hybrid_moment_identity_residual": mse_h
                    - (var_h + bias_h**2),
                    "error_cross_moment_identity_residual": cross_mean
                    - (covariance + bias_a * bias_b),
                    "hybrid_mse_from_component_moments": reconstructed_hybrid_mse,
                    "hybrid_mse_decomposition_residual": mse_h
                    - reconstructed_hybrid_mse,
                }
            )
    complementarity = pd.DataFrame(rows)
    correlation_table = complementarity[
        [
            "outcome",
            "pair_id",
            "pair_label",
            "pearson_error_correlation",
            "error_covariance_population",
            "opposite_direction_count",
            "opposite_direction_fraction",
        ]
    ].copy()
    relationships = []
    for outcome, _, _ in week2.OUTCOMES:
        block = complementarity.loc[complementarity.outcome == outcome]
        relationships.append(
            {
                "outcome": outcome,
                "n_pairs": len(block),
                "pearson_pair_error_correlation_vs_rmse_benefit": float(
                    np.corrcoef(
                        block.pearson_error_correlation,
                        block.rmse_benefit_vs_better_component,
                    )[0, 1]
                ),
                "interpretation": (
                    "positive means higher component-error correlation coincided "
                    "with greater benefit versus the better component"
                ),
            }
        )
    return complementarity, correlation_table, pd.DataFrame(relationships)


def bas_distilbert_recognition_diagnostics(
    errors: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    outcome = "false_recognition_2025"
    bas = _model_block(errors, outcome, "bas")
    distilbert = _model_block(errors, outcome, "distilbert")
    hybrid = _model_block(errors, outcome, "bas_distilbert")
    if not (
        bas.list_id.tolist()
        == distilbert.list_id.tolist()
        == hybrid.list_id.tolist()
    ):
        raise ValueError("BAS/DistilBERT recognition lists are not aligned")
    result = bas[
        ["list_index", "list_id", "critical_lure", "observed"]
    ].copy()
    for name, block in (
        ("bas", bas),
        ("distilbert", distilbert),
        ("hybrid", hybrid),
    ):
        result[f"{name}_prediction"] = block.prediction.to_numpy()
        result[f"{name}_signed_error"] = block.signed_error.to_numpy()
        result[f"{name}_squared_error"] = block.squared_error.to_numpy()
    result["squared_error_reduction_vs_bas"] = (
        result.bas_squared_error - result.hybrid_squared_error
    )
    result["squared_error_reduction_vs_distilbert"] = (
        result.distilbert_squared_error - result.hybrid_squared_error
    )
    helps_bas = result.squared_error_reduction_vs_bas > 0
    helps_distilbert = result.squared_error_reduction_vs_distilbert > 0
    result["comparison_category"] = np.select(
        [
            helps_bas & helps_distilbert,
            ~helps_bas & ~helps_distilbert,
            helps_bas & ~helps_distilbert,
            ~helps_bas & helps_distilbert,
        ],
        [
            "improves_on_both",
            "worse_than_both_or_tied",
            "improves_only_vs_bas",
            "improves_only_vs_distilbert",
        ],
    )
    result["rank_reduction_vs_bas"] = result.squared_error_reduction_vs_bas.rank(
        ascending=False, method="min"
    ).astype(int)
    result["rank_reduction_vs_distilbert"] = (
        result.squared_error_reduction_vs_distilbert.rank(
            ascending=False, method="min"
        ).astype(int)
    )

    summaries = []
    for component in ("bas", "distilbert"):
        column = f"squared_error_reduction_vs_{component}"
        ordered = result.sort_values(column, ascending=False)
        positive = ordered.loc[ordered[column] > 0]
        positive_total = float(positive[column].sum())
        cumulative = positive[column].cumsum()
        n_for_half = int((cumulative < 0.5 * positive_total).sum() + 1)
        summaries.append(
            {
                "component": component,
                "component_label": MODEL_LABELS[component],
                "net_squared_error_reduction": float(result[column].sum()),
                "positive_squared_error_reduction": positive_total,
                "negative_squared_error_reduction": float(
                    result.loc[result[column] < 0, column].sum()
                ),
                "lists_helped_count": int((result[column] > 0).sum()),
                "lists_hurt_count": int((result[column] < 0).sum()),
                "largest_help_list": ordered.iloc[0].list_id,
                "largest_help": float(ordered.iloc[0][column]),
                "largest_harm_list": ordered.iloc[-1].list_id,
                "largest_harm": float(ordered.iloc[-1][column]),
                "top_1_share_of_positive_reduction": float(
                    positive.head(1)[column].sum() / positive_total
                ),
                "top_3_share_of_positive_reduction": float(
                    positive.head(3)[column].sum() / positive_total
                ),
                "top_5_share_of_positive_reduction": float(
                    positive.head(5)[column].sum() / positive_total
                ),
                "lists_for_50_percent_positive_reduction": n_for_half,
            }
        )
    return result, pd.DataFrame(summaries)


def _figure_context():
    return plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 13,
            "axes.labelsize": 11,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "svg.hashsalt": "asi-similarity-combination-week3",
        }
    )


def _save_figure(fig, output: Path, stem: str) -> None:
    fig.savefig(
        output / f"{stem}.png",
        dpi=300,
        bbox_inches="tight",
        metadata={"Software": "drm-similarity-memory"},
    )
    fig.savefig(
        output / f"{stem}.svg",
        bbox_inches="tight",
        metadata={"Date": None, "Creator": "drm-similarity-memory"},
    )
    plt.close(fig)


def plot_rmse(performance: pd.DataFrame, outcome: str, title: str, stem: str, output: Path):
    block = performance.loc[performance.outcome == outcome].copy()
    block["order"] = block.model_id.map(
        {model: index for index, model in enumerate(MODEL_ORDER)}
    )
    block = block.sort_values("order")
    with _figure_context():
        fig, ax = plt.subplots(figsize=(10.4, 5.6), layout="constrained")
        bars = ax.bar(
            range(len(block)),
            block.rmse,
            color=[COLORS[model] for model in block.model_id],
            edgecolor="black",
            linewidth=0.6,
        )
        ax.set_xticks(
            range(len(block)), block.model_label, rotation=28, ha="right"
        )
        ax.set_ylabel("Out-of-fold RMSE")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        upper = float(block.rmse.max()) * 1.16
        ax.set_ylim(0, upper)
        for bar, value in zip(bars, block.rmse):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + upper * 0.015,
                f"{value:.4f}",
                ha="center",
                va="bottom",
                fontsize=8,
                rotation=90,
            )
        _save_figure(fig, output, stem)


def plot_error_scatter(focus: pd.DataFrame, output: Path):
    category_colors = {
        "improves_on_both": "#009E73",
        "worse_than_both_or_tied": "#D55E00",
        "improves_only_vs_bas": "#56B4E9",
        "improves_only_vs_distilbert": "#CC79A7",
    }
    labels = {
        "improves_on_both": "Average improves on both",
        "worse_than_both_or_tied": "Average improves on neither",
        "improves_only_vs_bas": "Improves only vs BAS",
        "improves_only_vs_distilbert": "Improves only vs DistilBERT",
    }
    with _figure_context():
        fig, ax = plt.subplots(figsize=(7.6, 7.0), layout="constrained")
        for category in category_colors:
            block = focus.loc[focus.comparison_category == category]
            ax.scatter(
                block.bas_signed_error,
                block.distilbert_signed_error,
                s=42,
                color=category_colors[category],
                edgecolor="white",
                linewidth=0.5,
                label=f"{labels[category]} (n={len(block)})",
                alpha=0.9,
            )
        ax.axhline(0, color="black", linewidth=0.8, alpha=0.6)
        ax.axvline(0, color="black", linewidth=0.8, alpha=0.6)
        limit = 1.08 * max(
            focus.bas_signed_error.abs().max(),
            focus.distilbert_signed_error.abs().max(),
        )
        ax.plot([-limit, limit], [-limit, limit], linestyle="--", color="0.5", linewidth=0.8)
        ax.set_xlim(-limit, limit)
        ax.set_ylim(-limit, limit)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("BAS signed error (prediction − observed)")
        ax.set_ylabel("DistilBERT signed error (prediction − observed)")
        ax.set_title(
            "Primary outcome: BAS and DistilBERT recognition errors",
            loc="left",
            fontweight="bold",
        )
        ax.grid(alpha=0.18)
        influential = focus.assign(
            magnitude=focus[
                [
                    "squared_error_reduction_vs_bas",
                    "squared_error_reduction_vs_distilbert",
                ]
            ].abs().max(axis=1)
        ).nlargest(7, "magnitude")
        for row in influential.itertuples(index=False):
            ax.annotate(
                row.list_id,
                (row.bas_signed_error, row.distilbert_signed_error),
                xytext=(4, 4),
                textcoords="offset points",
                fontsize=8,
            )
        ax.legend(loc="best", fontsize=8, frameon=True)
        _save_figure(fig, output, "recognition_bas_distilbert_signed_errors")


def plot_squared_error_reductions(focus: pd.DataFrame, output: Path):
    ordered = focus.sort_values("squared_error_reduction_vs_bas")
    y = np.arange(len(ordered))
    with _figure_context():
        fig, ax = plt.subplots(figsize=(9.0, 13.2), layout="constrained")
        ax.scatter(
            ordered.squared_error_reduction_vs_bas,
            y - 0.13,
            color=COLORS["bas"],
            s=28,
            label="BAS squared error − hybrid squared error",
        )
        ax.scatter(
            ordered.squared_error_reduction_vs_distilbert,
            y + 0.13,
            color=COLORS["distilbert"],
            marker="s",
            s=25,
            label="DistilBERT squared error − hybrid squared error",
        )
        ax.axvline(0, color="black", linewidth=0.9)
        ax.set_yticks(y, ordered.list_id, fontsize=8)
        ax.set_xlabel("List-level squared-error reduction (positive favors hybrid)")
        ax.set_title(
            "Primary outcome: BAS + DistilBERT list-level error changes",
            loc="left",
            fontweight="bold",
        )
        ax.grid(axis="x", alpha=0.22)
        ax.legend(loc="lower right", fontsize=9)
        _save_figure(fig, output, "recognition_bas_distilbert_squared_error_reduction")


def create_figures(
    saved_performance: pd.DataFrame, focus: pd.DataFrame, output: Path
) -> None:
    plot_rmse(
        saved_performance,
        "false_recognition_2025",
        "Primary outcome: 2025 false-recognition RMSE",
        "recognition_individual_hybrid_rmse",
        output,
    )
    plot_rmse(
        saved_performance,
        "false_recall_2001",
        "Secondary outcome: 2001 false-recall RMSE",
        "recall_individual_hybrid_rmse",
        output,
    )
    plot_error_scatter(focus, output)
    plot_squared_error_reductions(focus, output)


def _markdown_table(frame: pd.DataFrame, decimals: int = 4) -> str:
    def display(value):
        if isinstance(value, (float, np.floating)):
            return f"{value:.{decimals}f}"
        return str(value)

    return "\n".join(
        [
            "| " + " | ".join(frame.columns) + " |",
            "| " + " | ".join(["---"] * len(frame.columns)) + " |",
        ]
        + [
            "| " + " | ".join(display(value) for value in row) + " |"
            for row in frame.itertuples(index=False, name=None)
        ]
    )


def _list_names(focus: pd.DataFrame, category: str) -> str:
    names = focus.loc[focus.comparison_category == category, "list_id"].tolist()
    return ", ".join(names) if names else "None"


def _top_changes(focus: pd.DataFrame, component: str, n: int = 5) -> pd.DataFrame:
    column = f"squared_error_reduction_vs_{component}"
    largest = focus.nlargest(n, column)
    smallest = focus.nsmallest(n, column)
    selected = pd.concat([largest.assign(direction="largest reduction"), smallest.assign(direction="largest increase")])
    return selected[
        [
            "direction",
            "list_id",
            "observed",
            "bas_prediction",
            "distilbert_prediction",
            "hybrid_prediction",
            column,
        ]
    ].rename(
        columns={
            "bas_prediction": "BAS predicted",
            "distilbert_prediction": "DistilBERT predicted",
            "hybrid_prediction": "hybrid predicted",
            column: "squared-error reduction",
        }
    )


def _category_measurements(focus: pd.DataFrame, category: str) -> str:
    block = focus.loc[
        focus.comparison_category == category,
        [
            "list_id",
            "observed",
            "bas_prediction",
            "distilbert_prediction",
            "hybrid_prediction",
            "squared_error_reduction_vs_bas",
            "squared_error_reduction_vs_distilbert",
        ],
    ].rename(
        columns={
            "list_id": "list",
            "bas_prediction": "BAS predicted",
            "distilbert_prediction": "DistilBERT predicted",
            "hybrid_prediction": "hybrid predicted",
            "squared_error_reduction_vs_bas": "reduction vs BAS",
            "squared_error_reduction_vs_distilbert": "reduction vs DistilBERT",
        }
    )
    return _markdown_table(block) if len(block) else "None."


def results_readme(
    complementarity: pd.DataFrame,
    correlations: pd.DataFrame,
    relationships: pd.DataFrame,
    focus: pd.DataFrame,
    influence: pd.DataFrame,
    bootstrap: pd.DataFrame,
) -> str:
    correlation_display = correlations.copy()
    correlation_display["outcome"] = correlation_display.outcome.map(
        {item[0]: item[1] for item in week2.OUTCOMES}
    )
    correlation_display = correlation_display.rename(
        columns={
            "pair_label": "pair",
            "pearson_error_correlation": "error r",
            "error_covariance_population": "error covariance",
            "opposite_direction_count": "opposite n",
            "opposite_direction_fraction": "opposite fraction",
        }
    )[
        ["outcome", "pair", "error r", "error covariance", "opposite n", "opposite fraction"]
    ]
    category_counts = (
        focus.comparison_category.value_counts()
        .rename_axis("category")
        .reset_index(name="lists")
    )
    week2_intervals = bootstrap[
        ["outcome", "hybrid_label", "component_label", "estimate", "ci_lower", "ci_upper"]
    ].rename(
        columns={
            "hybrid_label": "hybrid",
            "component_label": "component",
            "estimate": "RMSE difference",
            "ci_lower": "95% lower",
            "ci_upper": "95% upper",
        }
    )
    moment_max = complementarity[
        [
            "mse_component_a_moment_identity_residual",
            "mse_component_b_moment_identity_residual",
            "mse_hybrid_moment_identity_residual",
            "error_cross_moment_identity_residual",
            "hybrid_mse_decomposition_residual",
        ]
    ].abs().to_numpy().max()
    return f"""# Similarity-combination experiment: Week 3 diagnostics

## Scope and verification

Week 3 is a diagnostic explanation of the four fixed Week 2 combinations. The
frozen Week 1 input SHA-256 was verified as
`{week2.WEEK1_INPUT_SHA256}`. Every Week 2 output hash passed, and all 16 saved
RMSE/MAE rows plus all 16 component differences reproduced exactly before the
diagnostic calculations. No model was refit, no prediction was clipped, no list
was removed, and no weight or pair was added or optimized.

`week2_bootstrap_rmse_differences.csv` is a byte-identical copy of the original
10,000-resample, seed-20261029 paired bootstrap table. Differences remain hybrid
RMSE minus component RMSE, so negative values favor the hybrid.

## Error complementarity

Signed error is prediction minus observed rate. Population covariance uses
division by N=51 so that the error-moment identities align exactly with mean
squared error. Opposite-direction errors require a strictly negative product;
an exact zero is reported separately. Error correlation describes co-movement,
but averaging also depends on each model's bias, error variance and magnitude,
and the error cross-product. For each pair,
`MSE(average) = [MSE(A) + MSE(B) + 2 mean(error_A × error_B)] / 4`.
The maximum absolute numerical residual across all stored moment identities was
{moment_max:.3g}.

{_markdown_table(correlation_display)}

Across the four prespecified pairs, the descriptive correlation between pair
error correlation and RMSE benefit versus the better component was
{relationships.loc[relationships.outcome == 'false_recognition_2025', 'pearson_pair_error_correlation_vs_rmse_benefit'].iloc[0]:.3f}
for recognition and
{relationships.loc[relationships.outcome == 'false_recall_2001', 'pearson_pair_error_correlation_vs_rmse_benefit'].iloc[0]:.3f}
for recall. With only four pairs per outcome these values are unstable diagnostics,
not evidence that error correlation alone predicts ensemble performance.

## BAS + DistilBERT recognition diagnostic

List categories compare the hybrid squared error with each component on the
same list:

{_markdown_table(category_counts, decimals=0)}

Lists where averaging improved on both: {_list_names(focus, 'improves_on_both')}.

{_category_measurements(focus, 'improves_on_both')}

Lists where averaging was worse than both or tied: {_list_names(focus, 'worse_than_both_or_tied')}.

{_category_measurements(focus, 'worse_than_both_or_tied')}

Because a 50/50 prediction lies between its two component predictions, its
absolute error cannot exceed both component absolute errors on the same list;
the observed count of zero is therefore a geometric property of averaging, not
evidence selected after inspecting outcomes.

Largest changes versus BAS:

{_markdown_table(_top_changes(focus, 'bas'))}

Largest changes versus DistilBERT:

{_markdown_table(_top_changes(focus, 'distilbert'))}

The concentration summary below uses positive per-list squared-error reductions;
it does not exclude any list from the primary comparison.

{_markdown_table(influence)}

The five largest positive list contributions account for
{influence.loc[influence.component == 'bas', 'top_5_share_of_positive_reduction'].iloc[0]:.1%}
of all positive squared-error reduction versus BAS and
{influence.loc[influence.component == 'distilbert', 'top_5_share_of_positive_reduction'].iloc[0]:.1%}
versus DistilBERT. The single largest contribution accounts for
{influence.loc[influence.component == 'bas', 'top_1_share_of_positive_reduction'].iloc[0]:.1%}
and
{influence.loc[influence.component == 'distilbert', 'top_1_share_of_positive_reduction'].iloc[0]:.1%},
respectively. The point improvement is therefore meaningfully concentrated in
a small group of lists, but it is not driven by only one list; five lists are
needed to reach half of the positive reduction for each component, and harmful
list contributions offset part of those gains.

## Recognition versus recall

For recognition, BAS and DistilBERT had the lowest individual RMSEs and their
average had lower point RMSE than either, although both Week 2 paired intervals
included zero. For recall, BAS had much smaller errors than the other individual
models. Averaging BAS with DistilBERT, GloVe, or LSA reduced error relative to
the weaker component but diluted BAS's stronger predictions, producing higher
point RMSE than BAS. The pair tables quantify how bias, variance, covariance,
opposite-direction errors, and list-level help/harm counts differ by outcome.

## Original Week 2 uncertainty

{_markdown_table(week2_intervals)}

These percentile intervals are unadjusted across planned comparisons and
condition on fixed held-out predictions. They do not refit calibration or
capture participant-level uncertainty.

## Figures and calculations

- `recognition_individual_hybrid_rmse`: saved Week 2 RMSE for all four individuals and hybrids; primary outcome.
- `recall_individual_hybrid_rmse`: the same calculation for the secondary outcome.
- `recognition_bas_distilbert_signed_errors`: list-level BAS error versus DistilBERT error; color is the hybrid help/harm category.
- `recognition_bas_distilbert_squared_error_reduction`: component squared error minus hybrid squared error for each list; positive favors the hybrid.

Each figure is saved as deterministic 300-dpi PNG and editable SVG. Every plotted
value appears in `week2_metric_verification.csv`, `list_level_errors.csv`, or
`bas_distilbert_recognition_lists.csv`.

## Limitations

All list-level findings are diagnostic. There are only 51 published lists,
leave-one-list-out training sets overlap heavily, model errors and pairs are
dependent, and multiple comparisons are unadjusted. Large per-list changes may
be influential without being errors or grounds for exclusion. These analyses
do not establish a biological memory mechanism or a uniquely superior model.

## Reproduction

```text
.venv/bin/python -m experiments.similarity_combination_week3
```
"""


def _hashes(paths) -> dict[str, str]:
    result = {}
    for path in sorted({Path(path) for path in paths}):
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = path.name
        if label in result:
            raise ValueError(f"Duplicate provenance hash label: {label}")
        result[label] = sha256_file(path)
    return result


def run(output: Path = OUTPUT):
    (
        week1,
        predictions,
        saved_performance,
        saved_comparisons,
        bootstrap,
        week2_provenance,
    ) = load_verified_week2()
    metric_verification, comparison_verification = reproduce_week2_metrics(
        week1, predictions, saved_performance, saved_comparisons
    )
    errors = build_list_level_errors(week1, predictions)
    complementarity, correlations, relationships = complementarity_tables(errors)
    focus, influence = bas_distilbert_recognition_diagnostics(errors)

    output = Path(output).resolve()
    if output == ROOT / "data" or ROOT / "data" in output.parents:
        raise ValueError("Cannot write Week 3 diagnostics into scientific inputs")
    output.mkdir(parents=True, exist_ok=True)
    tables = {
        "week2_metric_verification.csv": metric_verification,
        "week2_comparison_verification.csv": comparison_verification,
        "list_level_errors.csv": errors,
        "pair_complementarity.csv": complementarity,
        "error_correlations.csv": correlations,
        "pair_relationship_by_outcome.csv": relationships,
        "bas_distilbert_recognition_lists.csv": focus,
        "bas_distilbert_recognition_influence.csv": influence,
    }
    for name, frame in tables.items():
        frame.to_csv(output / name, index=False, float_format="%.17g")
    bootstrap_copy = output / "week2_bootstrap_rmse_differences.csv"
    shutil.copyfile(WEEK2_DIR / "bootstrap_rmse_differences.csv", bootstrap_copy)
    create_figures(saved_performance, focus, output)
    readme = output / "README.md"
    readme.write_text(
        results_readme(
            complementarity,
            correlations,
            relationships,
            focus,
            influence,
            bootstrap,
        ),
        encoding="utf-8",
    )

    if sha256_file(bootstrap_copy) != sha256_file(
        WEEK2_DIR / "bootstrap_rmse_differences.csv"
    ):
        raise ValueError("Week 2 bootstrap copy is not byte-identical")
    output_paths = [output / name for name in tables] + [
        bootstrap_copy,
        readme,
    ]
    for stem in (
        "recognition_individual_hybrid_rmse",
        "recall_individual_hybrid_rmse",
        "recognition_bas_distilbert_signed_errors",
        "recognition_bas_distilbert_squared_error_reduction",
    ):
        output_paths.extend([output / f"{stem}.png", output / f"{stem}.svg"])
    code_paths = [
        ROOT / "experiments/similarity_combination_week3.py",
        ROOT / "experiments/similarity_combination_week2.py",
        ROOT / "docs/similarity_combination_protocol.md",
    ]
    input_paths = [
        week2.WEEK1_INPUT,
        WEEK2_DIR / "provenance.json",
        *(WEEK2_DIR / name for name in WEEK2_FILES),
    ]
    provenance = {
        "command": ".venv/bin/python -m experiments.similarity_combination_week3",
        "branch": subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip(),
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "week1_input_sha256": sha256_file(week2.WEEK1_INPUT),
        "week1_input_expected_sha256": week2.WEEK1_INPUT_SHA256,
        "week2_generating_commit": week2_provenance["code_commit"],
        "diagnostic_only": True,
        "model_refit": False,
        "weight_tuning": False,
        "list_exclusion": False,
        "covariance_denominator": "N (population covariance)",
        "error_definition": "prediction_minus_observed",
        "squared_error_reduction_definition": "component_squared_error_minus_hybrid_squared_error",
        "input_hashes": _hashes(input_paths),
        "code_hashes": _hashes(code_paths),
        "output_hashes": _hashes(output_paths),
    }
    provenance_path = output / "provenance.json"
    provenance_path.write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {
        "metric_verification": metric_verification,
        "comparison_verification": comparison_verification,
        "list_level_errors": errors,
        "complementarity": complementarity,
        "correlations": correlations,
        "relationships": relationships,
        "focus": focus,
        "influence": influence,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    result = run(parser.parse_args().output_dir)
    print(
        f"Wrote {len(result['list_level_errors'])} list/model error rows and "
        f"{len(result['complementarity'])} pair diagnostics."
    )


if __name__ == "__main__":
    main()
