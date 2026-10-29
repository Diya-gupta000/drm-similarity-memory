"""Build and verify the frozen Week 1 input for similarity combinations.

This module regenerates the existing single-representation out-of-fold
predictions and joins them.  It deliberately does not calculate any combined
prediction or hybrid comparison.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from eval.cross_validation import leave_one_list_out, validate_predictions
from eval.metrics import evaluate
from experiments import human_recall, human_recognition
from models.global_matching import fit_calibration
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER, load_pairs
from tools.verify_checksums import sha256_file


OUTPUT = ROOT / "results/similarity_combination_week1"
SPACES = ("bas", "transformer", "glove", "lsa")
PUBLIC_NAMES = {
    "bas": "BAS",
    "transformer": "DistilBERT",
    "glove": "GloVe",
    "lsa": "LSA",
}
OUTPUT_NAMES = {
    "bas": "bas",
    "transformer": "distilbert",
    "glove": "glove",
    "lsa": "lsa",
}
EXPECTED_EXCLUSIONS = ("Army", "Citizen", "City", "Rubber")
PROPOSED_BOOTSTRAP_N = 10_000
PROPOSED_BOOTSTRAP_SEED = 20_261_029


def _aligned(series: pd.Series, lists: pd.Index) -> pd.Series:
    """Align a normalized source series to the canonical display list order."""

    return pd.Series(
        [series.loc[normalize_word(name)] for name in lists],
        index=lists,
        dtype=float,
    )


def regenerate_baselines():
    """Recompute four single-space LOOCV baselines from scientific inputs."""

    human_recall.verify_inputs()
    support, all_scores = human_recall.prepare_scores()
    excluded = tuple(support.loc[~support.included, "list"])
    if (
        len(all_scores) != 51
        or not all_scores.index.is_unique
        or excluded != EXPECTED_EXCLUSIONS
    ):
        raise ValueError("The audited 51-list support or exclusions changed")

    recall = _aligned(human_recall.load_recall(), all_scores.index)
    recognition = _aligned(human_recognition.load_recognition(), all_scores.index)
    recall_folds = leave_one_list_out(all_scores, recall)
    recognition_folds = leave_one_list_out(
        all_scores, recognition, outcome=human_recognition.OUTCOME
    )
    validate_predictions(recall_folds, all_scores.index, ORDER)
    validate_predictions(
        recognition_folds,
        all_scores.index,
        ORDER,
        outcome=human_recognition.OUTCOME,
    )
    return support, all_scores, recall, recognition, recall_folds, recognition_folds


def _verify_training_only(
    scores: pd.DataFrame,
    outcomes: pd.Series,
    folds: pd.DataFrame,
    predicted_column: str,
) -> None:
    """Independently reconstruct every requested fold from the other 50 rows."""

    names = scores.index.to_numpy()
    y = outcomes.to_numpy(dtype=float)
    for space in SPACES:
        x = scores[space].to_numpy(dtype=float)
        block = folds.loc[folds.space == space].set_index("held_out_list")
        for held, name in enumerate(names):
            train = np.arange(len(names)) != held
            fit = fit_calibration(x[train], y[train])
            row = block.loc[name]
            actual = np.array(
                [row[predicted_column], row.intercept, row.slope], dtype=float
            )
            expected = np.array(
                [float(fit.predict(x[held])), fit.intercept, fit.slope], dtype=float
            )
            if not np.array_equal(actual, expected):
                raise ValueError(f"Training-only fold reconstruction failed: {space}/{name}")

            # Changing only the excluded outcome must not change its own fit.
            changed = y.copy()
            changed[held] += 10.0
            perturbed = fit_calibration(x[train], changed[train])
            if not np.array_equal(
                [fit.intercept, fit.slope], [perturbed.intercept, perturbed.slope]
            ):
                raise ValueError(f"Held-out outcome leaked into fit: {space}/{name}")


def _lures(lists: pd.Index) -> pd.Series:
    pairs = load_pairs()
    mapping = pairs[["list", "critical_lure"]].drop_duplicates()
    if len(mapping) != 55 or not mapping["list"].is_unique:
        raise ValueError("Expected one authoritative critical lure per DRM list")
    mapping = mapping.set_index("list").critical_lure
    if not lists.isin(mapping.index).all():
        raise ValueError("A supported list has no critical-lure mapping")
    return mapping.loc[lists]


def _wide_predictions(
    folds: pd.DataFrame, prediction_column: str, lists: pd.Index
) -> pd.DataFrame:
    wide = folds.pivot(
        index="held_out_list", columns="space", values=prediction_column
    )
    return wide.loc[lists, list(SPACES)]


def build_analysis_input(
    scores: pd.DataFrame,
    recall: pd.Series,
    recognition: pd.Series,
    recall_folds: pd.DataFrame,
    recognition_folds: pd.DataFrame,
) -> pd.DataFrame:
    """Create one complete aligned row per list without calculating hybrids."""

    recall_wide = _wide_predictions(
        recall_folds, "predicted_false_recall", scores.index
    )
    recognition_wide = _wide_predictions(
        recognition_folds, "predicted_false_recognition", scores.index
    )
    result = pd.DataFrame(
        {
            "list_id": scores.index,
            "critical_lure": _lures(scores.index).to_numpy(),
            "observed_false_recognition_2025": recognition.to_numpy(),
            "observed_false_recall_2001": recall.to_numpy(),
        }
    )
    for space in SPACES:
        token = OUTPUT_NAMES[space]
        result[f"{token}_oof_pred_false_recognition_2025"] = recognition_wide[
            space
        ].to_numpy()
        result[f"{token}_oof_pred_false_recall_2001"] = recall_wide[
            space
        ].to_numpy()

    numeric = result.select_dtypes(include=[np.number])
    outcome_columns = [
        "observed_false_recognition_2025",
        "observed_false_recall_2001",
    ]
    if (
        len(result) != 51
        or not result.list_id.is_unique
        or result.critical_lure.eq("").any()
        or result.isna().any().any()
        or not np.isfinite(numeric.to_numpy()).all()
        or not result[outcome_columns].apply(lambda column: column.between(0, 1).all()).all()
    ):
        raise ValueError("Invalid Week 1 analysis input")
    return result


def _saved_folds(outcome: str) -> pd.DataFrame:
    path = ROOT / f"results/{outcome}_cv/fold_predictions.csv"
    return pd.read_csv(path, float_precision="round_trip")


def verify_saved_baselines(
    recall_folds: pd.DataFrame, recognition_folds: pd.DataFrame
) -> pd.DataFrame:
    """Compare regenerated predictions and errors to committed baseline outputs."""

    configurations = (
        (
            "false_recall_2001",
            recall_folds,
            _saved_folds("recall"),
            "observed_false_recall",
            "predicted_false_recall",
            ROOT / "results/recall_cv/metrics.csv",
        ),
        (
            "false_recognition_2025",
            recognition_folds,
            _saved_folds("recognition"),
            "observed_false_recognition",
            "predicted_false_recognition",
            ROOT / "results/recognition_cv/metrics.csv",
        ),
    )
    rows = []
    for outcome, regenerated, saved, observed_col, predicted_col, metrics_path in configurations:
        saved_metrics = pd.read_csv(metrics_path, float_precision="round_trip").set_index(
            "space"
        )
        for space in SPACES:
            current = regenerated.loc[regenerated.space == space].sort_values(
                "held_out_list"
            )
            prior = saved.loc[saved.space == space].sort_values("held_out_list")
            compare_columns = [
                "fold",
                "held_out_list",
                observed_col,
                "raw_model_score",
                predicted_col,
                "training_count",
                "intercept",
                "slope",
                "out_of_range",
            ]
            exact_match = current[compare_columns].reset_index(drop=True).equals(
                prior[compare_columns].reset_index(drop=True)
            )
            metrics = evaluate(
                current[observed_col],
                current[predicted_col],
                current[predicted_col],
            )
            saved_row = saved_metrics.loc[space]
            if (
                not exact_match
                or metrics["rmse"] != saved_row.rmse
                or metrics["mae"] != saved_row.mae
            ):
                raise ValueError(f"Saved baseline mismatch: {outcome}/{space}")
            rows.append(
                {
                    "outcome": outcome,
                    "representation": PUBLIC_NAMES[space],
                    "repository_space": space,
                    "n_lists": len(current),
                    "rmse_recomputed": metrics["rmse"],
                    "rmse_saved": saved_row.rmse,
                    "rmse_absolute_difference": abs(metrics["rmse"] - saved_row.rmse),
                    "mae_recomputed": metrics["mae"],
                    "mae_saved": saved_row.mae,
                    "mae_absolute_difference": abs(metrics["mae"] - saved_row.mae),
                    "zero_slope_fold_count": int((current.slope == 0).sum()),
                    "out_of_range_prediction_count": int(current.out_of_range.sum()),
                    "saved_fold_predictions_exact_match": exact_match,
                }
            )
    return pd.DataFrame(rows)


def _hashes(paths) -> dict[str, str]:
    result = {}
    for path in sorted({Path(path) for path in paths}):
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            # Clean-room test or reproduction outputs may live outside the repo.
            label = path.name
        if label in result:
            raise ValueError(f"Duplicate provenance hash label: {label}")
        result[label] = sha256_file(path)
    return result


def _read_saved_provenance(outcome: str) -> dict:
    path = ROOT / f"results/{outcome}_cv/provenance.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        "path": str(path.relative_to(ROOT)),
        "generating_commit": data["commit"],
        "folds": data["folds"],
        "primary_metric": data["primary_metric"],
        "input_hashes": data["input_hashes"],
    }


def _results_readme(verification: pd.DataFrame) -> str:
    table = verification[
        ["outcome", "representation", "n_lists", "rmse_recomputed", "mae_recomputed"]
    ].copy()
    for column in ["rmse_recomputed", "mae_recomputed"]:
        table[column] = table[column].map(lambda value: f"{value:.6f}")
    rows = "\n".join(
        "| " + " | ".join(map(str, row)) + " |"
        for row in table.itertuples(index=False, name=None)
    )
    return f"""# Similarity-combination experiment: Week 1 inputs

This directory contains only verified single-representation inputs. No hybrid
prediction, hybrid metric, hybrid bootstrap, or hybrid ranking is calculated.

`analysis_input.csv` has one row for each of the 51 common-support DRM lists.
It contains the approved 2025 CD_Raw false-recognition outcome, the 2001 false-
recall outcome, and independently calibrated leave-one-list-out predictions for
BAS, DistilBERT, GloVe, and LSA. `list_id` preserves the canonical title-cased
Appendix A identifier; `critical_lure` preserves Appendix B's source token.

`baseline_verification.csv` records exact comparison with the committed recall
and recognition fold files. Every saved prediction, observed outcome, raw echo,
fold coefficient, fold number, training count, and range flag matched.

| outcome | representation | n_lists | RMSE | MAE |
| --- | --- | ---: | ---: | ---: |
{rows}

The authoritative source audit and Week 2 readiness notes are in
`../../docs/similarity_combination_week1_audit.md`. The protocol is in
`../../docs/similarity_combination_protocol.md`; its bootstrap count and seed
remain proposed pending team approval.

Reproduce with:

```text
.venv/bin/python -m experiments.similarity_combination_week1
```
"""


def run(output: Path = OUTPUT) -> tuple[pd.DataFrame, pd.DataFrame]:
    (
        support,
        scores,
        recall,
        recognition,
        recall_folds,
        recognition_folds,
    ) = regenerate_baselines()
    _verify_training_only(scores, recall, recall_folds, "predicted_false_recall")
    _verify_training_only(
        scores,
        recognition,
        recognition_folds,
        "predicted_false_recognition",
    )
    analysis_input = build_analysis_input(
        scores,
        recall,
        recognition,
        recall_folds,
        recognition_folds,
    )
    verification = verify_saved_baselines(recall_folds, recognition_folds)

    output = Path(output).resolve()
    if output == ROOT / "data" or ROOT / "data" in output.parents:
        raise ValueError("Cannot write Week 1 outputs into scientific inputs")
    output.mkdir(parents=True, exist_ok=True)
    analysis_path = output / "analysis_input.csv"
    verification_path = output / "baseline_verification.csv"
    readme_path = output / "README.md"
    analysis_input.to_csv(analysis_path, index=False, float_format="%.17g")
    verification.to_csv(verification_path, index=False, float_format="%.17g")
    readme_path.write_text(_results_readme(verification), encoding="utf-8")

    input_paths = {
        ROOT / "data/v1.0/README.md",
        ROOT / "data/v1.0/SHA256SUMS",
        ROOT / "data/v1.0/appendix_a.csv",
        ROOT / "data/v1.0/appendix_b.csv",
        ROOT / "data/criterion/README.md",
        ROOT / "data/criterion/SHA256SUMS",
        ROOT / "data/criterion/chang_2025.csv",
        ROOT / "data/criterion.csv",
        ROOT / "data/lsa/required_vectors.npz",
        ROOT / "data/lsa/metadata.json",
        ROOT / "data/embeddings/required_vectors.npz",
        ROOT / "data/embeddings/metadata.json",
        ROOT / "data/transformer/required_vectors.npz",
        ROOT / "data/transformer/metadata.json",
        ROOT / "data/phonemes.csv",
    }
    code_paths = {
        ROOT / "experiments/similarity_combination_week1.py",
        ROOT / "experiments/human_recall.py",
        ROOT / "experiments/human_recognition.py",
        ROOT / "eval/cross_validation.py",
        ROOT / "eval/metrics.py",
        ROOT / "models/echo.py",
        ROOT / "models/global_matching.py",
        ROOT / "models/support.py",
        ROOT / "similarity/published_bas.py",
        ROOT / "similarity/lsa.py",
        ROOT / "similarity/static_embeddings.py",
        ROOT / "similarity/transformer_embeddings.py",
        ROOT / "similarity/phonological.py",
        ROOT / "tools/correlate_similarity_spaces.py",
    }
    provenance = {
        "command": ".venv/bin/python -m experiments.similarity_combination_week1",
        "branch": subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip(),
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "data_versions": {
            "stimuli_and_2001_outcomes": "data/v1.0 immutable verified release",
            "recognition_2025": "Chang et al. (2025) CD_Raw in data/criterion/chang_2025.csv",
        },
        "input_hashes": _hashes(input_paths),
        "code_hashes": _hashes(code_paths),
        "saved_baselines": {
            "recall": _read_saved_provenance("recall"),
            "recognition": _read_saved_provenance("recognition"),
        },
        "included_list_count": len(scores),
        "included_lists": scores.index.tolist(),
        "excluded_lists": support.loc[~support.included, "list"].tolist(),
        "representations": [PUBLIC_NAMES[space] for space in SPACES],
        "echo": "sum of 15 signed cubed studied-word/critical-lure similarities",
        "calibration": "training-only affine intercept plus nonnegative slope; no clipping",
        "folds": "leave-one-list-out; 50 training lists per prediction",
        "validations": {
            "unique_complete_51_list_input": True,
            "finite_predictions": True,
            "outcomes_within_zero_one": True,
            "identical_list_alignment": True,
            "training_only_fold_reconstruction": True,
            "held_out_outcome_perturbation_invariant": True,
            "saved_fold_predictions_exact_match": True,
        },
        "week2_bootstrap_settings_status": "proposed; team approval required",
        "proposed_bootstrap_n": PROPOSED_BOOTSTRAP_N,
        "proposed_bootstrap_seed": PROPOSED_BOOTSTRAP_SEED,
        "output_hashes": _hashes([analysis_path, verification_path, readme_path]),
    }
    (output / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return analysis_input, verification


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    analysis_input, verification = run(parser.parse_args().output_dir)
    print(
        f"Wrote {len(analysis_input)} aligned Week 1 rows; "
        f"verified {len(verification)} single-representation baselines."
    )


if __name__ == "__main__":
    main()
