"""Correlate DRM study-word/lure scores without reading outcome columns."""

from __future__ import annotations

import argparse
from numbers import Real
from pathlib import Path

import numpy as np
import pandas as pd

from similarity import (
    BASSpace, BareTransformerSpace, GloVeSpace, LSASpace, PhonologicalSpace,
    UnscorablePairError,
)
from similarity.common import DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B, ROOT, normalize_word

ORDER = ("bas", "lsa", "glove", "transformer", "phonological")
LABELS = ("USF BAS", "TASA LSA", "GloVe", "DistilBERT\n(bare)", "Phonological")
DEFAULT_OUTPUT = ROOT / "results/space_correlations"


def load_pairs(appendix_a=DEFAULT_APPENDIX_A, appendix_b=DEFAULT_APPENDIX_B):
    # Project at read time: no behavioral columns enter the analysis table.
    a = pd.read_csv(appendix_a, usecols=["list", "position", "word"], keep_default_na=False)
    b = pd.read_csv(appendix_b, usecols=["critical_item"], keep_default_na=False)
    if len(a) != 825 or len(b) != 55:
        raise ValueError("Expected 55 lists and 825 study rows")
    keys = b.critical_item.map(normalize_word)
    if keys.duplicated().any():
        raise ValueError("Ambiguous lure mapping")
    lure_map = dict(zip(keys, b.critical_item))
    a["list_key"] = a["list"].map(normalize_word)
    a.word.map(normalize_word)  # Reject blank stimuli; preserve source tokens for scoring.
    if set(a.list_key) != set(lure_map):
        raise ValueError("List/lure mapping mismatch")
    if a.duplicated(["list_key", "position"]).any():
        raise ValueError("Duplicate (list, position) observations")
    for _, group in a.groupby("list_key"):
        if len(group) != 15 or set(group.position) != set(range(1, 16)):
            raise ValueError("Each list must have positions 1 through 15")
    a["critical_lure"] = a.list_key.map(lure_map)
    return (a.sort_values(["list_key", "position"]).drop(columns="list_key")
            .rename(columns={"word": "study_word"}).reset_index(drop=True))


def load_spaces():
    # Fixed scientific choices; a failed loader is an error, never a substitute.
    return dict(zip(ORDER, (BASSpace(), LSASpace(), GloVeSpace(),
                            BareTransformerSpace(), PhonologicalSpace())))


def score_pairs(pairs, spaces):
    if tuple(spaces) != ORDER:
        raise ValueError("Candidate space dimensions/order mismatch")
    table = pairs.copy()
    for name, space in spaces.items():
        scores = []
        for row in pairs.itertuples(index=False):
            try:
                value = space.similarity(row.study_word, row.critical_lure)
            except UnscorablePairError:
                value = np.nan
            else:
                if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real) or not np.isfinite(value):
                    raise ValueError(f"{name} returned a non-numeric or non-finite score")
            scores.append(value)
        table[name] = scores
    return table


def validate_matrix(matrix):
    if tuple(matrix.index) != ORDER or tuple(matrix.columns) != ORDER or matrix.shape != (5, 5):
        raise ValueError("Matrix dimensions/order mismatch")
    values = matrix.to_numpy()
    if np.isinf(values).any() or np.any(np.abs(values[np.isfinite(values)]) > 1):
        raise ValueError("Correlation outside [-1, 1]")
    if not np.allclose(values, values.T, equal_nan=True):
        raise ValueError("Correlation matrix is not symmetric")
    diagonal = np.diag(values)
    if not np.allclose(diagonal[np.isfinite(diagonal)], 1.0):
        raise ValueError("Defined diagonal must equal one")


def correlate(table):
    scores = table.loc[:, ORDER]
    if any(not pd.api.types.is_numeric_dtype(dtype) for dtype in scores.dtypes) or np.isinf(scores.to_numpy()).any():
        raise ValueError("Similarity columns must contain numeric finite scores or missing values")
    support = scores.notna().all(axis=1)
    if not support.any():
        raise ValueError("Five-space common-support dataset is empty")
    primary = scores.loc[support].corr(method="pearson", min_periods=2)
    secondary = scores.corr(method="pearson", min_periods=2)
    present = scores.notna().astype(int)
    counts = present.T @ present
    for matrix in (primary, secondary):
        validate_matrix(matrix)
    if tuple(counts.index) != ORDER or tuple(counts.columns) != ORDER or not counts.equals(counts.T):
        raise ValueError("N matrix dimensions/order/symmetry mismatch")
    coverage = pd.DataFrame({
        "total_expected_pairs": 825, "scoreable": present.sum(),
        "missing": scores.isna().sum(), "percent_coverage": 100 * present.mean(),
    }).rename_axis("space")
    return support, coverage, primary, secondary, counts


def heatmap(matrix, n, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": "drm-space-correlations"}):
        fig, ax = plt.subplots(figsize=(7.4, 6.3), layout="constrained")
        im = ax.imshow(matrix, vmin=-1, vmax=1, cmap="RdBu_r", aspect="equal")
        ax.set_xticks(range(5), LABELS, rotation=30, ha="right")
        ax.set_yticks(range(5), LABELS)
        ax.set_title(f"Correlation across study-word / critical-lure similarity scores\nFive-space common support · N = {n} pairs", pad=16)
        for i in range(5):
            for j in range(5):
                value = matrix.iloc[i, j]
                ax.text(j, i, f"{value:.2f}" if np.isfinite(value) else "NA",
                        ha="center", va="center", color="white" if abs(value) > .65 else "black")
        fig.colorbar(im, ax=ax, shrink=.8, label="Pearson r", ticks=[-1, -.5, 0, .5, 1])
        fig.savefig(output / "common_support_heatmap.svg", metadata={"Date": None})
        fig.savefig(output / "common_support_heatmap.png", dpi=600)
        plt.close(fig)


def run(output=DEFAULT_OUTPUT):
    table = score_pairs(load_pairs(), load_spaces())
    support, coverage, primary, secondary, counts = correlate(table)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    table["common_support"] = support
    table.to_csv(output / "pair_similarities.csv", index=False, na_rep="NA", float_format="%.12g")
    for name, frame in (("coverage", coverage), ("common_support_pearson", primary),
                        ("pairwise_complete_pearson", secondary), ("pairwise_complete_n", counts)):
        frame.to_csv(output / f"{name}.csv", na_rep="NA", float_format="%.12g")
    heatmap(primary, int(support.sum()), output)
    pairs = [(primary.iloc[i, j], ORDER[i], ORDER[j]) for i in range(5) for j in range(i + 1, 5) if np.isfinite(primary.iloc[i, j])]
    extrema = (f"Strongest signed off-diagonal r: {max(pairs)}\n"
               f"Lowest signed off-diagonal r: {min(pairs)}\n"
               f"Weakest absolute off-diagonal r: {min(pairs, key=lambda item: abs(item[0]))}\n") if pairs else "No defined off-diagonal correlations.\n"
    delta = (primary - secondary).abs().to_numpy()
    summary = (f"Raw pairs: {len(table)} (55 lists × 15 positions)\nCommon-support N: {support.sum()}\n\n"
               + coverage.to_string() + "\n\n" + primary.to_string() + "\n\n" + extrema
               + f"Maximum absolute common/pairwise correlation difference: {np.nanmax(delta):.6f}\n"
               + "\nOnly list, position, word, and critical_item source fields were selected. No behavioral outcomes were used.\n"
               + "BAS is directional study word → lure; DistilBERT uses the prespecified bare variant.\n"
               + "NA denotes an explicitly unscoreable pair, or an undefined correlation (fewer than two observations or constant scores).\n"
               + "Rows are list-position occurrences, including repeated words. Correlations are descriptive; rows within lists need not be independent.\n"
               + "Common support describes the retained subset. High correlation does not establish equivalent geometries.\n")
    (output / "summary.txt").write_text(summary, encoding="utf-8")
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    run(parser.parse_args().output_dir)


if __name__ == "__main__":
    main()
