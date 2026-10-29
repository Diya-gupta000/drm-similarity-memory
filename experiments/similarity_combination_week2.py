"""Evaluate the four frozen 50/50 combinations from Week 1 OOF predictions."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from similarity.common import ROOT
from tools.verify_checksums import sha256_file


WEEK1_DIR = ROOT / "results/similarity_combination_week1"
WEEK1_INPUT = WEEK1_DIR / "analysis_input.csv"
WEEK1_INPUT_SHA256 = "cd8b905103fcb8401479d2666f640f3715ed033b2dbbd18c34a6bbcc76a2fc93"
OUTPUT = ROOT / "results/similarity_combination_week2"

BOOTSTRAP_N = 10_000
BOOTSTRAP_SEED = 20_261_029
CONFIDENCE_LEVEL = 0.95

MODELS = ("bas", "distilbert", "glove", "lsa")
MODEL_LABELS = {
    "bas": "BAS",
    "distilbert": "DistilBERT",
    "glove": "GloVe",
    "lsa": "LSA",
}
COMBINATIONS = (
    ("bas_distilbert", "BAS + DistilBERT", "bas", "distilbert"),
    ("bas_glove", "BAS + GloVe", "bas", "glove"),
    ("distilbert_glove", "DistilBERT + GloVe", "distilbert", "glove"),
    ("bas_lsa", "BAS + LSA", "bas", "lsa"),
)
OUTCOMES = (
    (
        "false_recognition_2025",
        "False recognition (2025 CD_Raw)",
        "observed_false_recognition_2025",
    ),
    (
        "false_recall_2001",
        "False recall (2001)",
        "observed_false_recall_2001",
    ),
)


def prediction_column(model: str, outcome: str) -> str:
    return f"{model}_oof_pred_{outcome}"


def _rmse(observed, prediction) -> float:
    y = np.asarray(observed, dtype=float)
    p = np.asarray(prediction, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or not len(y):
        raise ValueError("RMSE requires matching nonempty vectors")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("RMSE requires finite vectors")
    return float(np.sqrt(np.mean((p - y) ** 2)))


def _mae(observed, prediction) -> float:
    y = np.asarray(observed, dtype=float)
    p = np.asarray(prediction, dtype=float)
    if y.ndim != 1 or y.shape != p.shape or not len(y):
        raise ValueError("MAE requires matching nonempty vectors")
    if not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("MAE requires finite vectors")
    return float(np.mean(np.abs(p - y)))


def _verify_week1_provenance() -> None:
    provenance_path = WEEK1_DIR / "provenance.json"
    verification_path = WEEK1_DIR / "baseline_verification.csv"
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    hashes = provenance.get("output_hashes", {})
    expected_input = hashes.get(
        "results/similarity_combination_week1/analysis_input.csv"
    )
    expected_verification = hashes.get(
        "results/similarity_combination_week1/baseline_verification.csv"
    )
    if expected_input != WEEK1_INPUT_SHA256:
        raise ValueError("Week 1 provenance does not contain the frozen input hash")
    if sha256_file(verification_path) != expected_verification:
        raise ValueError("Week 1 baseline-verification file changed")


def load_week1_input() -> pd.DataFrame:
    """Load and validate the immutable Week 1 predictions without regenerating."""

    if sha256_file(WEEK1_INPUT) != WEEK1_INPUT_SHA256:
        raise ValueError("Frozen Week 1 analysis-input SHA-256 mismatch")
    _verify_week1_provenance()
    table = pd.read_csv(WEEK1_INPUT, float_precision="round_trip")
    required = ["list_id", "critical_lure"]
    for outcome, _, observed_column in OUTCOMES:
        required.append(observed_column)
        required.extend(prediction_column(model, outcome) for model in MODELS)
    if list(table.columns) != required[:2] + [
        OUTCOMES[0][2],
        OUTCOMES[1][2],
        prediction_column("bas", OUTCOMES[0][0]),
        prediction_column("bas", OUTCOMES[1][0]),
        prediction_column("distilbert", OUTCOMES[0][0]),
        prediction_column("distilbert", OUTCOMES[1][0]),
        prediction_column("glove", OUTCOMES[0][0]),
        prediction_column("glove", OUTCOMES[1][0]),
        prediction_column("lsa", OUTCOMES[0][0]),
        prediction_column("lsa", OUTCOMES[1][0]),
    ]:
        raise ValueError("Week 1 analysis-input schema or column order changed")
    numeric = table.loc[:, required[2:]]
    if (
        len(table) != 51
        or not table.list_id.is_unique
        or table[["list_id", "critical_lure"]].eq("").any().any()
        or table[required].isna().any().any()
        or not np.isfinite(numeric.to_numpy(dtype=float)).all()
        or not table[[item[2] for item in OUTCOMES]]
        .apply(lambda column: column.between(0, 1).all())
        .all()
    ):
        raise ValueError("Week 1 analysis input is incomplete or invalid")
    return table


def verify_baseline_metrics(table: pd.DataFrame) -> pd.DataFrame:
    """Recompute individual metrics and compare them to Week 1 documentation."""

    saved = pd.read_csv(
        WEEK1_DIR / "baseline_verification.csv", float_precision="round_trip"
    )
    rows = []
    for outcome, _, observed_column in OUTCOMES:
        y = table[observed_column].to_numpy(dtype=float)
        for model in MODELS:
            p = table[prediction_column(model, outcome)].to_numpy(dtype=float)
            rmse = _rmse(y, p)
            mae = _mae(y, p)
            prior = saved.loc[
                (saved.outcome == outcome)
                & (saved.representation == MODEL_LABELS[model])
            ]
            if len(prior) != 1:
                raise ValueError(f"Missing Week 1 baseline row: {outcome}/{model}")
            prior = prior.iloc[0]
            if rmse != prior.rmse_recomputed or mae != prior.mae_recomputed:
                raise ValueError(f"Week 1 baseline metric changed: {outcome}/{model}")
            rows.append(
                {
                    "outcome": outcome,
                    "model_id": model,
                    "model_label": MODEL_LABELS[model],
                    "model_type": "individual",
                    "n_lists": len(table),
                    "rmse": rmse,
                    "mae": mae,
                }
            )
    return pd.DataFrame(rows)


def build_hybrid_predictions(table: pd.DataFrame) -> pd.DataFrame:
    """Average calibrated OOF predictions with fixed 50/50 weights."""

    rows = []
    for outcome, _, observed_column in OUTCOMES:
        for hybrid_id, hybrid_label, component_a, component_b in COMBINATIONS:
            a = table[prediction_column(component_a, outcome)].to_numpy(dtype=float)
            b = table[prediction_column(component_b, outcome)].to_numpy(dtype=float)
            hybrid = 0.5 * a + 0.5 * b
            for index, source in enumerate(table.itertuples(index=False), start=1):
                rows.append(
                    {
                        "outcome": outcome,
                        "hybrid_id": hybrid_id,
                        "hybrid_label": hybrid_label,
                        "component_a": component_a,
                        "component_b": component_b,
                        "list_index": index,
                        "list_id": source.list_id,
                        "critical_lure": source.critical_lure,
                        "observed": float(table.loc[index - 1, observed_column]),
                        "component_a_prediction": float(a[index - 1]),
                        "component_b_prediction": float(b[index - 1]),
                        "hybrid_prediction": float(hybrid[index - 1]),
                    }
                )
    result = pd.DataFrame(rows)
    if (
        len(result) != 51 * len(OUTCOMES) * len(COMBINATIONS)
        or result.duplicated(["outcome", "hybrid_id", "list_id"]).any()
        or result.isna().any().any()
        or set(result.hybrid_id) != {item[0] for item in COMBINATIONS}
        or not np.isfinite(
            result[
                [
                    "observed",
                    "component_a_prediction",
                    "component_b_prediction",
                    "hybrid_prediction",
                ]
            ].to_numpy()
        ).all()
        or not np.array_equal(
            result.hybrid_prediction.to_numpy(),
            (
                0.5 * result.component_a_prediction
                + 0.5 * result.component_b_prediction
            ).to_numpy(),
        )
    ):
        raise ValueError("Invalid fixed-weight hybrid predictions")
    return result


def calculate_performance(
    table: pd.DataFrame, hybrids: pd.DataFrame, individual: pd.DataFrame
) -> pd.DataFrame:
    rows = individual.to_dict("records")
    for outcome, _, _ in OUTCOMES:
        for hybrid_id, hybrid_label, _, _ in COMBINATIONS:
            block = hybrids.loc[
                (hybrids.outcome == outcome) & (hybrids.hybrid_id == hybrid_id)
            ].sort_values("list_index")
            rows.append(
                {
                    "outcome": outcome,
                    "model_id": hybrid_id,
                    "model_label": hybrid_label,
                    "model_type": "hybrid",
                    "n_lists": len(block),
                    "rmse": _rmse(block.observed, block.hybrid_prediction),
                    "mae": _mae(block.observed, block.hybrid_prediction),
                }
            )
    result = pd.DataFrame(rows)
    result["outcome_order"] = result.outcome.map(
        {outcome: index for index, (outcome, _, _) in enumerate(OUTCOMES)}
    )
    result["model_type_order"] = result.model_type.map({"individual": 0, "hybrid": 1})
    model_order = list(MODELS) + [item[0] for item in COMBINATIONS]
    result["model_order"] = result.model_id.map(
        {model: index for index, model in enumerate(model_order)}
    )
    result = result.sort_values(
        ["outcome_order", "model_type_order", "model_order"]
    ).drop(columns=["outcome_order", "model_type_order", "model_order"])
    if len(result) != len(OUTCOMES) * (len(MODELS) + len(COMBINATIONS)):
        raise ValueError("Incomplete performance table")
    return result.reset_index(drop=True)


def component_comparisons(performance: pd.DataFrame) -> pd.DataFrame:
    indexed = performance.set_index(["outcome", "model_id"])
    rows = []
    for outcome, _, _ in OUTCOMES:
        for hybrid_id, hybrid_label, component_a, component_b in COMBINATIONS:
            hybrid = indexed.loc[(outcome, hybrid_id)]
            for component in (component_a, component_b):
                baseline = indexed.loc[(outcome, component)]
                rows.append(
                    {
                        "outcome": outcome,
                        "hybrid_id": hybrid_id,
                        "hybrid_label": hybrid_label,
                        "component_id": component,
                        "component_label": MODEL_LABELS[component],
                        "n_lists": int(hybrid.n_lists),
                        "hybrid_rmse": hybrid.rmse,
                        "component_rmse": baseline.rmse,
                        "rmse_difference_hybrid_minus_component": hybrid.rmse
                        - baseline.rmse,
                        "hybrid_mae": hybrid.mae,
                        "component_mae": baseline.mae,
                        "mae_difference_hybrid_minus_component": hybrid.mae
                        - baseline.mae,
                    }
                )
    return pd.DataFrame(rows)


def bootstrap_indices(
    n_lists: int = 51,
    *,
    bootstrap_n: int = BOOTSTRAP_N,
    seed: int = BOOTSTRAP_SEED,
) -> np.ndarray:
    if n_lists < 2 or bootstrap_n < 1:
        raise ValueError("Bootstrap requires at least two lists and one resample")
    return np.random.default_rng(seed).integers(
        0, n_lists, size=(bootstrap_n, n_lists), endpoint=False
    )


def paired_rmse_difference_distribution(
    observed, hybrid_prediction, component_prediction, indices: np.ndarray
) -> np.ndarray:
    """Return paired hybrid-minus-component RMSE for shared list draws."""

    y = np.asarray(observed, dtype=float)
    hybrid = np.asarray(hybrid_prediction, dtype=float)
    component = np.asarray(component_prediction, dtype=float)
    indices = np.asarray(indices)
    if (
        y.ndim != 1
        or y.shape != hybrid.shape
        or y.shape != component.shape
        or indices.ndim != 2
        or indices.shape[1] != len(y)
        or not np.issubdtype(indices.dtype, np.integer)
        or (indices < 0).any()
        or (indices >= len(y)).any()
        or not np.isfinite(y).all()
        or not np.isfinite(hybrid).all()
        or not np.isfinite(component).all()
    ):
        raise ValueError("Paired RMSE bootstrap requires aligned finite vectors")
    hybrid_squared = (hybrid - y) ** 2
    component_squared = (component - y) ** 2
    hybrid_rmse = np.sqrt(hybrid_squared[indices].mean(axis=1))
    component_rmse = np.sqrt(component_squared[indices].mean(axis=1))
    return hybrid_rmse - component_rmse


def bootstrap_comparisons(
    hybrids: pd.DataFrame,
    comparisons: pd.DataFrame,
    indices: np.ndarray,
) -> pd.DataFrame:
    alpha = (1 - CONFIDENCE_LEVEL) / 2
    rows = []
    for comparison in comparisons.itertuples(index=False):
        block = hybrids.loc[
            (hybrids.outcome == comparison.outcome)
            & (hybrids.hybrid_id == comparison.hybrid_id)
        ].sort_values("list_index")
        component_column = (
            "component_a_prediction"
            if comparison.component_id == block.component_a.iloc[0]
            else "component_b_prediction"
        )
        distribution = paired_rmse_difference_distribution(
            block.observed,
            block.hybrid_prediction,
            block[component_column],
            indices,
        )
        low, high = np.quantile(
            distribution, [alpha, 1 - alpha], method="linear"
        )
        rows.append(
            {
                "outcome": comparison.outcome,
                "hybrid_id": comparison.hybrid_id,
                "hybrid_label": comparison.hybrid_label,
                "component_id": comparison.component_id,
                "component_label": comparison.component_label,
                "metric": "rmse",
                "difference_definition": "hybrid_rmse_minus_component_rmse",
                "estimate": comparison.rmse_difference_hybrid_minus_component,
                "ci_lower": float(low),
                "ci_upper": float(high),
                "confidence_level": CONFIDENCE_LEVEL,
                "bootstrap_n": len(indices),
                "seed": BOOTSTRAP_SEED,
                "n_lists": indices.shape[1],
                "negative_favors_hybrid": True,
            }
        )
    result = pd.DataFrame(rows)
    if len(result) != len(OUTCOMES) * len(COMBINATIONS) * 2:
        raise ValueError("Incomplete bootstrap comparison table")
    return result


def _markdown_table(frame: pd.DataFrame, decimals: int = 6) -> str:
    def display(value):
        if isinstance(value, (float, np.floating)):
            return f"{value:.{decimals}f}"
        return str(value)

    rows = [
        "| " + " | ".join(frame.columns) + " |",
        "| " + " | ".join(["---"] * len(frame.columns)) + " |",
    ]
    rows.extend(
        "| " + " | ".join(display(value) for value in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    )
    return "\n".join(rows)


def _results_readme(
    performance: pd.DataFrame,
    comparisons: pd.DataFrame,
    bootstrap: pd.DataFrame,
) -> str:
    sections = []
    for outcome, label, _ in OUTCOMES:
        metrics = performance.loc[performance.outcome == outcome, [
            "model_label", "model_type", "n_lists", "rmse", "mae"
        ]].rename(columns={
            "model_label": "model",
            "model_type": "type",
            "n_lists": "N",
            "rmse": "RMSE",
            "mae": "MAE",
        })
        intervals = bootstrap.loc[bootstrap.outcome == outcome, [
            "hybrid_label", "component_label", "estimate", "ci_lower", "ci_upper"
        ]].rename(columns={
            "hybrid_label": "hybrid",
            "component_label": "component",
            "estimate": "RMSE difference",
            "ci_lower": "95% CI lower",
            "ci_upper": "95% CI upper",
        })
        sections.append(
            f"## {label}\n\n### Individual and hybrid accuracy\n\n"
            + _markdown_table(metrics)
            + "\n\n### Paired RMSE comparisons\n\n"
            + _markdown_table(intervals)
        )
    below = bootstrap.loc[bootstrap.ci_upper < 0]
    above = bootstrap.loc[bootstrap.ci_lower > 0]
    crossing = bootstrap.loc[(bootstrap.ci_lower <= 0) & (bootstrap.ci_upper >= 0)]
    findings = (
        f"Across the 16 planned outcome-by-hybrid-by-component comparisons, "
        f"{len(below)} paired percentile interval(s) were wholly below zero, "
        f"{len(above)} were wholly above zero, and {len(crossing)} included zero. "
        "These are descriptive, unadjusted intervals over 51 published lists; "
        "they do not establish a uniquely superior representation or participant-level effect."
    )
    return f"""# Similarity-combination experiment: Week 2 results

## Methods

The frozen Week 1 input SHA-256 was verified before calculation. For each of
the 51 lists and each outcome, each hybrid is exactly the arithmetic mean of
its two calibrated out-of-fold component predictions. No raw similarity was
averaged, no new calibration was fitted, no prediction was clipped, and no
weight or model pair was selected from the outcomes.

RMSE is primary and MAE is supplementary. Paired uncertainty uses 10,000
nonparametric list resamples from NumPy `default_rng` (PCG64), seed 20261029.
The same list-index matrix is used for every model comparison, and calibrations
are not refitted. Differences are hybrid RMSE minus component RMSE; negative
values favor the hybrid.

## Findings summary

{findings}

{(chr(10) * 2).join(sections)}

## Files and reproduction

- `hybrid_predictions.csv`: list-level component and 50/50 hybrid predictions.
- `performance.csv`: individual and hybrid RMSE/MAE.
- `component_comparisons.csv`: point differences versus both components.
- `bootstrap_rmse_differences.csv`: all paired RMSE intervals.
- `provenance.json`: frozen-input, code, resample-index, and output hashes.

```text
.venv/bin/python -m experiments.similarity_combination_week2
```

The bootstrap conditions on completed out-of-fold predictions. Overlapping
LOOCV training sets, multiple planned comparisons, and the absence of
participant-level resampling limit inference.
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
    before_hash = sha256_file(WEEK1_INPUT)
    table = load_week1_input()
    individual = verify_baseline_metrics(table)
    hybrids = build_hybrid_predictions(table)
    performance = calculate_performance(table, hybrids, individual)
    comparisons = component_comparisons(performance)
    indices = bootstrap_indices(len(table))
    bootstrap = bootstrap_comparisons(hybrids, comparisons, indices)
    if sha256_file(WEEK1_INPUT) != before_hash or before_hash != WEEK1_INPUT_SHA256:
        raise ValueError("Week 1 input changed during Week 2 execution")

    output = Path(output).resolve()
    if output == ROOT / "data" or ROOT / "data" in output.parents:
        raise ValueError("Cannot write Week 2 outputs into scientific inputs")
    output.mkdir(parents=True, exist_ok=True)
    outputs = {
        "hybrid_predictions.csv": hybrids,
        "performance.csv": performance,
        "component_comparisons.csv": comparisons,
        "bootstrap_rmse_differences.csv": bootstrap,
    }
    for name, frame in outputs.items():
        frame.to_csv(output / name, index=False, float_format="%.17g")
    readme = output / "README.md"
    readme.write_text(
        _results_readme(performance, comparisons, bootstrap), encoding="utf-8"
    )

    index_hash = hashlib.sha256(indices.tobytes(order="C")).hexdigest()
    output_paths = [output / name for name in outputs] + [readme]
    provenance = {
        "command": ".venv/bin/python -m experiments.similarity_combination_week2",
        "branch": subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip(),
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "week1_input": str(WEEK1_INPUT.relative_to(ROOT)),
        "week1_input_sha256": before_hash,
        "week1_input_expected_sha256": WEEK1_INPUT_SHA256,
        "week1_input_unchanged": True,
        "outcomes": [item[0] for item in OUTCOMES],
        "combinations": [
            {
                "hybrid_id": hybrid_id,
                "label": label,
                "component_a": component_a,
                "component_b": component_b,
                "weights": [0.5, 0.5],
            }
            for hybrid_id, label, component_a, component_b in COMBINATIONS
        ],
        "metric": {
            "primary": "rmse",
            "supplementary": "mae",
            "difference": "hybrid_rmse_minus_component_rmse",
        },
        "bootstrap": {
            "method": "paired nonparametric list bootstrap on fixed OOF predictions",
            "generator": "numpy.default_rng (PCG64)",
            "bootstrap_n": BOOTSTRAP_N,
            "seed": BOOTSTRAP_SEED,
            "confidence_level": CONFIDENCE_LEVEL,
            "quantile_method": "linear",
            "refit_calibration": False,
            "shared_indices_for_all_comparisons": True,
            "index_matrix_sha256": index_hash,
        },
        "code_hashes": _hashes(
            [
                ROOT / "experiments/similarity_combination_week2.py",
                ROOT / "docs/similarity_combination_protocol.md",
            ]
        ),
        "week1_hashes": _hashes(
            [
                WEEK1_INPUT,
                WEEK1_DIR / "baseline_verification.csv",
                WEEK1_DIR / "provenance.json",
            ]
        ),
        "output_hashes": _hashes(output_paths),
    }
    (output / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return hybrids, performance, comparisons, bootstrap


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    _, performance, _, bootstrap = run(parser.parse_args().output_dir)
    print(
        f"Wrote {len(performance)} model-performance rows and "
        f"{len(bootstrap)} paired RMSE comparisons."
    )


if __name__ == "__main__":
    main()
