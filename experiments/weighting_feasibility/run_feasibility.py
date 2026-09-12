#!/usr/bin/env python3
"""Run the isolated DRM similarity-weighting feasibility experiment.

Only real list-level values already present in the Chang et al. workbook are
used.  Every prediction is made for a list that was excluded from scaling,
calibration, alpha selection, and weight estimation.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import pearsonr, spearmanr


HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = (
    HERE.parent.parent
    / "data/raw/chang_2025/55 DRM list-Supplementary Material-08-16-24.xlsx"
)
SPACES = {
    "bas_nelson": "MBAS",
    "fas_nelson": "MFAS",
    "bas_dedeyne": "MBAS_new",
}
TARGETS = {
    "recall_2001": "FalseRecall",
    "recognition_2025_unconfounded": "CD_BiasCorrected",
    "recognition_2001_prior_recall": "FalseRecogPriorRecall",
}
ALPHAS = np.round(np.arange(0.0, 1.0001, 0.05), 2)
SEED = 20250818


def metrics(observed: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    """Return requested prediction metrics without suppressing weak results."""
    observed = np.asarray(observed, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    error = predicted - observed
    return {
        "pearson_r": float(pearsonr(observed, predicted).statistic),
        "spearman_rho": float(spearmanr(observed, predicted).statistic),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
    }


def standardize(train: np.ndarray, test: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Z-score columns using training rows only."""
    mean = train.mean(axis=0)
    scale = train.std(axis=0, ddof=0)
    scale = np.where(scale < 1e-12, 1.0, scale)
    return (train - mean) / scale, (test - mean) / scale


def calibrate(train_score: np.ndarray, train_y: np.ndarray, test_score: np.ndarray) -> np.ndarray:
    """Fit the fixed affine outcome calibration on training data only."""
    design = np.column_stack([np.ones(len(train_score)), train_score])
    coefficients = np.linalg.lstsq(design, train_y, rcond=None)[0]
    return coefficients[0] + coefficients[1] * test_score


def fixed_weight_loo_predictions(x: np.ndarray, y: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """LOO predictions with fold-specific scaling and calibration."""
    predictions = np.empty(len(y))
    for held_out in range(len(y)):
        train = np.arange(len(y)) != held_out
        x_train, x_test = standardize(x[train], x[~train])
        train_score = x_train @ weights
        test_score = x_test @ weights
        predictions[held_out] = calibrate(train_score, y[train], test_score)[0]
    return predictions


def weight_objective(weights: np.ndarray, x: np.ndarray, y: np.ndarray) -> float:
    """Inner LOO RMSE used to select weights without seeing an outer outcome."""
    prediction = fixed_weight_loo_predictions(x, y, weights)
    return float(np.sqrt(np.mean((prediction - y) ** 2)))


def optimize_weights(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, bool, float]:
    """Estimate nonnegative simplex weights with transparent SLSQP."""
    k = x.shape[1]
    result = minimize(
        weight_objective,
        np.full(k, 1.0 / k),
        args=(x, y),
        method="SLSQP",
        bounds=[(0.0, 1.0)] * k,
        constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        options={"ftol": 1e-10, "maxiter": 300},
    )
    weights = np.clip(result.x, 0.0, 1.0)
    weights /= weights.sum()
    return weights, bool(result.success), float(result.fun)


def outer_prediction(x: np.ndarray, y: np.ndarray, held_out: int, weights: np.ndarray) -> float:
    """Apply already-frozen weights to one genuinely held-out list."""
    train = np.arange(len(y)) != held_out
    x_train, x_test = standardize(x[train], x[~train])
    return float(calibrate(x_train @ weights, y[train], x_test @ weights)[0])


def single_baselines(data: pd.DataFrame) -> tuple[pd.DataFrame, dict[tuple[str, str], np.ndarray]]:
    rows: list[dict[str, object]] = []
    predictions: dict[tuple[str, str], np.ndarray] = {}
    for target_name, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        for space_name, space_column in SPACES.items():
            x = data[[space_column]].to_numpy(float)
            pred = fixed_weight_loo_predictions(x, y, np.ones(1))
            predictions[(target_name, space_name)] = pred
            rows.append(
                {
                    "target": target_name,
                    "space": space_name,
                    "n_lists": len(y),
                    **metrics(y, pred),
                }
            )
    return pd.DataFrame(rows), predictions


def pairwise_sweeps(data: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    curve_rows: list[dict[str, object]] = []
    outer_rows: list[dict[str, object]] = []
    for target_name, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        for space_a, space_b in itertools.combinations(SPACES, 2):
            x = data[[SPACES[space_a], SPACES[space_b]]].to_numpy(float)
            inner_errors = {alpha: [] for alpha in ALPHAS}
            selected: list[float] = []
            predictions = np.empty(len(y))
            for outer in range(len(y)):
                outer_train = np.arange(len(y)) != outer
                x_train, y_train = x[outer_train], y[outer_train]
                fold_rmse = {}
                for alpha in ALPHAS:
                    weights = np.array([alpha, 1.0 - alpha])
                    value = weight_objective(weights, x_train, y_train)
                    fold_rmse[alpha] = value
                    inner_errors[alpha].append(value)
                chosen = min(ALPHAS, key=lambda a: (fold_rmse[a], abs(a - 0.5), a))
                selected.append(float(chosen))
                predictions[outer] = outer_prediction(
                    x, y, outer, np.array([chosen, 1.0 - chosen])
                )
                outer_rows.append(
                    {
                        "target": target_name,
                        "space_a": space_a,
                        "space_b": space_b,
                        "held_out_list": data.loc[outer, "list"],
                        "chosen_alpha_a": chosen,
                        "prediction": predictions[outer],
                        "observed": y[outer],
                        "error": predictions[outer] - y[outer],
                    }
                )
            outer_metric = metrics(y, predictions)
            for alpha in ALPHAS:
                curve_rows.append(
                    {
                        "target": target_name,
                        "space_a": space_a,
                        "space_b": space_b,
                        "alpha_a": alpha,
                        "mean_inner_cv_rmse": np.mean(inner_errors[alpha]),
                        "sd_inner_cv_rmse": np.std(inner_errors[alpha], ddof=1),
                        "selection_count": selected.count(float(alpha)),
                        **{f"nested_outer_{k}": v for k, v in outer_metric.items()},
                    }
                )
    return pd.DataFrame(curve_rows), pd.DataFrame(outer_rows)


def optimized_mixtures(data: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    x = data[list(SPACES.values())].to_numpy(float)
    for target_name, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        for outer in range(len(y)):
            train = np.arange(len(y)) != outer
            weights, success, inner_rmse = optimize_weights(x[train], y[train])
            best_single_inner_rmse = min(
                weight_objective(np.eye(x.shape[1])[column], x[train], y[train])
                for column in range(x.shape[1])
            )
            prediction = outer_prediction(x, y, outer, weights)
            row: dict[str, object] = {
                "target": target_name,
                "held_out_list": data.loc[outer, "list"],
                "optimizer_success": success,
                "inner_cv_rmse": inner_rmse,
                "best_single_inner_cv_rmse": best_single_inner_rmse,
                "inner_cv_rmse_improvement": best_single_inner_rmse - inner_rmse,
                "prediction": prediction,
                "observed": y[outer],
                "error": prediction - y[outer],
            }
            row.update({f"weight_{name}": value for name, value in zip(SPACES, weights)})
            rows.append(row)
    return pd.DataFrame(rows)


def stability_table(optimized: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for target, group in optimized.groupby("target", sort=False):
        for space in SPACES:
            values = group[f"weight_{space}"].to_numpy(float)
            rows.append(
                {
                    "target": target,
                    "space": space,
                    "mean": values.mean(),
                    "median": np.median(values),
                    "std": values.std(ddof=1),
                    "min": values.min(),
                    "max": values.max(),
                    "iqr": np.quantile(values, 0.75) - np.quantile(values, 0.25),
                    "pct_near_zero_le_0_01": 100 * np.mean(values <= 0.01),
                }
            )
    return pd.DataFrame(rows)


def performance_comparison(
    data: pd.DataFrame, baseline: pd.DataFrame, singles: dict[tuple[str, str], np.ndarray], optimized: pd.DataFrame
) -> pd.DataFrame:
    rows = []
    for target, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        target_base = baseline[baseline.target == target]
        best_space = target_base.sort_values(["rmse", "mae"]).iloc[0].space
        single_pred = singles[(target, best_space)]
        mix_pred = optimized.loc[optimized.target == target, "prediction"].to_numpy(float)
        single_metric, mix_metric = metrics(y, single_pred), metrics(y, mix_pred)
        row: dict[str, object] = {"target": target, "best_single_space": best_space}
        target_optimized = optimized[optimized.target == target]
        row["mean_inner_cv_rmse_improvement"] = target_optimized[
            "inner_cv_rmse_improvement"
        ].mean()
        for key in single_metric:
            row[f"best_single_{key}"] = single_metric[key]
            row[f"mixture_{key}"] = mix_metric[key]
            row[f"mixture_minus_single_{key}"] = mix_metric[key] - single_metric[key]
        row["rmse_percent_improvement"] = 100 * (single_metric["rmse"] - mix_metric["rmse"]) / single_metric["rmse"]
        row["mae_percent_improvement"] = 100 * (single_metric["mae"] - mix_metric["mae"]) / single_metric["mae"]
        rows.append(row)
    return pd.DataFrame(rows)


def bootstrap_uncertainty(
    data: pd.DataFrame,
    comparison: pd.DataFrame,
    singles: dict[tuple[str, str], np.ndarray],
    optimized: pd.DataFrame,
    rng: np.random.Generator,
    repetitions: int,
) -> pd.DataFrame:
    rows = []
    n = len(data)
    for target, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        best = comparison.loc[comparison.target == target, "best_single_space"].iloc[0]
        single_pred = singles[(target, best)]
        target_opt = optimized[optimized.target == target].reset_index(drop=True)
        mix_pred = target_opt.prediction.to_numpy(float)
        weight_columns = [f"weight_{name}" for name in SPACES]
        samples = []
        for _ in range(repetitions):
            idx = rng.integers(0, n, n)
            sm, mm = metrics(y[idx], single_pred[idx]), metrics(y[idx], mix_pred[idx])
            record = {
                "single_rmse": sm["rmse"],
                "mixture_rmse": mm["rmse"],
                "rmse_improvement": sm["rmse"] - mm["rmse"],
                "single_mae": sm["mae"],
                "mixture_mae": mm["mae"],
                "mae_improvement": sm["mae"] - mm["mae"],
            }
            for column in weight_columns:
                record[column] = target_opt.loc[idx, column].mean()
            samples.append(record)
        sample = pd.DataFrame(samples)
        for quantity in sample:
            rows.append(
                {
                    "target": target,
                    "quantity": quantity,
                    "estimate": sample[quantity].mean(),
                    "ci_2_5": sample[quantity].quantile(0.025),
                    "ci_97_5": sample[quantity].quantile(0.975),
                    "bootstrap_repetitions": repetitions,
                }
            )
    return pd.DataFrame(rows)


def permutation_check(
    data: pd.DataFrame,
    comparison: pd.DataFrame,
    rng: np.random.Generator,
    repetitions: int,
) -> pd.DataFrame:
    """Compare real RMSE improvement with label-shuffled nested mixtures."""
    rows = []
    x = data[list(SPACES.values())].to_numpy(float)
    for target, target_column in TARGETS.items():
        y_real = data[target_column].to_numpy(float)
        real_improvement = -comparison.loc[
            comparison.target == target, "mixture_minus_single_rmse"
        ].iloc[0]
        for repetition in range(repetitions):
            y = rng.permutation(y_real)
            single_predictions = []
            for column in SPACES.values():
                single_predictions.append(
                    fixed_weight_loo_predictions(data[[column]].to_numpy(float), y, np.ones(1))
                )
            best_single_rmse = min(metrics(y, p)["rmse"] for p in single_predictions)
            mix_prediction = np.empty(len(y))
            for outer in range(len(y)):
                train = np.arange(len(y)) != outer
                weights, _, _ = optimize_weights(x[train], y[train])
                mix_prediction[outer] = outer_prediction(x, y, outer, weights)
            null_improvement = best_single_rmse - metrics(y, mix_prediction)["rmse"]
            rows.append(
                {
                    "target": target,
                    "permutation": repetition + 1,
                    "null_rmse_improvement": null_improvement,
                    "real_rmse_improvement": real_improvement,
                }
            )
    result = pd.DataFrame(rows)
    result["null_at_least_real"] = result.null_rmse_improvement >= result.real_rmse_improvement
    return result


def influential_lists(
    data: pd.DataFrame,
    comparison: pd.DataFrame,
    singles: dict[tuple[str, str], np.ndarray],
    optimized: pd.DataFrame,
) -> pd.DataFrame:
    rows = []
    for target, target_column in TARGETS.items():
        y = data[target_column].to_numpy(float)
        best = comparison.loc[comparison.target == target, "best_single_space"].iloc[0]
        single = singles[(target, best)]
        mixture = optimized.loc[optimized.target == target, "prediction"].to_numpy(float)
        full = metrics(y, single)["rmse"] - metrics(y, mixture)["rmse"]
        candidates = []
        for count in (1, 2):
            for removed in itertools.combinations(range(len(y)), count):
                keep = np.ones(len(y), dtype=bool)
                keep[list(removed)] = False
                improvement = metrics(y[keep], single[keep])["rmse"] - metrics(y[keep], mixture[keep])["rmse"]
                candidates.append((abs(improvement - full), removed, improvement))
        for rank, (_, removed, improvement) in enumerate(sorted(candidates, reverse=True)[:10], 1):
            rows.append(
                {
                    "target": target,
                    "rank": rank,
                    "removed_lists": ";".join(data.loc[list(removed), "list"]),
                    "n_removed": len(removed),
                    "full_rmse_improvement": full,
                    "rmse_improvement_after_removal": improvement,
                    "change_from_full": improvement - full,
                }
            )
    return pd.DataFrame(rows)


def make_figures(pairwise: pd.DataFrame, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for target in TARGETS:
        subset = pairwise[(pairwise.target == target) & (pairwise.space_a == "bas_nelson") & (pairwise.space_b == "fas_nelson")]
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.plot(subset.alpha_a, subset.mean_inner_cv_rmse, marker="o", linewidth=1.8)
        ax.set(xlabel="Nelson BAS weight (alpha)", ylabel="Mean inner-CV RMSE", title=target.replace("_", " ").title())
        ax.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(output / f"bas_fas_weight_curve_{target}.png", dpi=180)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        for (space_a, space_b), curve in pairwise[pairwise.target == target].groupby(
            ["space_a", "space_b"], sort=False
        ):
            ax.plot(
                curve.alpha_a,
                curve.mean_inner_cv_rmse,
                marker="o",
                markersize=3,
                label=f"{space_a} + {space_b}",
            )
        ax.set(
            xlabel="Weight on first-named space (alpha)",
            ylabel="Mean inner-CV RMSE",
            title=f"All pairwise sweeps: {target.replace('_', ' ').title()}",
        )
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(output / f"all_pair_weight_curves_{target}.png", dpi=180)
        plt.close(fig)


def write_report(
    comparison: pd.DataFrame,
    stability: pd.DataFrame,
    bootstrap: pd.DataFrame,
    permutation: pd.DataFrame,
    influence: pd.DataFrame,
    pair_outer: pd.DataFrame,
    output: Path,
) -> None:
    lines = [
        "# Similarity-Weighting Feasibility Report",
        "",
        "> Exploratory analysis only. This is not confirmatory evidence and does not change the project proposal.",
        "",
        "## Data and scope",
        "",
        "The 55-list workbook supplies 2001 false recall, 2001 false recognition after recall, and 2025 false recognition collected without prior recall. The primary 2025 target is the workbook's bias-corrected critical-lure acceptance rate. Three association-derived lure-to-list spaces were runnable: Nelson MBAS, Nelson MFAS, and De Deyne MBAS. The fixed activation is the sum across 15 studied words (15 times the supplied list mean).",
        "",
        "The workbook's `DSM_SSim` was excluded because it is similarity among studied words rather than critical-lure-to-list similarity, so substituting it would change the memory equation. Human gist ratings were also excluded. No transformer, static lure-to-list embedding, or phonological activation file/model was available, so no BAS+transformer figure was fabricated.",
        "",
        "## Pairwise sweep result",
        "",
    ]
    for target, group in pair_outer.groupby("target", sort=False):
        summaries = []
        for (space_a, space_b), pair in group.groupby(["space_a", "space_b"], sort=False):
            pair_rmse = metrics(pair.observed.to_numpy(), pair.prediction.to_numpy())["rmse"]
            summaries.append((pair_rmse, space_a, space_b, pair.chosen_alpha_a.mean()))
        pair_rmse, space_a, space_b, alpha = min(summaries)
        endpoint = "an endpoint" if alpha <= 0.01 or alpha >= 0.99 else "an interior average"
        lines.append(
            f"- **{target}:** best pair was `{space_a}` + `{space_b}` (RMSE {pair_rmse:.4f}); mean selected alpha on `{space_a}` was {alpha:.2f}, {endpoint}."
        )
    lines += [
        "",
        "Across the primary recall and 2025 recognition targets, the best pair selected 100% Nelson BAS. Thus the pair sweep ties the best endpoint rather than demonstrating useful combination.",
        "",
        "## 1. Does weighting improve held-out prediction?",
        "",
    ]
    for row in comparison.itertuples(index=False):
        lines.append(
            f"- **{row.target}:** mean inner training-list CV improvement was {row.mean_inner_cv_rmse_improvement:+.4f} RMSE. Best held-out single = `{row.best_single_space}`; held-out RMSE {row.best_single_rmse:.4f} vs mixture {row.mixture_rmse:.4f} (improvement {row.best_single_rmse-row.mixture_rmse:+.4f})."
        )
    lines += [
        "",
        "Weights improved the inner training-list cross-validation objective in some folds, but the statements above use only predictions for lists excluded from every fitting and selection step. Held-out results are the decision criterion.",
        "",
        "## 2. How large is the improvement?",
        "",
    ]
    for row in comparison.itertuples(index=False):
        lines.append(
            f"- **{row.target}:** RMSE change = {row.mixture_minus_single_rmse:+.4f} ({row.rmse_percent_improvement:+.1f}% improvement); MAE change = {row.mixture_minus_single_mae:+.4f} ({row.mae_percent_improvement:+.1f}% improvement); Pearson change = {row.mixture_minus_single_pearson_r:+.3f}; Spearman change = {row.mixture_minus_single_spearman_rho:+.3f}."
        )
    lines += ["", "Bootstrap 95% intervals are in `results/bootstrap_uncertainty.csv`; intervals crossing zero do not support a reliable advantage.", "", "## 3. Are the learned weights stable?", ""]
    for target, group in stability.groupby("target", sort=False):
        summary = "; ".join(
            f"{r.space}: mean {r.mean:.2f}, SD {r.std:.2f}, IQR {r.iqr:.2f}, near-zero {r.pct_near_zero_le_0_01:.0f}%"
            for r in group.itertuples(index=False)
        )
        lines.append(f"- **{target}:** {summary}.")
    lines += [
        "",
        "Large SD/IQR values or frequent boundary weights mean that nearly identical training sets chose substantially different mixtures.",
        "",
        "## 4. Are the weights scientifically interpretable?",
        "",
        "Interpretation is limited because all three runnable spaces are association-derived; this is not yet a clean association-versus-distributional comparison. A stable, substantial BAS weight can still be noted, but unstable fold weights should not be given a strong theoretical meaning.",
        "",
        "## 5. Do recall and recognition prefer different mixtures?",
        "",
    ]
    means = stability.pivot(index="space", columns="target", values="mean")
    for space, row in means.iterrows():
        lines.append(
            f"- `{space}` mean weight: recall {row['recall_2001']:.2f}; 2025 recognition {row['recognition_2025_unconfounded']:.2f}; 2001 recognition {row['recognition_2001_prior_recall']:.2f}."
        )
    lines += [
        "",
        "## 6. Is improvement driven by a small number of lists?",
        "",
    ]
    for target, group in influence.groupby("target", sort=False):
        top = group.iloc[0]
        lines.append(
            f"- **{target}:** the largest evaluation change came from removing `{top.removed_lists}`; RMSE improvement changed from {top.full_rmse_improvement:+.4f} to {top.rmse_improvement_after_removal:+.4f}."
        )
    lines += ["", "The full ranked diagnostic is in `results/influential_lists.csv`. It evaluates influence on the fixed out-of-fold predictions, so it does not conceal post-hoc refitting.", "", "## 7. Is optimization promising or mostly overfitting?", ""]
    recall_row = comparison[comparison.target == "recall_2001"].iloc[0]
    boot = bootstrap[(bootstrap.target == "recall_2001") & (bootstrap.quantity == "rmse_improvement")].iloc[0]
    stable = stability[stability.target == "recall_2001"]["std"].max() < 0.20
    if recall_row.rmse_percent_improvement > 5 and boot.ci_2_5 > 0 and stable:
        label = "PROMISING"
        why = "recall shows a nontrivial held-out gain whose bootstrap interval stays above zero, with reasonably stable weights."
    elif recall_row.mixture_minus_single_rmse >= 0 and comparison.mixture_minus_single_rmse.ge(0).all():
        label = "NOT PROMISING YET"
        why = "the optimized mixture does not beat the best individual space on held-out RMSE; training-list flexibility therefore looks like overfitting."
    else:
        label = "AMBIGUOUS"
        why = "at least one held-out comparison improves, but the size, uncertainty, stability, or cross-outcome consistency is not strong enough to justify redesigning the project."
    lines += [f"**{label}** — {why}", "", "Permutation results are in `results/permutation_check.csv`; a null-at-least-real fraction near or above 0.05 is another warning that the apparent gain is not exceptional.", "", "## Most informative next experiment", "", "Compute one preregistered transformer critical-lure-to-each-studied-word similarity score for all 55 lists, aggregate it with the identical summed-similarity rule, and rerun the frozen BAS+transformer alpha sweep. That directly tests the theoretically important complementarity claim without expanding the optimizer.", ""]
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--bootstrap", type=int, default=2000)
    parser.add_argument("--permutations", type=int, default=10)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(f"Required real workbook not found: {args.input}")
    data = (
        pd.read_csv(args.input)
        if args.input.suffix.lower() == ".csv"
        else pd.read_excel(args.input, sheet_name="data")
    )
    required = ["list", *SPACES.values(), *TARGETS.values()]
    missing_columns = [column for column in required if column not in data]
    if missing_columns:
        raise SystemExit(f"Required columns missing: {', '.join(missing_columns)}")
    if data[required].isna().any().any():
        missing = data[required].isna().sum()
        raise SystemExit(f"Missing required values; no imputation performed:\n{missing[missing > 0]}")
    if len(data) != 55 or data["list"].duplicated().any():
        raise SystemExit("Expected exactly 55 unique DRM lists")

    result_dir = args.output_dir / "results"
    figure_dir = args.output_dir / "figs"
    result_dir.mkdir(parents=True, exist_ok=True)
    baseline, singles = single_baselines(data)
    pairwise, pair_outer = pairwise_sweeps(data)
    optimized = optimized_mixtures(data)
    stability = stability_table(optimized)
    comparison = performance_comparison(data, baseline, singles, optimized)
    rng = np.random.default_rng(SEED)
    bootstrap = bootstrap_uncertainty(data, comparison, singles, optimized, rng, args.bootstrap)
    permutation = permutation_check(data, comparison, rng, args.permutations)
    influence = influential_lists(data, comparison, singles, optimized)

    baseline.to_csv(result_dir / "single_space_baselines.csv", index=False)
    pairwise.to_csv(result_dir / "pairwise_weight_sweeps.csv", index=False)
    pair_outer.to_csv(result_dir / "pairwise_outer_predictions.csv", index=False)
    optimized.to_csv(result_dir / "optimized_mixture.csv", index=False)
    stability.to_csv(result_dir / "weight_stability.csv", index=False)
    comparison.to_csv(result_dir / "performance_comparison.csv", index=False)
    bootstrap.to_csv(result_dir / "bootstrap_uncertainty.csv", index=False)
    permutation.to_csv(result_dir / "permutation_check.csv", index=False)
    influence.to_csv(result_dir / "influential_lists.csv", index=False)
    make_figures(pairwise, figure_dir)
    write_report(
        comparison,
        stability,
        bootstrap,
        permutation,
        influence,
        pair_outer,
        args.output_dir / "FEASIBILITY_REPORT.md",
    )
    manifest = {
        "seed": SEED,
        "n_lists": len(data),
        "spaces": SPACES,
        "targets": TARGETS,
        "bootstrap_repetitions": args.bootstrap,
        "permutation_repetitions": args.permutations,
        "source_workbook": str(DEFAULT_INPUT if DEFAULT_INPUT.exists() else args.input),
        "execution_input_format": args.input.suffix.lower(),
    }
    (result_dir / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(comparison.to_string(index=False))


if __name__ == "__main__":
    main()
