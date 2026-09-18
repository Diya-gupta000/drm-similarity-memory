"""Calculate the frozen cubic echo readout for published BAS and false recall."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

from models.echo import ACTIVATION_EXPONENT, TRACE_COUNT, echo_intensity, trace_activation
from similarity.common import DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B, ROOT, normalize_word
from similarity.published_bas import PublishedBASSpace


DEFAULT_OUTPUT = ROOT / "results/bas_echo"
DEFAULT_SUPPORT = ROOT / "results/single_space_baselines/list_predictions.csv"


def _load_pairs(appendix_a=DEFAULT_APPENDIX_A, appendix_b=DEFAULT_APPENDIX_B):
    """Load stimuli and lure identities without loading behavioral outcomes."""
    pairs = pd.read_csv(
        appendix_a, usecols=["list", "position", "word"], keep_default_na=False
    )
    lures = pd.read_csv(
        appendix_b, usecols=["critical_item"], keep_default_na=False
    )
    if len(pairs) != 55 * TRACE_COUNT or len(lures) != 55:
        raise ValueError("Expected 55 lists, 15 traces per list, and 55 lures")

    pairs["list_key"] = pairs["list"].map(normalize_word)
    lure_keys = lures["critical_item"].map(normalize_word)
    if lure_keys.duplicated().any() or set(pairs["list_key"]) != set(lure_keys):
        raise ValueError("Appendix A list identities must map one-to-one to Appendix B lures")
    lure_map = dict(zip(lure_keys, lures["critical_item"]))
    pairs["critical_lure"] = pairs["list_key"].map(lure_map)

    if pairs.duplicated(["list_key", "position"]).any():
        raise ValueError("Duplicate list-position trace")
    for list_key, group in pairs.groupby("list_key", sort=False):
        if len(group) != TRACE_COUNT or set(group["position"]) != set(range(1, 16)):
            raise ValueError(f"List {list_key!r} must have positions 1 through 15")
        lure = normalize_word(group["critical_lure"].iloc[0])
        if group["word"].map(normalize_word).eq(lure).any():
            raise ValueError(f"Critical lure is present among studied traces for {list_key!r}")

    return (
        pairs.sort_values(["list_key", "position"])
        .drop(columns="list_key")
        .rename(columns={"word": "studied_word"})
        .reset_index(drop=True)
    )


def _load_primary_support(path=DEFAULT_SUPPORT):
    """Read the previously audited, outcome-independent five-space support."""
    columns = [
        "support_type",
        "space",
        "outcome",
        "list",
        "included",
        "available_pairs",
        "exclusion_reason",
    ]
    table = pd.read_csv(path, usecols=columns, keep_default_na=False)
    table = table[
        (table["support_type"] == "primary_common")
        & (table["space"] == "bas")
        & (table["outcome"] == "false_recall")
    ].copy()
    if len(table) != 55 or table["list"].duplicated().any():
        raise ValueError("Audited support must contain one BAS row for each of 55 lists")
    if set(table["available_pairs"]) != {TRACE_COUNT}:
        raise ValueError("Published BAS must have all 15 pairs for every list")
    table["included"] = table["included"].astype(bool)
    return table[["list", "included", "exclusion_reason"]]


def build_trace_table(appendix_a=DEFAULT_APPENDIX_A, appendix_b=DEFAULT_APPENDIX_B):
    """Build the BAS-only trace audit table without reading false recall."""
    pairs = _load_pairs(appendix_a, appendix_b)
    bas = PublishedBASSpace(appendix_a)
    pairs["bas_similarity"] = [
        bas.similarity(row.studied_word, row.critical_lure)
        for row in pairs.itertuples(index=False)
    ]
    pairs["trace_activation"] = pairs["bas_similarity"].map(trace_activation)
    return pairs


def build_list_echoes(trace_table, support_path=DEFAULT_SUPPORT):
    """Aggregate exactly 15 BAS trace activations and attach support status."""
    records = []
    for list_name, group in trace_table.groupby("list", sort=True):
        if group["critical_lure"].nunique() != 1:
            raise ValueError(f"List {list_name!r} has ambiguous critical lures")
        similarities = group.sort_values("position")["bas_similarity"].to_numpy()
        records.append(
            {
                "list": list_name,
                "critical_lure": group["critical_lure"].iloc[0],
                "n_traces": len(group),
                "bas_complete": len(group) == TRACE_COUNT
                and np.isfinite(similarities).all(),
                "lure_echo": echo_intensity(similarities),
            }
        )
    echoes = pd.DataFrame(records)
    support = _load_primary_support(support_path)
    echoes = echoes.merge(support, on="list", how="left", validate="one_to_one")
    if echoes["included"].isna().any() or int(echoes["included"].sum()) != 51:
        raise ValueError("Expected the audited 51-list primary common support")
    return echoes


def join_false_recall(echoes, appendix_b=DEFAULT_APPENDIX_B):
    """Join outcomes only after BAS echoes have been fully constructed."""
    outcomes = pd.read_csv(
        appendix_b,
        usecols=["critical_item", "false_recall"],
        keep_default_na=False,
    ).rename(columns={"critical_item": "outcome_critical_lure"})
    outcomes["lure_key"] = outcomes["outcome_critical_lure"].map(normalize_word)
    if len(outcomes) != 55 or outcomes["lure_key"].duplicated().any():
        raise ValueError("False-recall outcomes must contain 55 unique lures")

    result = echoes.copy()
    result["lure_key"] = result["critical_lure"].map(normalize_word)
    result = result.merge(outcomes, on="lure_key", how="left", validate="one_to_one")
    if result["false_recall"].isna().any():
        raise ValueError("Every list must map to one finite false-recall outcome")
    if not result.apply(
        lambda row: normalize_word(row["critical_lure"])
        == normalize_word(row["outcome_critical_lure"]),
        axis=1,
    ).all():
        raise ValueError("Critical-lure mismatch in outcome join")
    return result.drop(columns=["lure_key", "outcome_critical_lure"])


def summarize(comparison):
    primary = comparison.loc[comparison["included"]].copy()
    if len(primary) != 51 or primary["list"].duplicated().any():
        raise ValueError("Primary comparison must have 51 unique lists")
    pearson = pearsonr(primary["lure_echo"], primary["false_recall"])
    spearman = spearmanr(primary["lure_echo"], primary["false_recall"])
    return pd.DataFrame(
        [
            {
                "space": "published_bas",
                "outcome": "false_recall",
                "support_type": "primary_common",
                "expected_lists": 55,
                "n_lists": len(primary),
                "excluded_lists": ";".join(
                    sorted(comparison.loc[~comparison["included"], "list"])
                ),
                "activation_exponent": ACTIVATION_EXPONENT,
                "traces_per_list": TRACE_COUNT,
                "pearson_r": float(pearson.statistic),
                "spearman_rho": float(spearman.statistic),
                "mean_lure_echo": float(primary["lure_echo"].mean()),
                "sd_lure_echo": float(primary["lure_echo"].std(ddof=1)),
                "min_lure_echo": float(primary["lure_echo"].min()),
                "max_lure_echo": float(primary["lure_echo"].max()),
                "calibration": "not performed: training-only CV design is not approved",
            }
        ]
    )


def scatter_plot(comparison, summary, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    primary = comparison.loc[comparison["included"]]
    pearson = summary.iloc[0]["pearson_r"]
    spearman = summary.iloc[0]["spearman_rho"]
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "svg.hashsalt": "drm-bas-cubic-echo",
        }
    ):
        fig, ax = plt.subplots(figsize=(7.2, 5.4), layout="constrained")
        ax.scatter(
            primary["lure_echo"],
            primary["false_recall"],
            s=42,
            color="#286090",
            edgecolor="white",
            linewidth=0.6,
            alpha=0.9,
        )
        ax.set(
            xlabel="Published BAS lure echo  $E = \\sum_i BAS_i^3$",
            ylabel="Observed false-recall rate",
            title=(
                "BAS cubic echo and false recall\n"
                f"Primary common support, N = {len(primary)} · "
                f"Pearson r = {pearson:.3f} · Spearman ρ = {spearman:.3f}"
            ),
        )
        ax.set_ylim(0, 1)
        ax.grid(alpha=0.2, linewidth=0.7)
        fig.savefig(output / "bas_echo_false_recall.svg", metadata={"Date": None})
        fig.savefig(
            output / "bas_echo_false_recall.png",
            dpi=300,
            metadata={"Software": "drm-similarity-memory"},
        )
        plt.close(fig)


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(output=DEFAULT_OUTPUT):
    subprocess.run(
        [
            str(ROOT / ".venv/bin/python"),
            str(ROOT / "tools/verify_checksums.py"),
            str(ROOT / "data/v1.0/SHA256SUMS"),
        ],
        check=True,
    )
    traces = build_trace_table()
    echoes = build_list_echoes(traces)
    comparison = join_false_recall(echoes)
    summary = summarize(comparison)

    traces = traces.merge(
        comparison[["list", "included"]], on="list", how="left", validate="many_to_one"
    ).rename(columns={"included": "primary_common_support"})
    comparison = comparison.rename(columns={"included": "primary_common_support"})
    primary = comparison.loc[comparison["primary_common_support"]].copy()

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    traces.to_csv(
        output / "trace_activations.csv", index=False, float_format="%.17g"
    )
    comparison.to_csv(
        output / "list_echoes.csv", index=False, float_format="%.17g"
    )
    primary.to_csv(
        output / "false_recall_comparison.csv", index=False, float_format="%.17g"
    )
    summary.to_csv(
        output / "summary_statistics.csv", index=False, float_format="%.17g"
    )
    plot_input = comparison.rename(
        columns={"primary_common_support": "included"}
    )
    scatter_plot(plot_input, summary, output)

    source_paths = [
        ROOT / "data/v1.0/appendix_a.csv",
        ROOT / "data/v1.0/appendix_b.csv",
        ROOT / "results/single_space_baselines/list_predictions.csv",
        ROOT / "models/SPEC.md",
        ROOT / "models/echo.py",
        ROOT / "similarity/published_bas.py",
        ROOT / "experiments/bas_echo.py",
    ]
    provenance = {
        "activation": "A_li = BAS(studied_word_i -> critical_lure)^3; E_l = sum_i A_li",
        "calibration": "not performed because the required training-only CV design is unapproved",
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "command": ".venv/bin/python -m experiments.bas_echo",
        "excluded_lists": comparison.loc[
            ~comparison["primary_common_support"],
            ["list", "exclusion_reason"],
        ].to_dict("records"),
        "outcome": "data/v1.0/appendix_b.csv:false_recall; joined after echo construction",
        "packages": {
            name: importlib.metadata.version(name)
            for name in ["numpy", "scipy", "pandas", "matplotlib"]
        },
        "similarity": "published Appendix A BAS, studied word -> critical lure",
        "support": "audited primary common support read without behavioral-value columns",
        "hashes": {
            str(path.relative_to(ROOT)): _sha256(path) for path in source_paths
        },
    }
    (output / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    print(run(parser.parse_args().output_dir).to_string(index=False))


if __name__ == "__main__":
    main()
