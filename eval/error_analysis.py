"""List-level residual diagnostics kept separate from model selection."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

from eval.bootstrap import interval_summary, resample_indices


RESIDUAL_BOOTSTRAP_RESAMPLES = 10_000
RESIDUAL_BOOTSTRAP_SEED = 13_001


def rank_absolute_residuals(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate residuals and rank errors within each outcome and space.

    Ties in absolute error are broken deterministically by the list identifier,
    as required for a fixed five-row diagnostic subset.
    """

    required = {
        "list_id",
        "space",
        "outcome",
        "observed_rate",
        "heldout_prediction",
        "benchmark_prediction",
    }
    if missing := required - set(frame.columns):
        raise ValueError(f"Missing residual columns: {sorted(missing)}")
    output = frame.copy()
    eligible = output.heldout_prediction.notna()
    numeric = output.loc[
        eligible,
        ["observed_rate", "heldout_prediction", "benchmark_prediction"],
    ].to_numpy(dtype=float)
    if not np.isfinite(numeric).all():
        raise ValueError("Eligible residual inputs must be finite")
    output["residual"] = output.observed_rate - output.heldout_prediction
    output["absolute_residual"] = output.residual.abs()
    output["benchmark_absolute_error"] = (
        output.observed_rate - output.benchmark_prediction
    ).abs()
    output["model_improves_on_benchmark"] = pd.Series(pd.NA, index=output.index, dtype="boolean")
    model_error = output.loc[eligible, "absolute_residual"]
    benchmark_error = output.loc[eligible, "benchmark_absolute_error"]
    materially_equal = np.isclose(model_error, benchmark_error, rtol=0, atol=5e-15)
    output.loc[eligible, "model_improves_on_benchmark"] = (
        (model_error < benchmark_error) & ~materially_equal
    )
    output["error_rank"] = pd.Series(pd.NA, index=output.index, dtype="Int64")
    output["worst_five"] = pd.Series(pd.NA, index=output.index, dtype="boolean")
    for _, index in output.loc[eligible].groupby(["outcome", "space"]).groups.items():
        ordered = output.loc[index].sort_values(
            ["absolute_residual", "list_id"], ascending=[False, True], kind="mergesort"
        )
        ranks = pd.Series(range(1, len(ordered) + 1), index=ordered.index, dtype="Int64")
        output.loc[ranks.index, "error_rank"] = ranks
        output.loc[ranks.index, "worst_five"] = ranks <= 5
    return output


def exploratory_gist_correlations(
    frame: pd.DataFrame,
    *,
    n_resamples: int = RESIDUAL_BOOTSTRAP_RESAMPLES,
    seed: int = RESIDUAL_BOOTSTRAP_SEED,
) -> pd.DataFrame:
    """Correlate gist with signed and absolute residuals on shared list support."""

    eligible = frame.loc[frame.heldout_prediction.notna()].copy()
    groups = eligible.groupby(["outcome", "space"], sort=False)
    sizes = groups.list_id.nunique()
    if sizes.empty or sizes.nunique() != 1:
        raise ValueError("Gist correlations require identical nonempty list support")
    reference = None
    for _, block in groups:
        lists = tuple(block.sort_values("list_id").list_id)
        if reference is None:
            reference = lists
        elif lists != reference:
            raise ValueError("Gist correlations require identical list identities")
    indices = resample_indices(int(sizes.iloc[0]), n_resamples=n_resamples, seed=seed)
    reference_block = next(iter(groups))[1].sort_values("list_id")
    reference_gist = reference_block.gist_rating_2025.to_numpy(dtype=float)
    if not np.isfinite(reference_gist).all():
        raise ValueError("Gist ratings must be complete and finite")
    gist_ranks = rankdata(reference_gist[indices], axis=1)
    gist_centered = gist_ranks - gist_ranks.mean(axis=1, keepdims=True)
    gist_ss = np.sum(gist_centered**2, axis=1)
    rows = []
    for (outcome, space), block in groups:
        block = block.sort_values("list_id")
        gist = block.gist_rating_2025.to_numpy(dtype=float)
        if not np.isfinite(gist).all():
            raise ValueError("Gist ratings must be complete and finite")
        if not np.array_equal(gist, reference_gist):
            raise ValueError("Gist values differ across identical list support")
        for residual_type, column in (
            ("signed_residual", "residual"),
            ("absolute_residual", "absolute_residual"),
        ):
            values = block[column].to_numpy(dtype=float)

            estimate = float(spearmanr(gist, values).statistic)
            value_ranks = rankdata(values[indices], axis=1)
            value_centered = value_ranks - value_ranks.mean(axis=1, keepdims=True)
            denominator = np.sqrt(gist_ss * np.sum(value_centered**2, axis=1))
            distribution = np.full(n_resamples, np.nan, dtype=float)
            np.divide(
                np.sum(gist_centered * value_centered, axis=1),
                denominator,
                out=distribution,
                where=denominator > 0,
            )
            rows.append(
                {
                    "outcome": outcome,
                    "space": space,
                    "residual_type": residual_type,
                    "spearman_rho": estimate,
                    "n_lists": len(block),
                    "bootstrap_seed": seed,
                    **interval_summary(distribution),
                }
            )
    return pd.DataFrame(rows)
