"""Verify Weeks 1-3 and build the frozen Week 4 reporting assets."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from experiments import similarity_combination_week2 as week2
from experiments import similarity_combination_week3 as week3
from similarity.common import ROOT


OUTPUT = ROOT / "results/similarity_combination_week4"
FIGURES = OUTPUT / "figures"
WEEK1 = ROOT / "results/similarity_combination_week1"
WEEK2 = ROOT / "results/similarity_combination_week2"
WEEK3 = ROOT / "results/similarity_combination_week3"
STATIC_DOCUMENTS = (
    "README.md",
    "final_scientific_report.md",
    "research_summary.md",
)

REUSED_FIGURES = {
    "figure_1_primary_recognition_rmse": "recognition_individual_hybrid_rmse",
    "figure_2_secondary_recall_rmse": "recall_individual_hybrid_rmse",
    "figure_3_recognition_error_relationship": "recognition_bas_distilbert_signed_errors",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _verify_hash_mapping(mapping: dict[str, str], label: str) -> int:
    for relative, expected in mapping.items():
        path = ROOT / relative
        actual = sha256_file(path)
        if actual != expected:
            raise ValueError(f"{label} hash mismatch for {relative}: {actual}")
    return len(mapping)


def verify_prior_provenance() -> list[dict[str, object]]:
    """Verify every file hash recorded by the three frozen analyses."""

    specifications = (
        (
            "week1",
            WEEK1 / "provenance.json",
            ("input_hashes", "code_hashes", "output_hashes"),
        ),
        (
            "week2",
            WEEK2 / "provenance.json",
            ("week1_hashes", "code_hashes", "output_hashes"),
        ),
        (
            "week3",
            WEEK3 / "provenance.json",
            ("input_hashes", "code_hashes", "output_hashes"),
        ),
    )
    rows = []
    for week, path, sections in specifications:
        provenance = json.loads(path.read_text(encoding="utf-8"))
        for section in sections:
            count = _verify_hash_mapping(provenance[section], f"{week}/{section}")
            rows.append(
                {
                    "check": f"{week}_{section}",
                    "status": "passed",
                    "value": count,
                    "source": str(path.relative_to(ROOT)),
                }
            )
    return rows


def verify_scientific_results() -> tuple[list[dict[str, object]], pd.Series]:
    """Reproduce saved metrics and diagnostics without writing prior outputs."""

    (
        week1,
        predictions,
        performance,
        comparisons,
        bootstrap,
        _,
    ) = week3.load_verified_week2()
    metric_check, comparison_check = week3.reproduce_week2_metrics(
        week1, predictions, performance, comparisons
    )
    errors = week3.build_list_level_errors(week1, predictions)
    complementarity, correlations, relationships = week3.complementarity_tables(errors)
    focus, influence = week3.bas_distilbert_recognition_diagnostics(errors)

    pd.testing.assert_frame_equal(
        errors.reset_index(drop=True),
        pd.read_csv(WEEK3 / "list_level_errors.csv", float_precision="round_trip"),
        check_exact=True,
    )
    pd.testing.assert_frame_equal(
        correlations.reset_index(drop=True),
        pd.read_csv(WEEK3 / "error_correlations.csv", float_precision="round_trip"),
        check_exact=True,
    )
    pd.testing.assert_frame_equal(
        focus.reset_index(drop=True),
        pd.read_csv(
            WEEK3 / "bas_distilbert_recognition_lists.csv",
            float_precision="round_trip",
        ),
        check_exact=True,
    )

    week2_provenance = json.loads((WEEK2 / "provenance.json").read_text())
    combinations = week2_provenance["combinations"]
    if len(week1) != 51 or len(combinations) != 4:
        raise ValueError("Frozen list or combination count changed")
    if any(item["weights"] != [0.5, 0.5] for item in combinations):
        raise ValueError("A frozen hybrid weight changed")
    if week2_provenance["outcomes"] != [
        "false_recognition_2025",
        "false_recall_2001",
    ]:
        raise ValueError("Frozen outcome order changed")
    if len(performance) != 16 or len(bootstrap) != 16:
        raise ValueError("Frozen Week 2 table dimensions changed")
    if metric_check[["rmse_absolute_difference", "mae_absolute_difference"]].to_numpy().max() != 0:
        raise ValueError("Week 2 metrics did not reproduce exactly")
    if comparison_check[["rmse_absolute_difference", "mae_absolute_difference"]].to_numpy().max() != 0:
        raise ValueError("Week 2 comparisons did not reproduce exactly")

    target = correlations.loc[
        (correlations.outcome == "false_recognition_2025")
        & (correlations.pair_id == "bas_distilbert")
    ].iloc[0]
    whiskey = focus.loc[focus.list_id == "Whiskey"].iloc[0]
    improved_both = focus.loc[focus.comparison_category == "improves_on_both"]
    if improved_both.list_id.tolist() != [
        "Cold",
        "Cup",
        "Doctor",
        "Fruit",
        "Sleep",
        "Whiskey",
    ]:
        raise ValueError("Week 3 improves-on-both list set changed")
    if not np.isclose(
        whiskey.hybrid_prediction,
        (whiskey.bas_prediction + whiskey.distilbert_prediction) / 2,
        rtol=0,
        atol=0,
    ):
        raise ValueError("Whiskey hybrid is not the exact component average")

    rows = [
        {
            "check": "frozen_week1_input_sha256",
            "status": "passed",
            "value": sha256_file(WEEK1 / "analysis_input.csv"),
            "source": "results/similarity_combination_week1/analysis_input.csv",
        },
        {
            "check": "included_drm_lists",
            "status": "passed",
            "value": len(week1),
            "source": "results/similarity_combination_week1/analysis_input.csv",
        },
        {
            "check": "predetermined_equal_weight_pairs",
            "status": "passed",
            "value": len(combinations),
            "source": "results/similarity_combination_week2/provenance.json",
        },
        {
            "check": "week2_performance_rows_reproduced_exactly",
            "status": "passed",
            "value": len(metric_check),
            "source": "results/similarity_combination_week2/performance.csv",
        },
        {
            "check": "week2_component_differences_reproduced_exactly",
            "status": "passed",
            "value": len(comparison_check),
            "source": "results/similarity_combination_week2/component_comparisons.csv",
        },
        {
            "check": "week2_bootstrap_rows_retained",
            "status": "passed",
            "value": len(bootstrap),
            "source": "results/similarity_combination_week2/bootstrap_rmse_differences.csv",
        },
        {
            "check": "week3_list_model_error_rows_reproduced_exactly",
            "status": "passed",
            "value": len(errors),
            "source": "results/similarity_combination_week3/list_level_errors.csv",
        },
        {
            "check": "week3_pair_diagnostic_rows_reproduced",
            "status": "passed",
            "value": len(complementarity),
            "source": "results/similarity_combination_week3/pair_complementarity.csv",
        },
        {
            "check": "bas_distilbert_recognition_error_correlation",
            "status": "passed",
            "value": target.pearson_error_correlation,
            "source": "results/similarity_combination_week3/error_correlations.csv",
        },
        {
            "check": "bas_distilbert_recognition_lists_improved_on_both",
            "status": "passed",
            "value": len(improved_both),
            "source": "results/similarity_combination_week3/bas_distilbert_recognition_lists.csv",
        },
        {
            "check": "week3_pair_relationship_rows_reproduced",
            "status": "passed",
            "value": len(relationships),
            "source": "results/similarity_combination_week3/pair_relationship_by_outcome.csv",
        },
        {
            "check": "week3_influence_rows_reproduced",
            "status": "passed",
            "value": len(influence),
            "source": "results/similarity_combination_week3/bas_distilbert_recognition_influence.csv",
        },
    ]
    return rows, whiskey


def _copy_static_documents(output: Path, reports_source: Path | None) -> None:
    if reports_source is not None:
        for name in STATIC_DOCUMENTS:
            shutil.copyfile(Path(reports_source) / name, output / name)
    for name in STATIC_DOCUMENTS:
        if not (output / name).is_file():
            raise ValueError(f"Missing Week 4 report document: {name}")


def _copy_week3_figures(figures: Path) -> None:
    for destination, source in REUSED_FIGURES.items():
        for suffix in ("png", "svg"):
            source_path = WEEK3 / f"{source}.{suffix}"
            destination_path = figures / f"{destination}.{suffix}"
            shutil.copyfile(source_path, destination_path)
            if sha256_file(source_path) != sha256_file(destination_path):
                raise ValueError(f"Figure reuse was not byte-exact: {source_path.name}")


def _save_figure(fig, figures: Path, stem: str) -> None:
    fig.savefig(
        figures / f"{stem}.png",
        dpi=300,
        bbox_inches="tight",
        metadata={"Software": "drm-similarity-memory"},
    )
    fig.savefig(
        figures / f"{stem}.svg",
        bbox_inches="tight",
        metadata={"Date": None, "Creator": "drm-similarity-memory"},
    )
    plt.close(fig)


def create_whiskey_illustration(whiskey: pd.Series, figures: Path) -> None:
    """Create one explicitly diagnostic list-level teaching illustration."""

    labels = ["Observed\nhuman rate", "BAS\nprediction", "50/50\naverage", "DistilBERT\nprediction"]
    values = [
        whiskey.observed,
        whiskey.bas_prediction,
        whiskey.hybrid_prediction,
        whiskey.distilbert_prediction,
    ]
    errors = [0.0] + [abs(value - whiskey.observed) for value in values[1:]]
    colors = ["#666666", "#0072B2", "#6A3D9A", "#D55E00"]
    with plt.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titlesize": 15,
            "axes.labelsize": 12,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "svg.hashsalt": "asi-similarity-combination-week4",
        }
    ):
        fig, ax = plt.subplots(figsize=(9.0, 5.2), layout="constrained")
        bars = ax.bar(range(4), values, color=colors, edgecolor="#222222", width=0.68)
        ax.axhline(
            whiskey.observed,
            color="#444444",
            linewidth=1.4,
            linestyle="--",
            label=f"Observed rate = {whiskey.observed:.4f}",
        )
        for index, (bar, value, error) in enumerate(zip(bars, values, errors)):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value + 0.012,
                f"{value:.4f}\n|error| = {error:.4f}",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold" if index == 2 else "normal",
            )
        ax.set_xticks(range(4), labels)
        ax.set_ylabel("False-recognition rate")
        ax.set_ylim(0, 0.84)
        fig.suptitle(
            "Diagnostic illustration: Whiskey list (primary outcome)",
            x=0.075,
            ha="left",
            fontsize=15,
            fontweight="bold",
        )
        ax.set_title(
            "Frozen held-out predictions; selected to illustrate opposite-direction component errors",
            loc="left",
            fontsize=10,
            fontweight="normal",
            pad=10,
        )
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        ax.legend(loc="upper left", frameon=False)
        _save_figure(fig, figures, "figure_4_whiskey_averaging_illustration")


def figure_manifest() -> pd.DataFrame:
    rows = []
    definitions = (
        (
            "1",
            "Primary false-recognition RMSE comparison",
            "primary",
            "figure_1_primary_recognition_rmse",
            "byte-identical reuse of Week 3",
            "RMSE across 51 frozen out-of-fold list predictions; rate units",
        ),
        (
            "2",
            "Secondary false-recall RMSE comparison",
            "secondary",
            "figure_2_secondary_recall_rmse",
            "byte-identical reuse of Week 3",
            "RMSE across 51 frozen out-of-fold list predictions; rate units",
        ),
        (
            "3",
            "BAS versus DistilBERT recognition signed errors",
            "primary diagnostic",
            "figure_3_recognition_error_relationship",
            "byte-identical reuse of Week 3",
            "signed error = prediction minus observed false-recognition rate",
        ),
        (
            "4",
            "Whiskey-list averaging illustration",
            "primary diagnostic illustration",
            "figure_4_whiskey_averaging_illustration",
            "generated from frozen Week 3 list table",
            "observed and predicted false-recognition rates; absolute errors shown",
        ),
    )
    for number, title, role, stem, source, calculation in definitions:
        for file_format in ("png", "svg"):
            rows.append(
                {
                    "figure": number,
                    "title": title,
                    "role": role,
                    "file": f"figures/{stem}.{file_format}",
                    "format": file_format,
                    "source": source,
                    "calculation": calculation,
                }
            )
    return pd.DataFrame(rows)


def _hashes(paths: list[Path]) -> dict[str, str]:
    result = {}
    for path in sorted(set(paths)):
        try:
            label = str(path.relative_to(ROOT))
        except ValueError:
            label = path.name
        if label in result:
            raise ValueError(f"Duplicate provenance hash label: {label}")
        result[label] = sha256_file(path)
    return result


def run(output: Path = OUTPUT, reports_source: Path | None = None) -> dict[str, object]:
    output = Path(output).resolve()
    if output == ROOT / "data" or ROOT / "data" in output.parents:
        raise ValueError("Cannot write Week 4 reporting outputs into scientific inputs")
    output.mkdir(parents=True, exist_ok=True)
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    _copy_static_documents(output, reports_source)

    checks = verify_prior_provenance()
    scientific_checks, whiskey = verify_scientific_results()
    checks.extend(scientific_checks)
    validation = pd.DataFrame(checks)
    validation.to_csv(output / "validation_summary.csv", index=False, float_format="%.17g")

    _copy_week3_figures(figures)
    create_whiskey_illustration(whiskey, figures)
    manifest = figure_manifest()
    manifest.to_csv(output / "figure_manifest.csv", index=False)

    output_paths = [output / name for name in STATIC_DOCUMENTS]
    output_paths.extend([output / "validation_summary.csv", output / "figure_manifest.csv"])
    output_paths.extend(figures / path.name for path in figures.iterdir() if path.is_file())
    input_paths = [
        WEEK1 / "provenance.json",
        WEEK1 / "analysis_input.csv",
        WEEK2 / "provenance.json",
        WEEK2 / "performance.csv",
        WEEK2 / "component_comparisons.csv",
        WEEK2 / "bootstrap_rmse_differences.csv",
        WEEK3 / "provenance.json",
        WEEK3 / "error_correlations.csv",
        WEEK3 / "bas_distilbert_recognition_lists.csv",
        WEEK3 / "bas_distilbert_recognition_influence.csv",
        *(WEEK3 / f"{source}.{suffix}" for source in REUSED_FIGURES.values() for suffix in ("png", "svg")),
    ]
    provenance = {
        "branch": subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT, text=True
        ).strip(),
        "code_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "week3_base_commit": "4159cc491faa3d3345ec477facd5688bf392f304",
        "command": ".venv/bin/python -m experiments.similarity_combination_week4",
        "reporting_only": True,
        "methods_changed": False,
        "models_refit": False,
        "weights_changed": False,
        "lists_removed": False,
        "new_participants": False,
        "primary_outcome": "Chang et al. (2025) CD_Raw false recognition",
        "secondary_outcome": "Roediger et al. (2001) false recall",
        "included_list_count": 51,
        "predetermined_pair_count": 4,
        "bootstrap_n": 10_000,
        "bootstrap_seed": 20_261_029,
        "week1_input_sha256": sha256_file(WEEK1 / "analysis_input.csv"),
        "input_hashes": _hashes(input_paths),
        "code_hashes": _hashes([ROOT / "experiments/similarity_combination_week4.py"]),
        "output_hashes": _hashes(output_paths),
        "reused_week3_figures_are_byte_identical": True,
        "selected_list_illustration": {
            "list_id": "Whiskey",
            "purpose": "diagnostic teaching example only",
            "selection_note": "one of eight opposite-direction-error lists and six lists improved versus both components; not used for inference",
        },
    }
    (output / "provenance.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return provenance


if __name__ == "__main__":
    run()
