"""Reproduce and audit the two primary human-memory LOOCV comparisons.

This driver leaves the canonical result directories untouched.  It runs the
approved recall and recognition entry points into a fresh destination, compares
their scientific artifacts with the reference outputs, independently reconstructs
every training-only fold, and builds a benchmark-inclusive headline figure.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from eval.bootstrap import paired_rmse_bootstrap
from eval.cross_validation import validate_predictions
from models.global_matching import fit_calibration
from experiments import human_recall, human_recognition
from similarity.common import ROOT, normalize_word
from tools import build_headline_figure
from tools.correlate_similarity_spaces import ORDER


BEHAVIORS = ("recall", "recognition")
LABELS = build_headline_figure.LABELS
NUMERIC_TOLERANCE = 1e-15
REFERENCE_FILES = (
    "fold_predictions.csv",
    "metrics.csv",
    "bootstrap_intervals.csv",
    "pairwise_rmse_differences.csv",
    "support.csv",
    "list_scores.csv",
    "README.md",
)
OUTCOME = {"recall": "false_recall", "recognition": "false_recognition"}
RUNNER = {"recall": human_recall, "recognition": human_recognition}
SEED = {"recall": human_recall.SEED, "recognition": human_recognition.SEED}


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, float_precision="round_trip")


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, float_format="%.17g", na_rep="NA")


def _numeric_max_abs_difference(actual: pd.DataFrame, expected: pd.DataFrame) -> float:
    common = actual.columns.intersection(expected.columns)
    maxima = []
    for column in common:
        a = pd.to_numeric(actual[column], errors="coerce")
        e = pd.to_numeric(expected[column], errors="coerce")
        valid = a.notna() & e.notna()
        if valid.any():
            maxima.append(
                float(
                    np.max(
                        np.abs(
                            a[valid].to_numpy(dtype=float) - e[valid].to_numpy(dtype=float)
                        )
                    )
                )
            )
    return max(maxima, default=0.0)


def compare_reference(generated_root: Path) -> pd.DataFrame:
    """Compare regenerated scientific artifacts with the approved references."""
    rows = []
    for behavior in BEHAVIORS:
        generated = generated_root / f"{behavior}_cv"
        reference = ROOT / "results" / f"{behavior}_cv"
        for filename in REFERENCE_FILES:
            actual_path = generated / filename
            expected_path = reference / filename
            byte_identical = actual_path.read_bytes() == expected_path.read_bytes()
            max_abs = 0.0
            numeric_match = True
            if filename.endswith(".csv"):
                actual = read_csv(actual_path)
                expected = read_csv(expected_path)
                max_abs = _numeric_max_abs_difference(actual, expected)
                numeric_match = (
                    actual.shape == expected.shape
                    and actual.columns.tolist() == expected.columns.tolist()
                    and max_abs <= NUMERIC_TOLERANCE
                )
            rows.append(
                {
                    "behavior": behavior,
                    "artifact": filename,
                    "byte_identical": byte_identical,
                    "numeric_tolerance": NUMERIC_TOLERANCE,
                    "max_abs_numeric_difference": max_abs,
                    "numeric_match": numeric_match,
                    "reference_sha256": sha256(expected_path),
                    "regenerated_sha256": sha256(actual_path),
                }
            )
    result = pd.DataFrame(rows)
    if not result.byte_identical.all() or not result.numeric_match.all():
        failed = result.loc[~(result.byte_identical & result.numeric_match), ["behavior", "artifact"]]
        raise ValueError(f"Regenerated scientific artifacts differ from reference:\n{failed}")
    return result


@lru_cache(maxsize=1)
def _support_and_scores():
    """Load the outcome-independent five-space matrix once per reproduction."""
    return human_recall.prepare_scores()


def _criterion_and_scores(behavior: str):
    support, scores = _support_and_scores()
    criterion = human_recall.load_recall() if behavior == "recall" else human_recognition.load_recognition()
    aligned = pd.Series(
        [criterion.loc[normalize_word(name)] for name in scores.index],
        index=scores.index,
        dtype=float,
    )
    return support, scores, aligned


def audit_folds(behavior: str, directory: Path) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    """Independently reconstruct every fit and its fold-specific mean benchmark."""
    runner = RUNNER[behavior]
    outcome = OUTCOME[behavior]
    support, scores, observed = _criterion_and_scores(behavior)
    folds = read_csv(directory / "fold_predictions.csv")
    validate_predictions(folds, scores.index, ORDER, outcome=outcome)

    expected_rows = []
    for space in ORDER:
        x = scores[space].to_numpy(dtype=float)
        y = observed.to_numpy(dtype=float)
        block = folds[folds.space == space].sort_values("fold")
        for held_out, row in enumerate(block.itertuples(index=False)):
            train = np.arange(len(y)) != held_out
            fit = fit_calibration(x[train].copy(), y[train].copy())
            prediction = float(fit.predict(x[held_out]))
            benchmark = float(y[train].mean())
            expected_rows.append(
                {
                    "behavior": behavior,
                    "space": space,
                    "fold": int(row.fold),
                    "held_out_list": row.held_out_list,
                    "training_count": int(row.training_count),
                    "expected_training_count": int(train.sum()),
                    "expected_intercept": fit.intercept,
                    "observed_intercept": row.intercept,
                    "intercept_abs_difference": abs(fit.intercept - row.intercept),
                    "expected_slope": fit.slope,
                    "observed_slope": row.slope,
                    "slope_abs_difference": abs(fit.slope - row.slope),
                    "expected_prediction": prediction,
                    "observed_prediction": getattr(row, f"predicted_{outcome}"),
                    "prediction_abs_difference": abs(
                        prediction - getattr(row, f"predicted_{outcome}")
                    ),
                    "training_mean_prediction": benchmark,
                    "held_out_once_for_space": True,
                }
            )
    audit = pd.DataFrame(expected_rows)
    if (
        len(audit) != len(ORDER) * len(scores)
        or audit.duplicated(["space", "held_out_list"]).any()
        or not (audit.training_count == audit.expected_training_count).all()
        or audit[["intercept_abs_difference", "slope_abs_difference", "prediction_abs_difference"]]
        .to_numpy()
        .max()
        > NUMERIC_TOLERANCE
    ):
        raise ValueError(f"{behavior}: fold reconstruction failed")

    # Check the full regenerated metrics and paired intervals independently.
    expected_metrics = runner.summarize(folds, scores.index)
    actual_metrics = read_csv(directory / "metrics.csv")
    pd.testing.assert_frame_equal(
        actual_metrics,
        expected_metrics,
        check_exact=False,
        rtol=0,
        atol=NUMERIC_TOLERANCE,
    )
    predictions = folds.pivot(
        index="held_out_list", columns="space", values=f"predicted_{outcome}"
    ).loc[scores.index, list(ORDER)]
    intervals, differences = paired_rmse_bootstrap(
        observed, predictions, ORDER, seed=SEED[behavior]
    )
    pd.testing.assert_frame_equal(
        read_csv(directory / "bootstrap_intervals.csv"),
        intervals,
        check_exact=False,
        rtol=0,
        atol=NUMERIC_TOLERANCE,
    )
    pd.testing.assert_frame_equal(
        read_csv(directory / "pairwise_rmse_differences.csv"),
        differences,
        check_exact=False,
        rtol=0,
        atol=NUMERIC_TOLERANCE,
    )
    return audit, observed, predictions


def benchmark_comparison(
    behavior: str, observed: pd.Series, predictions: pd.DataFrame, metrics: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Add a fold-specific training-mean comparator under the same bootstrap."""
    y = observed.to_numpy(dtype=float)
    benchmark = np.array([(y.sum() - value) / (len(y) - 1) for value in y], dtype=float)
    methods = list(ORDER) + ["training_mean"]
    combined = np.column_stack([predictions.loc[observed.index, list(ORDER)].to_numpy(), benchmark])
    intervals, differences = paired_rmse_bootstrap(
        observed, combined, methods, seed=SEED[behavior]
    )
    intervals = intervals.set_index("space")
    metrics = metrics.set_index("space")
    rows = []
    for method in methods:
        pred = benchmark if method == "training_mean" else predictions[method].to_numpy()
        rows.append(
            {
                "behavior": behavior,
                "method": method,
                "label": "LOO training mean" if method == "training_mean" else LABELS[method],
                "method_type": "benchmark" if method == "training_mean" else "representation",
                "n_lists": len(y),
                "rmse": intervals.loc[method, "estimate"],
                "mae": float(np.mean(np.abs(pred - y))),
                "rmse_ci_lower": intervals.loc[method, "ci_lower"],
                "rmse_ci_upper": intervals.loc[method, "ci_upper"],
                "confidence_level": intervals.loc[method, "confidence_level"],
                "bootstrap_n": int(intervals.loc[method, "bootstrap_n"]),
                "seed": int(intervals.loc[method, "seed"]),
                "interval_definition": "paired-list percentile bootstrap conditional on completed OOF predictions",
            }
        )
        if method != "training_mean":
            if abs(metrics.loc[method, "rmse"] - intervals.loc[method, "estimate"]) > NUMERIC_TOLERANCE:
                raise ValueError(f"{behavior}/{method}: augmented bootstrap changed model RMSE")

    pair_rows = []
    for method in ORDER:
        row = differences[
            (differences.space_a == method) & (differences.space_b == "training_mean")
        ].iloc[0]
        model_error = np.abs(predictions[method].to_numpy() - y)
        benchmark_error = np.abs(benchmark - y)
        equal_error = np.isclose(
            model_error, benchmark_error, rtol=0, atol=NUMERIC_TOLERANCE
        )
        pair_rows.append(
            {
                "behavior": behavior,
                "space": method,
                "label": LABELS[method],
                "model_rmse_minus_training_mean_rmse": row.rmse_difference,
                "ci_lower": row.ci_lower,
                "ci_upper": row.ci_upper,
                "model_better_list_count": int(
                    ((model_error < benchmark_error) & ~equal_error).sum()
                ),
                "equal_absolute_error_count": int(equal_error.sum()),
                "benchmark_better_list_count": int(
                    ((model_error > benchmark_error) & ~equal_error).sum()
                ),
                "confidence_level": row.confidence_level,
                "bootstrap_n": int(row.bootstrap_n),
                "seed": int(row.seed),
            }
        )
    return pd.DataFrame(rows), pd.DataFrame(pair_rows)


def plot_headline(table_path: Path, png_path: Path, svg_path: Path) -> pd.DataFrame:
    """Plot only values read back from the serialized benchmark source table."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MultipleLocator

    table = read_csv(table_path)
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "svg.hashsalt": "drm-human-results-reproducibility-v1",
        }
    ):
        fig, axes = plt.subplots(1, 2, figsize=(12.2, 6.1), sharey=True)
        upper = table.rmse_ci_upper.max() * 1.12
        colors = {"recall": "#286090", "recognition": "#a65424"}
        for index, (behavior, ax) in enumerate(zip(BEHAVIORS, axes)):
            block = table[table.behavior == behavior]
            models = block[block.method_type == "representation"].set_index("method").loc[list(ORDER)]
            baseline = block[block.method == "training_mean"].iloc[0]
            x = np.arange(len(ORDER))
            errors = np.vstack(
                [models.rmse - models.rmse_ci_lower, models.rmse_ci_upper - models.rmse]
            )
            ax.axhspan(
                baseline.rmse_ci_lower,
                baseline.rmse_ci_upper,
                color="#69757f",
                alpha=0.12,
                zorder=0,
            )
            ax.axhline(
                baseline.rmse,
                color="#4f5961",
                linestyle="--",
                linewidth=1.6,
                zorder=1,
            )
            ax.errorbar(
                x,
                models.rmse,
                yerr=errors,
                fmt="o",
                markersize=8,
                color=colors[behavior],
                ecolor="#566371",
                capsize=5,
                elinewidth=1.6,
                zorder=3,
            )
            labels = [LABELS[key].replace("Bare DistilBERT", "Bare\nDistilBERT") for key in ORDER]
            ax.set_xticks(x, labels, rotation=25, ha="right", rotation_mode="anchor")
            ax.set_xlim(-0.5, len(ORDER) - 0.5)
            ax.set_ylim(0, upper)
            ax.yaxis.set_major_locator(MultipleLocator(0.05))
            ax.grid(axis="y", alpha=0.22, linewidth=0.7, zorder=0)
            ax.set_title(
                f'{chr(ord("A") + index)}  False {behavior}  |  N = {int(baseline.n_lists)}',
                loc="left",
                fontsize=13,
                fontweight="bold",
                pad=14,
            )
        axes[0].set_ylabel("Pooled held-out RMSE")
        handles = [
            Line2D([0], [0], marker="o", color="none", markerfacecolor="#286090",
                   markeredgecolor="#286090", label="Representation RMSE (95% interval)"),
            Line2D([0], [0], color="#4f5961", linestyle="--", linewidth=1.6,
                   label="LOO training-mean benchmark"),
        ]
        fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.975, 0.955), frameon=False)
        fig.suptitle(
            "Five similarity representations predict human false memory",
            fontsize=17,
            x=0.08,
            ha="left",
        )
        fig.text(
            0.08,
            0.875,
            "Fixed signed-cubic global-matching model · Leave-one-list-out prediction · Lower RMSE = better",
            fontsize=10.5,
            color="#3d4750",
        )
        fig.text(
            0.08,
            0.035,
            "Points: pooled held-out RMSE. Error bars and gray benchmark bands: 95% paired-list percentile bootstrap\n"
            "intervals conditional on completed out-of-fold predictions (10,000 resamples; no calibration refitting).",
            fontsize=9.7,
            color="#3d4750",
            linespacing=1.45,
        )
        fig.subplots_adjust(left=0.08, right=0.98, bottom=0.27, top=0.76, wspace=0.13)
        png_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(png_path, dpi=300, metadata={"Software": "drm-similarity-memory"})
        fig.savefig(svg_path, metadata={"Date": None, "Creator": "drm-similarity-memory"})
        plt.close(fig)
    return table


def _output_readme() -> str:
    return """# Human-results reproducibility package

This package was generated from the pinned human-memory inputs by
`tools/reproduce_human_results.py`. The approved recall and recognition runners
were executed into `fresh/`; the canonical `results/recall_cv` and
`results/recognition_cv` directories were read only as reference outputs.

`tables/reference_comparison.csv` records byte and numerical comparisons,
`tables/fold_audit.csv` records the independent reconstruction of every fit,
`tables/headline_comparison_with_benchmark.csv` is the exact plotted source,
and `tables/model_vs_training_mean.csv` contains paired model-minus-benchmark
RMSE comparisons. The final PNG and SVG are in `figures/`.

The RMSE intervals are 95% paired-list percentile bootstrap intervals,
conditional on the completed out-of-fold predictions; calibration is not
refitted within bootstrap samples. The training-mean comparator is recomputed
inside each leave-one-list-out fold from its 50 training outcomes only.
"""


def run(output_root: Path) -> dict:
    output_root = Path(output_root).resolve()
    if output_root.exists():
        raise FileExistsError(f"Fresh output directory required: {output_root}")
    protected = (ROOT / "data", ROOT / "results")
    if output_root == ROOT or any(path == output_root or path in output_root.parents for path in protected):
        raise ValueError("Output must not overwrite repository inputs or canonical results")
    fresh = output_root / "fresh"
    recall_dir = fresh / "recall_cv"
    recognition_dir = fresh / "recognition_cv"
    human_recall.run(recall_dir)
    human_recognition.run(recognition_dir)

    reference = compare_reference(fresh)
    write_csv(reference, output_root / "tables/reference_comparison.csv")

    # Reuse the established deep-trace audit used by the existing headline figure.
    build_headline_figure.assemble({"recall": recall_dir, "recognition": recognition_dir})

    audits, headline_rows, benchmark_rows = [], [], []
    for behavior, directory in (("recall", recall_dir), ("recognition", recognition_dir)):
        fold_audit, observed, predictions = audit_folds(behavior, directory)
        audits.append(fold_audit)
        comparison, paired = benchmark_comparison(
            behavior, observed, predictions, read_csv(directory / "metrics.csv")
        )
        headline_rows.append(comparison)
        benchmark_rows.append(paired)
    fold_audit = pd.concat(audits, ignore_index=True)
    headline = pd.concat(headline_rows, ignore_index=True)
    benchmark = pd.concat(benchmark_rows, ignore_index=True)
    write_csv(fold_audit, output_root / "tables/fold_audit.csv")
    headline_path = output_root / "tables/headline_comparison_with_benchmark.csv"
    write_csv(headline, headline_path)
    write_csv(benchmark, output_root / "tables/model_vs_training_mean.csv")

    png_path = output_root / "figures/human_primary_loocv_with_benchmark.png"
    svg_path = output_root / "figures/human_primary_loocv_with_benchmark.svg"
    plotted = plot_headline(headline_path, png_path, svg_path)
    pd.testing.assert_frame_equal(read_csv(headline_path), plotted, check_exact=True)

    rankings = []
    for behavior in BEHAVIORS:
        metrics = read_csv(fresh / f"{behavior}_cv" / "metrics.csv").sort_values("rank_by_rmse")
        for row in metrics.itertuples(index=False):
            rankings.append(
                {
                    "behavior": behavior,
                    "rank": int(row.rank_by_rmse),
                    "space": row.space,
                    "label": LABELS[row.space],
                    "rmse": row.rmse,
                }
            )
    ranking_table = pd.DataFrame(rankings)
    write_csv(ranking_table, output_root / "tables/model_rankings.csv")
    (output_root / "README.md").write_text(_output_readme(), encoding="utf-8")

    excluded = read_csv(recall_dir / "support.csv").query("not included").list.tolist()
    audit = {
        "analysis": "primary human-memory five-representation LOOCV reproducibility",
        "research_plan": "docs/project_plan.md",
        "specification": "models/SPEC.md",
        "designs": ["docs/recall_cv_design.md", "docs/recognition_cv_design.md"],
        "entry_points": [
            "experiments.human_recall",
            "experiments.human_recognition",
            "tools.reproduce_human_results",
        ],
        "reference_results": ["results/recall_cv", "results/recognition_cv"],
        "numeric_tolerance": {"rtol": 0, "atol": NUMERIC_TOLERANCE},
        "byte_identical_reference_artifacts": int(reference.byte_identical.sum()),
        "reference_artifacts_checked": len(reference),
        "supported_lists": 51,
        "excluded_lists": excluded,
        "representations": list(ORDER),
        "folds_per_behavior": 51,
        "training_lists_per_fold": 50,
        "fold_rows_audited": len(fold_audit),
        "all_fold_reconstructions_within_tolerance": True,
        "bootstrap": {
            "recall_seed": SEED["recall"],
            "recognition_seed": SEED["recognition"],
            "resamples": 10000,
            "confidence_level": 0.95,
            "conditions_on_completed_predictions": True,
            "refits_calibration": False,
        },
        "outputs": {
            str(path.relative_to(output_root)): sha256(path)
            for path in sorted((output_root / "tables").glob("*.csv"))
        }
        | {
            str(path.relative_to(output_root)): sha256(path)
            for path in sorted((output_root / "figures").glob("*"))
        },
    }
    (output_root / "audit.json").write_text(
        json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.output_root)
    print(json.dumps(result, indent=2, sort_keys=True))
