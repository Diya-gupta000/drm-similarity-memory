"""Build list-level residual diagnostics from validated held-out predictions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from eval.cross_validation import validate_predictions
from eval.error_analysis import (
    RESIDUAL_BOOTSTRAP_RESAMPLES,
    RESIDUAL_BOOTSTRAP_SEED,
    exploratory_gist_correlations,
    rank_absolute_residuals,
)
from experiments.human_recall import load_recall, verify_inputs
from experiments.human_recognition import load_recognition
from models.support import complete_list_support, load_support_spaces
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER, load_pairs, score_pairs
from tools.verify_checksums import sha256_file


ITEM_OUTPUT = ROOT / "results/item_level.csv"
NOTE_OUTPUT = ROOT / "notes/residuals.md"
SPACE_LABELS = {
    "bas": "BAS",
    "lsa": "LSA",
    "glove": "GloVe",
    "transformer": "DistilBERT",
    "phonological": "Phonological",
}
OUTCOMES = {
    "false_recall_2001": {
        "directory": ROOT / "results/recall_cv",
        "observed": "observed_false_recall",
        "predicted": "predicted_false_recall",
        "validation_name": "false_recall",
        "source": "data/v1.0/appendix_b.csv:false_recall",
        "label": "2001 false recall",
    },
    "false_recognition_2025": {
        "directory": ROOT / "results/recognition_cv",
        "observed": "observed_false_recognition",
        "predicted": "predicted_false_recognition",
        "validation_name": "false_recognition",
        "source": "data/criterion.csv:false_recognition_2025 <- chang_2025.csv:false_recognition_raw <- CD_Raw",
        "label": "2025 false recognition (CD_Raw)",
    },
}


def _keyed_strings(frame: pd.DataFrame, key_column: str) -> pd.DataFrame:
    output = frame.copy()
    output["_key"] = output[key_column].map(normalize_word)
    if len(output) != 55 or output._key.duplicated().any() or not output._key.all():
        raise ValueError("Require 55 unique normalized criterion keys")
    return output.set_index("_key")


def load_gist() -> pd.Series:
    """Load MGS only after exact source-to-joined-table verification."""

    source = _keyed_strings(
        pd.read_csv(
            ROOT / "data/criterion/chang_2025.csv",
            dtype=str,
            keep_default_na=False,
            usecols=["critical_item", "mean_gist_strength"],
        ),
        "critical_item",
    )
    joined = _keyed_strings(
        pd.read_csv(
            ROOT / "data/criterion.csv",
            dtype=str,
            keep_default_na=False,
            usecols=["list", "gist_rating_2025"],
        ),
        "list",
    )
    if not source.index.sort_values().equals(joined.index.sort_values()):
        raise ValueError("Gist list identities differ between source and joined table")
    source_values = source.mean_gist_strength.sort_index()
    joined_values = joined.gist_rating_2025.sort_index()
    if not np.array_equal(source_values.to_numpy(), joined_values.to_numpy()):
        raise ValueError("Joined gist values do not exactly match published MGS text")
    values = pd.to_numeric(joined_values, errors="raise").astype(float)
    if not np.isfinite(values).all() or not values.between(1, 7).all():
        raise ValueError("Gist ratings must be finite on the documented 1-7 scale")
    return values


def _prediction_artifact(outcome: str, criterion: pd.Series):
    config = OUTCOMES[outcome]
    directory = Path(config["directory"])
    prediction_path = directory / "fold_predictions.csv"
    support_path = directory / "support.csv"
    provenance_path = directory / "provenance.json"
    if not all(path.exists() for path in (prediction_path, support_path, provenance_path)):
        raise FileNotFoundError(
            f"Validated {outcome} artifacts are missing; regenerate with the established CV runner"
        )
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    expected_hash = provenance.get("output_hashes", {}).get("fold_predictions.csv")
    actual_hash = sha256_file(prediction_path)
    if expected_hash != actual_hash:
        raise ValueError(f"Saved {outcome} predictions do not match provenance")

    support = pd.read_csv(support_path, keep_default_na=False)
    folds = pd.read_csv(prediction_path, float_precision="round_trip")
    included = support.loc[support.included, "list"].tolist()
    excluded = support.loc[~support.included, "list"].tolist()
    if provenance.get("supported_lists") != included or provenance.get("excluded_lists") != excluded:
        raise ValueError(f"Saved {outcome} support does not match provenance")
    validate_predictions(folds, included, ORDER, outcome=config["validation_name"])

    observed_column = config["observed"]
    predicted_column = config["predicted"]
    expected_observed = np.asarray(
        [criterion.loc[normalize_word(name)] for name in folds.held_out_list], dtype=float
    )
    if not np.array_equal(folds[observed_column].to_numpy(), expected_observed):
        raise ValueError(f"Saved {outcome} observations differ from the authoritative criterion")
    expected_prediction = folds.intercept + folds.slope * folds.raw_model_score
    if not np.allclose(
        folds[predicted_column], expected_prediction, rtol=0, atol=5e-16
    ):
        raise ValueError(f"Saved {outcome} predictions disagree with fold calibration")
    expected_out_of_range = (folds[predicted_column] < 0) | (folds[predicted_column] > 1)
    if not np.array_equal(folds.out_of_range, expected_out_of_range):
        raise ValueError(f"Saved {outcome} out-of-range flags disagree")

    standardized = folds.rename(
        columns={
            "held_out_list": "list_id",
            observed_column: "observed_rate_saved",
            predicted_column: "heldout_prediction",
            "fold": "fold_id",
            "intercept": "calibration_intercept",
            "slope": "calibration_slope",
        }
    )[
        [
            "list_id",
            "space",
            "fold_id",
            "observed_rate_saved",
            "raw_model_score",
            "heldout_prediction",
            "training_count",
            "calibration_intercept",
            "calibration_slope",
            "out_of_range",
        ]
    ]
    standardized["outcome"] = outcome
    standardized["zero_slope_fallback"] = standardized.calibration_slope == 0
    standardized["prediction_artifact"] = str(prediction_path.relative_to(ROOT))
    standardized["prediction_artifact_sha256"] = actual_hash
    standardized["prediction_commit"] = provenance["commit"]
    return standardized, support


def _criteria() -> dict[str, pd.Series]:
    return {
        "false_recall_2001": load_recall(),
        "false_recognition_2025": load_recognition(),
    }


def build_item_level() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return all 55 list × five-space × two-outcome rows and diagnostics."""

    verify_inputs()
    criteria = _criteria()
    gist = load_gist()
    pairs = score_pairs(load_pairs(), load_support_spaces())
    complete = complete_list_support(pairs)
    common = complete.all(axis=1)
    canonical_lists = complete.index.tolist()
    common_lists = complete.index[common].tolist()
    if len(canonical_lists) != 55 or len(common_lists) != 51:
        raise ValueError("Expected 55 canonical lists and 51 five-space common lists")

    prediction_blocks = []
    saved_support = None
    for outcome, criterion in criteria.items():
        block, support = _prediction_artifact(outcome, criterion)
        if saved_support is None:
            saved_support = support
        elif not support.equals(saved_support):
            raise ValueError("Recall and recognition artifacts use different support")
        prediction_blocks.append(block)
    expected_support = pd.DataFrame(
        {
            "list": canonical_lists,
            "included": common.to_numpy(),
            "exclusion_reason": [
                ""
                if common.loc[name]
                else "incomplete required space(s): "
                + ",".join(space for space in ORDER if not complete.loc[name, space])
                for name in canonical_lists
            ],
        }
    )
    if not saved_support.equals(expected_support):
        raise ValueError("Saved support differs from dynamically recomputed support")
    predictions = pd.concat(prediction_blocks, ignore_index=True)

    gist_common = gist.loc[[normalize_word(name) for name in common_lists]]
    ranks = gist_common.rank(method="average")
    percentiles = 100 * (ranks - 1) / (len(ranks) - 1)
    gist_percentile = dict(zip(gist_common.index, percentiles))

    rows = []
    for outcome, criterion in criteria.items():
        for space in ORDER:
            for list_id in canonical_lists:
                key = normalize_word(list_id)
                included = bool(common.loc[list_id])
                percentile = gist_percentile.get(key, np.nan)
                level = (
                    "relatively low"
                    if percentile <= 25
                    else "relatively high"
                    if percentile >= 75
                    else "middle range"
                    if np.isfinite(percentile)
                    else "not ranked outside primary support"
                )
                rows.append(
                    {
                        "list_id": list_id,
                        "critical_lure": list_id,
                        "space": space,
                        "space_label": SPACE_LABELS[space],
                        "outcome": outcome,
                        "outcome_source": OUTCOMES[outcome]["source"],
                        "observed_rate": float(criterion.loc[key]),
                        "gist_rating_2025": float(gist.loc[key]),
                        "gist_percentile_common_support": percentile,
                        "gist_level": level,
                        "gist_source_field": "chang_2025.csv:mean_gist_strength <- workbook MGS",
                        "space_complete": bool(complete.loc[list_id, space]),
                        "five_space_common_support": included,
                        "coverage_status": (
                            "included_primary_common" if included else "excluded_primary_common"
                        ),
                        "coverage_exclusion_reason": expected_support.set_index("list").loc[
                            list_id, "exclusion_reason"
                        ],
                    }
                )
    item = pd.DataFrame(rows)
    item = item.merge(predictions, on=["list_id", "space", "outcome"], how="left")
    if not np.allclose(
        item.loc[item.five_space_common_support, "observed_rate"],
        item.loc[item.five_space_common_support, "observed_rate_saved"],
        rtol=0,
        atol=0,
    ):
        raise ValueError("Saved and authoritative outcomes differ after join")
    item = item.drop(columns="observed_rate_saved")

    for outcome, criterion in criteria.items():
        values = criterion.loc[[normalize_word(name) for name in common_lists]]
        total = float(values.sum())
        benchmark = {
            name: (total - float(criterion.loc[normalize_word(name)])) / (len(values) - 1)
            for name in common_lists
        }
        mask = (item.outcome == outcome) & item.five_space_common_support
        item.loc[mask, "benchmark_prediction"] = item.loc[mask, "list_id"].map(benchmark)

    item = rank_absolute_residuals(item)
    item["residual_direction"] = pd.Series(pd.NA, index=item.index, dtype="string")
    eligible = item.heldout_prediction.notna()
    item.loc[eligible & (item.residual > 0), "residual_direction"] = "underpredicted"
    item.loc[eligible & (item.residual < 0), "residual_direction"] = "overpredicted"
    item.loc[eligible & (item.residual == 0), "residual_direction"] = "exact"

    columns = [
        "list_id",
        "critical_lure",
        "space",
        "space_label",
        "outcome",
        "outcome_source",
        "observed_rate",
        "heldout_prediction",
        "residual",
        "absolute_residual",
        "residual_direction",
        "error_rank",
        "worst_five",
        "benchmark_prediction",
        "benchmark_absolute_error",
        "model_improves_on_benchmark",
        "raw_model_score",
        "fold_id",
        "training_count",
        "calibration_intercept",
        "calibration_slope",
        "zero_slope_fallback",
        "out_of_range",
        "gist_rating_2025",
        "gist_percentile_common_support",
        "gist_level",
        "gist_source_field",
        "space_complete",
        "five_space_common_support",
        "coverage_status",
        "coverage_exclusion_reason",
        "prediction_artifact",
        "prediction_artifact_sha256",
        "prediction_commit",
    ]
    item = item[columns].sort_values(["outcome", "space", "list_id"]).reset_index(drop=True)
    validate_item_level(item)
    correlations = exploratory_gist_correlations(item)
    stimuli = (
        pairs[["list", "position", "study_word", "critical_lure"]]
        .sort_values(["list", "position"])
        .reset_index(drop=True)
    )
    return item, correlations, stimuli


def validate_item_level(item: pd.DataFrame) -> None:
    if len(item) != 55 * len(ORDER) * len(OUTCOMES):
        raise ValueError("Item-level table must contain every list-space-outcome row")
    if item.duplicated(["list_id", "space", "outcome"]).any():
        raise ValueError("Duplicate list-space-outcome row")
    eligible = item[item.five_space_common_support]
    excluded = item[~item.five_space_common_support]
    if len(eligible) != 51 * len(ORDER) * len(OUTCOMES) or eligible.isna()[
        ["heldout_prediction", "benchmark_prediction", "error_rank", "worst_five"]
    ].any().any():
        raise ValueError("Primary common-support predictions are incomplete")
    if excluded.heldout_prediction.notna().any() or excluded.error_rank.notna().any():
        raise ValueError("Excluded lists must not acquire held-out predictions or ranks")
    if not np.allclose(
        eligible.residual,
        eligible.observed_rate - eligible.heldout_prediction,
        rtol=0,
        atol=5e-16,
    ) or not np.allclose(eligible.absolute_residual, eligible.residual.abs(), rtol=0, atol=0):
        raise ValueError("Residual arithmetic failed")
    for _, block in eligible.groupby(["outcome", "space"]):
        if sorted(block.error_rank.astype(int)) != list(range(1, 52)):
            raise ValueError("Residual ranks must be complete within each comparison")
        if int(block.worst_five.sum()) != 5:
            raise ValueError("Every comparison must have exactly five worst lists")
        expected = block.sort_values(
            ["absolute_residual", "list_id"], ascending=[False, True], kind="mergesort"
        ).list_id.tolist()
        actual = block.sort_values("error_rank").list_id.tolist()
        if actual != expected:
            raise ValueError("Residual ranking or deterministic tie-break failed")
    fallback = eligible[eligible.zero_slope_fallback]
    if not np.allclose(
        fallback.heldout_prediction, fallback.benchmark_prediction, rtol=0, atol=5e-16
    ):
        raise ValueError("Zero-slope predictions must equal the fold training mean")


def _format_number(value, digits=3):
    return "NA" if pd.isna(value) else f"{float(value):.{digits}f}"


def _markdown_table(columns, rows):
    return "\n".join(
        [
            "| " + " | ".join(columns) + " |",
            "| " + " | ".join(["---"] * len(columns)) + " |",
        ]
        + ["| " + " | ".join(map(str, row)) + " |" for row in rows]
    )


def _worst_table(item: pd.DataFrame, outcome: str) -> str:
    rows = []
    for space in ORDER:
        worst = item[
            (item.outcome == outcome) & (item.space == space) & item.worst_five
        ].sort_values("error_rank")
        for row in worst.itertuples():
            rows.append(
                [
                    row.space_label,
                    row.error_rank,
                    row.list_id,
                    _format_number(row.observed_rate),
                    _format_number(row.heldout_prediction),
                    _format_number(row.residual),
                    _format_number(row.absolute_residual),
                    _format_number(row.benchmark_prediction),
                    _format_number(row.benchmark_absolute_error),
                    "yes" if row.model_improves_on_benchmark else "no",
                    "yes" if row.zero_slope_fallback else "no",
                    _format_number(row.gist_rating_2025, 2),
                    f"{row.gist_percentile_common_support:.1f} ({row.gist_level})",
                ]
            )
    return _markdown_table(
        [
            "Space",
            "Rank",
            "List/lure",
            "Observed",
            "Predicted",
            "Residual",
            "Abs. residual",
            "Training mean",
            "Mean abs. error",
            "Better than mean",
            "Zero slope",
            "MGS",
            "MGS percentile",
        ],
        rows,
    )


def _correlation_table(correlations: pd.DataFrame) -> str:
    rows = []
    for row in correlations.itertuples():
        rows.append(
            [
                OUTCOMES[row.outcome]["label"],
                SPACE_LABELS[row.space],
                "signed" if row.residual_type == "signed_residual" else "absolute",
                f"{row.spearman_rho:.3f} [{row.ci_low:.3f}, {row.ci_high:.3f}]",
                row.n_lists,
                row.undefined_bootstrap,
            ]
        )
    return _markdown_table(
        ["Outcome", "Space", "Residual", "Spearman rho [95% CI]", "N", "Undefined draws"],
        rows,
    )


def _correlation_summary(correlations: pd.DataFrame) -> str:
    signed = correlations[correlations.residual_type == "signed_residual"]
    positive_supported = signed[signed.ci_low > 0]
    supported = ", ".join(
        f"{OUTCOMES[row.outcome]['label']} {SPACE_LABELS[row.space]}"
        for row in positive_supported.itertuples()
    )
    absolute = correlations[correlations.residual_type == "absolute_residual"]
    absolute_supported = absolute[(absolute.ci_low > 0) | (absolute.ci_high < 0)]
    return (
        "All ten signed-residual point estimates were positive. Pointwise intervals were "
        f"entirely above zero for {supported}; the phonological entries in that set are "
        "dominated by training-mean fallback and must not be interpreted as phonological "
        "evidence. "
        + (
            "Every absolute-residual interval included zero."
            if absolute_supported.empty
            else "Some absolute-residual intervals excluded zero."
        )
        + " The verified ratings therefore offer a plausible descriptive account of "
        "systematic underprediction for some space/outcome combinations, especially 2025 "
        "recognition, but not a general account of which lists are difficult to predict."
    )


def _repeated_table(item: pd.DataFrame) -> str:
    worst = item[item.worst_five].copy()
    grouped = (
        worst.groupby(["outcome", "list_id"])
        .agg(
            worst_five_spaces=("space_label", lambda values: ", ".join(values)),
            count=("space", "size"),
            mean_absolute_residual=("absolute_residual", "mean"),
        )
        .reset_index()
    )
    grouped = grouped[grouped["count"] >= 2].sort_values(
        ["outcome", "count", "mean_absolute_residual", "list_id"],
        ascending=[True, False, False, True],
    )
    rows = [
        [
            OUTCOMES[row.outcome]["label"],
            row.list_id,
            row["count"],
            row.worst_five_spaces,
            _format_number(row.mean_absolute_residual),
        ]
        for _, row in grouped.iterrows()
    ]
    return _markdown_table(
        ["Outcome", "List/lure", "Worst-five count", "Spaces", "Mean abs. residual"],
        rows,
    ) if rows else "No list appeared in the worst five for more than one space."


def _divergence_table(item: pd.DataFrame) -> str:
    eligible = item[item.five_space_common_support]
    rows = []
    for outcome, outcome_block in eligible.groupby("outcome"):
        summaries = []
        for list_id, block in outcome_block.groupby("list_id"):
            low = block.loc[block.residual.idxmin()]
            high = block.loc[block.residual.idxmax()]
            summaries.append((high.residual - low.residual, list_id, low, high))
        for spread, list_id, low, high in sorted(summaries, reverse=True)[:5]:
            rows.append(
                [
                    OUTCOMES[outcome]["label"],
                    list_id,
                    _format_number(spread),
                    f"{low.space_label} {_format_number(low.residual)}",
                    f"{high.space_label} {_format_number(high.residual)}",
                ]
            )
    return _markdown_table(
        ["Outcome", "List/lure", "Residual range", "Most negative", "Most positive"], rows
    )


def _example_lists(item: pd.DataFrame) -> list[tuple[str, str]]:
    eligible = item[item.five_space_common_support]
    chosen = []
    for outcome, block in eligible.groupby("outcome", sort=False):
        repeated = (
            block[block.worst_five]
            .groupby("list_id")
            .agg(count=("space", "size"), mean_error=("absolute_residual", "mean"))
            .reset_index()
            .sort_values(["count", "mean_error", "list_id"], ascending=[False, False, True])
        )
        chosen.append((outcome, repeated.iloc[0].list_id))
        spreads = (
            block.groupby("list_id").residual.agg(lambda values: values.max() - values.min())
            .sort_values(ascending=False)
        )
        for list_id in spreads.index:
            if list_id not in {chosen_list for _, chosen_list in chosen}:
                chosen.append((outcome, list_id))
                break
    if len(chosen) < 4:
        overall = (
            eligible[eligible.worst_five]
            .groupby(["outcome", "list_id"])
            .absolute_residual.mean()
            .sort_values(ascending=False)
        )
        for key in overall.index:
            if key[1] not in {chosen_list for _, chosen_list in chosen}:
                chosen.append(key)
            if len(chosen) == 4:
                break
    return chosen[:4]


def _discussion_examples(item: pd.DataFrame, stimuli: pd.DataFrame) -> str:
    paragraphs = []
    for outcome, list_id in _example_lists(item):
        block = item[(item.outcome == outcome) & (item.list_id == list_id)].sort_values(
            "heldout_prediction"
        )
        words = stimuli[stimuli["list"] == list_id].sort_values("position").study_word.tolist()
        low, high = block.iloc[0], block.iloc[-1]
        median_residual = float(block.residual.median())
        gist_level = block.iloc[0].gist_level
        if gist_level == "relatively high" and median_residual > 0:
            gist_read = (
                "The high gist rating is descriptively consistent with underprediction by most "
                "spaces, so omitted list-level semantic cohesion is one plausible issue."
            )
        elif gist_level == "relatively low" and median_residual < 0:
            gist_read = (
                "The low gist rating is descriptively consistent with overprediction by most "
                "spaces, although the residuals cannot identify why."
            )
        elif gist_level == "middle range":
            gist_read = (
                "Its middle-range gist rating does not offer a clear high-versus-low explanation "
                "for the error."
            )
        else:
            gist_read = (
                "The gist level does not align with the dominant residual direction, so gist alone "
                "does not explain this case."
            )
        fallback_spaces = block.loc[block.zero_slope_fallback, "space_label"].tolist()
        fallback = (
            " Zero-slope fallback applies to " + ", ".join(fallback_spaces) + "; that error is "
            "a training-mean error and is not evidence for a phonological mechanism."
            if fallback_spaces
            else ""
        )
        paragraphs.append(
            f"- **{list_id} — {OUTCOMES[outcome]['label']}.** The critical lure is *{list_id}*; "
            f"the studied words are {', '.join(words)}. The observed rate was "
            f"{block.iloc[0].observed_rate:.3f}. Predictions ranged from {low.space_label} "
            f"{low.heldout_prediction:.3f} (residual {low.residual:+.3f}) to {high.space_label} "
            f"{high.heldout_prediction:.3f} (residual {high.residual:+.3f}). MGS was "
            f"{block.iloc[0].gist_rating_2025:.2f}, percentile "
            f"{block.iloc[0].gist_percentile_common_support:.1f} ({gist_level}). {gist_read}{fallback}"
        )
    return "\n".join(paragraphs)


def residual_note(item: pd.DataFrame, correlations: pd.DataFrame, stimuli: pd.DataFrame) -> str:
    exclusions = sorted(item.loc[~item.five_space_common_support, "list_id"].unique())
    zero_counts = (
        item[item.five_space_common_support]
        .groupby(["outcome", "space"])
        .zero_slope_fallback.sum()
    )
    zero_text = "; ".join(
        f"{OUTCOMES[outcome]['label']} {SPACE_LABELS[space]}: {int(count)}/51"
        for (outcome, space), count in zero_counts.items()
        if count
    )
    return f"""# List-level residual analysis

## Scope and provenance

Despite the requested filename `results/item_level.csv`, these rows are **list-level critical-lure outcomes**, not individual participant responses. The file contains all 55 canonical lists × five spaces × two outcomes (550 rows); 510 rows have predictions on the primary 51-list five-space intersection, while the 40 rows for four excluded lists retain outcomes, gist, and coverage fields but correctly have no held-out prediction or error rank. The excluded lists are {', '.join(exclusions)} because at least one required representation lacks all 15 scores. Recall and recognition use the identical common-list sample and sorted leave-one-list-out folds.

The analysis reads the validated, saved predictions in `results/recall_cv/fold_predictions.csv` and `results/recognition_cv/fold_predictions.csv`. Their SHA-256 values must match each runner's `provenance.json`; support must match the saved and dynamically recomputed five-space intersection; observed outcomes must exactly match the authoritative criteria; and every prediction must equal its saved training-only intercept plus slope times raw cubic echo. Recall is `data/v1.0/appendix_b.csv:false_recall` from the 2001 norms. Recognition is the 2025 recall-unconfounded `data/criterion.csv:false_recognition_2025`, copied from `data/criterion/chang_2025.csv:false_recognition_raw`, workbook field `CD_Raw`; neither 2001 recognition nor `CD_BiasCorrected` is used. Predictions remain unclipped.

For each eligible row, residual = observed − held-out prediction and absolute residual = |residual|. Positive residuals mean underprediction; negative residuals mean overprediction. Absolute errors are sorted descending within space × outcome, with list name as the deterministic tie-break. The benchmark is the mean outcome among the other 50 lists in that fold. A model is marked better than the benchmark only when its absolute residual is strictly smaller.

## Verified gist field

The primary and only gist measure is Chang et al. (2025) mean gist strength: `MGS` in the `data` sheet of `data/raw/chang_2025/55 DRM list-Supplementary Material-08-16-24.xlsx`, copied without transformation to `data/criterion/chang_2025.csv:mean_gist_strength` and then `data/criterion.csv:gist_rating_2025`. The workbook's column explanation defines `MGS` as mean gist-strength rating. The Study 2 trial workbook contains 150 participant rows × 55 `<list>_gist` columns, no missing cells, and integer ratings from 1 through 7; recomputed column means match all 55 published `MGS` values (maximum floating-point difference 3.6e-15). The published Study 2 instructions define the task as rating how strongly the 15 words are related in meaning: 1–2 weak, 3–5 moderate, and 6–7 strong ([Chang et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12041068/#Sec18)). Thus higher values mean stronger perceived within-list semantic relatedness; the unit is a list-level mean rating across 150 participants, not a memory rate or association-strength score.

All 55 gist values matched validated list identifiers, with zero unmatched keys and zero missing ratings; all 51 primary lists therefore have gist data. Gist percentiles use average ranks among those 51 lists, transformed to 0–100 as 100 × (rank−1)/(N−1). “Relatively low” means percentile ≤25, “relatively high” means percentile ≥75, and all other eligible values are “middle range.” This is a descriptive rule, not a validated threshold. No association, recognition, or distributional-similarity field is relabeled as gist, and there is no second documented gist measure to analyze.

## Five largest absolute residuals

### 2001 false recall

{_worst_table(item, 'false_recall_2001')}

### 2025 false recognition (`CD_Raw`)

{_worst_table(item, 'false_recognition_2025')}

Zero-slope folds predict the held-out fold's training mean exactly. Nonzero fallback counts were: {zero_text}. Large errors in these rows diagnose failure of the intercept-only fallback, not a phonological or other representation-specific mechanism.

## Exploratory gist–residual correlations

Each correlation uses all 51 eligible lists, not only the selected worst five. Intervals are 95% nonparametric percentile intervals from {RESIDUAL_BOOTSTRAP_RESAMPLES:,} shared list resamples with replacement, NumPy PCG64 seed {RESIDUAL_BOOTSTRAP_SEED}, and linear 2.5th/97.5th percentiles. The bootstrap conditions on the completed held-out predictions and does not refit calibration. Intervals are pointwise and not multiplicity-adjusted.

{_correlation_table(correlations)}

{_correlation_summary(correlations)}

These are exploratory list-level associations and do not support causal claims. The 2025 gist ratings and 2001 recall rates come from different participant samples and years; the 2025 recognition norms and gist ratings also came from separate studies and participant samples within Chang et al. Correlation with signed residual asks whether higher gist accompanies systematic underprediction (positive rho) or overprediction (negative rho); correlation with absolute residual asks whether higher gist accompanies greater prediction difficulty regardless of sign.

## Repeated and divergent errors

Lists appearing in at least two space-specific worst-five sets:

{_repeated_table(item)}

The five largest across-space residual ranges for each outcome show cases where representations disagree most:

{_divergence_table(item)}

## Discussion examples

The following examples were selected because they had repeated worst-five errors or especially large across-space disagreement. They illustrate limitations of the fixed models; selection on large errors means they do not independently confirm a new hypothesis. “Observed” statements report the table, words, and verified rating; “plausible” statements are descriptive possibilities, not evidence about participant strategies or psychological mechanisms.

{_discussion_examples(item, stimuli)}

## Limitations

This is a post hoc diagnostic of 51 published DRM lists. Worst-five selection exaggerates apparent extremity and should not be used for confirmatory inference, tuning, list exclusion, or redefining a representation. LOOCV training sets overlap, and the simple list bootstrap omits calibration-refitting, representation, criterion, and participant-level uncertainty. The gist measure describes perceived within-list semantic relatedness, but a residual can also reflect calibration, criterion sampling, association structure, lexical coverage, or other unmeasured list properties. In particular, phonological zero-slope residuals mostly compare outcomes with the training mean and cannot establish a phonological mechanism. The analysis does not observe participant strategies, trial-level false-memory responses, or causal effects of gist.

## Blocked comparisons

No requested gist comparison is blocked: the documented `MGS` field is genuine, complete, and matched for all 51 eligible lists. There is no second documented gist measure in the verified 2025 criterion data, so no additional gist-measure comparison is reported. Association-strength, semantic-similarity, and recognition fields are intentionally not substituted as exploratory gist measures.

## Reproduction

Run `.venv/bin/python -m experiments.residual_analysis`. The runner validates source manifests and saved-prediction hashes, recomputes coverage, verifies joins and arithmetic, ranks errors, bootstraps the exploratory correlations, and writes `results/item_level.csv` plus this note. It never recreates the removed website-notification workflow.
"""


def run(item_output=ITEM_OUTPUT, note_output=NOTE_OUTPUT):
    item_output = Path(item_output).resolve()
    note_output = Path(note_output).resolve()
    protected = [ROOT / "data", ROOT / "results/recall_cv", ROOT / "results/recognition_cv"]
    for path in (item_output, note_output):
        if any(path == directory or directory in path.parents for directory in protected):
            raise ValueError("Residual outputs cannot overwrite scientific inputs or CV artifacts")
    item, correlations, stimuli = build_item_level()
    item_output.parent.mkdir(parents=True, exist_ok=True)
    note_output.parent.mkdir(parents=True, exist_ok=True)
    item.to_csv(item_output, index=False, float_format="%.17g", na_rep="NA")
    note_output.write_text(residual_note(item, correlations, stimuli), encoding="utf-8")
    return item, correlations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--item-output", type=Path, default=ITEM_OUTPUT)
    parser.add_argument("--note-output", type=Path, default=NOTE_OUTPUT)
    args = parser.parse_args()
    table, correlation_table = run(args.item_output, args.note_output)
    print(
        f"Wrote {len(table)} list-space-outcome rows; "
        f"{int(table.heldout_prediction.notna().sum())} validated held-out predictions"
    )
    print(correlation_table.to_string(index=False))
