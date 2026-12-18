"""Regenerate every finalized analysis table and figure in dependency order."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Callable

import matplotlib.image as mpimg
import numpy as np
import pandas as pd

from experiments import (
    bas_echo,
    human_recall,
    human_recognition,
    lure_ranking,
    residual_analysis,
    single_space_baselines,
)
from similarity.common import ROOT, normalize_word
from tools import build_criterion_table, build_dissociation_figure, build_headline_figure
from tools import correlate_similarity_spaces
from tools.build_headline_figure import SCIENTIFIC_FILES
from tools.correlate_similarity_spaces import ORDER
from tools.verify_checksums import verify_manifest


REQUIRED_INPUTS = {
    "data/v1.0/SHA256SUMS": "immutable Roediger release manifest",
    "data/v1.0/appendix_a.csv": "55 lists and 15 studied words per list",
    "data/v1.0/appendix_b.csv": "2001 false-recall and recognition criteria",
    "data/criterion/SHA256SUMS": "additional criterion manifest",
    "data/criterion/chang_2025.csv": "2025 CD_Raw recognition and MGS gist criteria",
    "data/criterion.csv": "validated joined criterion table",
    "data/bas/metadata.json": "external-USF BAS QC metadata",
    "data/bas/required_associations.csv": "external-USF BAS QC subset",
    "data/lsa/metadata.json": "TASA LSA cache metadata",
    "data/lsa/required_vectors.npz": "compact TASA LSA vectors",
    "data/embeddings/metadata.json": "GloVe cache metadata",
    "data/embeddings/required_vectors.npz": "compact GloVe vectors",
    "data/transformer/metadata.json": "DistilBERT cache metadata",
    "data/transformer/required_vectors.npz": "compact DistilBERT vectors",
    "data/phonemes.csv": "versioned phonological forms",
}


SPACE_CORRELATION_ARTIFACTS = (
    "results/space_correlations/pair_similarities.csv",
    "results/space_correlations/coverage.csv",
    "results/space_correlations/common_support_pearson.csv",
    "results/space_correlations/pairwise_complete_pearson.csv",
    "results/space_correlations/pairwise_complete_n.csv",
    "results/space_correlations/common_support_heatmap.png",
    "results/space_correlations/common_support_heatmap.svg",
    "results/space_correlations/summary.txt",
)
BAS_ECHO_ARTIFACTS = (
    "results/bas_echo/trace_activations.csv",
    "results/bas_echo/list_echoes.csv",
    "results/bas_echo/false_recall_comparison.csv",
    "results/bas_echo/summary_statistics.csv",
    "results/bas_echo/bas_echo_false_recall.png",
    "results/bas_echo/bas_echo_false_recall.svg",
    "results/bas_echo/provenance.json",
)
LINEAR_BASELINE_ARTIFACTS = (
    "results/single_space_baselines/primary_common_metrics.csv",
    "results/single_space_baselines/secondary_space_specific_metrics.csv",
    "results/single_space_baselines/list_predictions.csv",
    "results/single_space_baselines/missing_pairs.csv",
    "results/single_space_baselines/pair_similarities.csv",
    "results/single_space_baselines/provenance.json",
)


def _cv_artifacts(behavior: str):
    directory = f"results/{behavior}_cv"
    return tuple(
        f"{directory}/{name}"
        for name in (
            "fold_predictions.csv",
            "metrics.csv",
            "bootstrap_intervals.csv",
            "pairwise_rmse_differences.csv",
            "support.csv",
            "list_scores.csv",
            "README.md",
            "provenance.json",
        )
    )


RECALL_ARTIFACTS = _cv_artifacts("recall")
RECOGNITION_ARTIFACTS = _cv_artifacts("recognition")
HEADLINE_ARTIFACTS = (
    "results/headline_comparison.csv",
    "results/headline_qc.csv",
    "results/headline_audit.json",
    "results/README.md",
    "figs/headline_comparison.png",
)
TASK_D_ARTIFACTS = tuple(
    f"results/task_d/{name}"
    for name in (
        "list_lure_predictions.csv",
        "candidate_rankings.csv",
        "candidate_coverage.csv",
        "ranking_metrics.csv",
        "task_d_comparison.png",
        "task_d_comparison.svg",
        "TASK_D.md",
        "provenance.json",
    )
)
RESIDUAL_ARTIFACTS = ("results/item_level.csv", "notes/residuals.md")
DISSOCIATION_ARTIFACTS = (
    "figs/recall_vs_recognition.png",
    "results/dissociation.md",
)
FINAL_ARTIFACTS = (
    SPACE_CORRELATION_ARTIFACTS
    + BAS_ECHO_ARTIFACTS
    + LINEAR_BASELINE_ARTIFACTS
    + RECALL_ARTIFACTS
    + RECOGNITION_ARTIFACTS
    + HEADLINE_ARTIFACTS
    + TASK_D_ARTIFACTS
    + RESIDUAL_ARTIFACTS
    + DISSOCIATION_ARTIFACTS
)
FINAL_TABLES = tuple(path for path in FINAL_ARTIFACTS if path.endswith(".csv"))
FINAL_FIGURES = tuple(
    path for path in FINAL_ARTIFACTS if path.endswith((".png", ".svg"))
)


@dataclass(frozen=True)
class Stage:
    name: str
    artifacts: tuple[str, ...]
    runner: Callable[[Path], object]


STAGES = (
    Stage(
        "representation similarity QC",
        SPACE_CORRELATION_ARTIFACTS,
        lambda work: correlate_similarity_spaces.run(work / "results/space_correlations"),
    ),
    Stage(
        "BAS cubic-echo diagnostic",
        BAS_ECHO_ARTIFACTS,
        lambda work: bas_echo.run(work / "results/bas_echo"),
    ),
    Stage(
        "linear descriptive baselines",
        LINEAR_BASELINE_ARTIFACTS,
        lambda work: single_space_baselines.run(
            work / "results/single_space_baselines"
        ),
    ),
    Stage(
        "held-out false-recall comparison",
        RECALL_ARTIFACTS,
        lambda work: human_recall.run(work / "results/recall_cv"),
    ),
    Stage(
        "held-out 2025 false-recognition comparison",
        RECOGNITION_ARTIFACTS,
        lambda work: human_recognition.run(work / "results/recognition_cv"),
    ),
    Stage(
        "Week 13 headline comparison",
        HEADLINE_ARTIFACTS,
        lambda work: build_headline_figure.build(
            work,
            directories={
                "recall": work / "results/recall_cv",
                "recognition": work / "results/recognition_cv",
            },
        ),
    ),
    Stage(
        "Task D ranking and closed-set identification",
        TASK_D_ARTIFACTS,
        lambda work: lure_ranking.run(work / "results/task_d"),
    ),
    Stage(
        "exploratory list-level residual diagnostics",
        RESIDUAL_ARTIFACTS,
        lambda work: residual_analysis.run(
            work / "results/item_level.csv", work / "notes/residuals.md"
        ),
    ),
    Stage(
        "recall-versus-recognition synthesis",
        DISSOCIATION_ARTIFACTS,
        lambda work: build_dissociation_figure.build(
            output_root=work, results_root=work / "results"
        ),
    ),
)


EXPECTED_ROWS = {
    "results/space_correlations/pair_similarities.csv": 825,
    "results/space_correlations/coverage.csv": 5,
    "results/space_correlations/common_support_pearson.csv": 5,
    "results/space_correlations/pairwise_complete_pearson.csv": 5,
    "results/space_correlations/pairwise_complete_n.csv": 5,
    "results/bas_echo/trace_activations.csv": 825,
    "results/bas_echo/list_echoes.csv": 55,
    "results/bas_echo/false_recall_comparison.csv": 51,
    "results/bas_echo/summary_statistics.csv": 1,
    "results/single_space_baselines/primary_common_metrics.csv": 10,
    "results/single_space_baselines/secondary_space_specific_metrics.csv": 10,
    "results/single_space_baselines/list_predictions.csv": 1100,
    "results/single_space_baselines/missing_pairs.csv": 13,
    "results/single_space_baselines/pair_similarities.csv": 825,
    "results/recall_cv/fold_predictions.csv": 255,
    "results/recall_cv/metrics.csv": 5,
    "results/recall_cv/bootstrap_intervals.csv": 5,
    "results/recall_cv/pairwise_rmse_differences.csv": 10,
    "results/recall_cv/support.csv": 55,
    "results/recall_cv/list_scores.csv": 51,
    "results/recognition_cv/fold_predictions.csv": 255,
    "results/recognition_cv/metrics.csv": 5,
    "results/recognition_cv/bootstrap_intervals.csv": 5,
    "results/recognition_cv/pairwise_rmse_differences.csv": 10,
    "results/recognition_cv/support.csv": 55,
    "results/recognition_cv/list_scores.csv": 51,
    "results/headline_comparison.csv": 10,
    "results/headline_qc.csv": 100,
    "results/task_d/list_lure_predictions.csv": 550,
    "results/task_d/candidate_rankings.csv": 11545,
    "results/task_d/candidate_coverage.csv": 275,
    "results/task_d/ranking_metrics.csv": 142,
    "results/item_level.csv": 550,
}


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _snapshot_v1() -> dict[str, str]:
    directory = ROOT / "data/v1.0"
    return {
        str(path.relative_to(ROOT)): _hash(path)
        for path in sorted(directory.iterdir())
        if path.is_file()
    }


def validate_inputs(root: Path = ROOT) -> None:
    """Fail before analysis when a tracked scientific dependency is unavailable."""

    root = Path(root).resolve()
    missing = [f"{path} ({description})" for path, description in REQUIRED_INPUTS.items()
               if not (root / path).is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing required analysis dependencies:\n- " + "\n- ".join(missing)
            + "\nThe immutable data/v1.0 release alone is insufficient for the "
            "five-space and 2025-criterion analyses; do not substitute another dataset."
        )
    if root != ROOT:
        return
    verify_manifest(ROOT / "data/v1.0/SHA256SUMS")
    verify_manifest(ROOT / "data/criterion/SHA256SUMS")
    build_criterion_table.run(check=True)
    human_recall.verify_inputs()


def _publish_stage(stage: Stage, work: Path) -> None:
    missing = []
    for relative in stage.artifacts:
        source = work / relative
        if not source.is_file() or source.stat().st_size == 0:
            missing.append(relative)
    if missing:
        raise FileNotFoundError(
            f"Stage {stage.name!r} did not create required artifacts: {missing}"
        )
    for relative in stage.artifacts:
        source = work / relative
        destination = ROOT / relative
        if destination == ROOT / "data" or ROOT / "data" in destination.parents:
            raise ValueError(f"Refusing to publish generated output into data/: {relative}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def _validate_png(path: Path) -> None:
    image = mpimg.imread(path)
    if image.ndim not in (2, 3) or min(image.shape[:2]) < 100:
        raise ValueError(f"Unreadable or unexpectedly small figure: {path}")


def validate_results(root: Path = ROOT) -> None:
    """Check the complete final inventory, list pairing, criteria, and arithmetic."""

    root = Path(root).resolve()
    missing = [relative for relative in FINAL_ARTIFACTS if not (root / relative).is_file()]
    if missing:
        raise FileNotFoundError("Missing regenerated artifacts: " + ", ".join(missing))
    empty = [relative for relative in FINAL_ARTIFACTS if (root / relative).stat().st_size == 0]
    if empty:
        raise ValueError("Empty regenerated artifacts: " + ", ".join(empty))
    for relative, expected in EXPECTED_ROWS.items():
        actual = len(pd.read_csv(root / relative))
        if actual != expected:
            raise ValueError(f"{relative}: expected {expected} rows, found {actual}")

    recall_support = pd.read_csv(root / "results/recall_cv/support.csv")
    recognition_support = pd.read_csv(root / "results/recognition_cv/support.csv")
    pd.testing.assert_frame_equal(recall_support, recognition_support, check_exact=True)
    included = recall_support.loc[recall_support.included, "list"].tolist()
    excluded = recall_support.loc[~recall_support.included, "list"].tolist()
    if len(included) != 51 or excluded != ["Army", "Citizen", "City", "Rubber"]:
        raise ValueError("Final held-out analyses must share the audited 51-list support")

    for behavior, runner in (
        ("recall", human_recall),
        ("recognition", human_recognition),
    ):
        directory = root / f"results/{behavior}_cv"
        folds = pd.read_csv(directory / "fold_predictions.csv", float_precision="round_trip")
        metrics = pd.read_csv(directory / "metrics.csv", float_precision="round_trip")
        expected_metrics = runner.summarize(folds, included)
        pd.testing.assert_frame_equal(metrics, expected_metrics, check_exact=True)
        outcome = runner.load_recall() if behavior == "recall" else runner.load_recognition()
        observed_column = f"observed_false_{behavior}"
        for space in ORDER:
            block = folds[folds.space == space].sort_values("held_out_list")
            expected = np.asarray(
                [outcome.loc[normalize_word(name)] for name in included], dtype=float
            )
            if not np.array_equal(block[observed_column].to_numpy(), expected):
                raise ValueError(f"{behavior}: saved folds use the wrong criterion")

    item = pd.read_csv(root / "results/item_level.csv")
    eligible = item[item.five_space_common_support]
    if (
        len(eligible) != 510
        or item.duplicated(["list_id", "space", "outcome"]).any()
        or not np.allclose(
            eligible.residual,
            eligible.observed_rate - eligible.heldout_prediction,
            rtol=0,
            atol=5e-16,
        )
    ):
        raise ValueError("Residual artifact failed support, uniqueness, or arithmetic checks")

    task_metrics = pd.read_csv(root / "results/task_d/ranking_metrics.csv")
    bas_id = task_metrics[
        (task_metrics.analysis == "within_list_identification")
        & (task_metrics.space == "bas")
        & (task_metrics.metric == "top1")
        & (task_metrics.support_type == "primary_four_space_common")
    ]
    if len(bas_id) != 1 or not bas_id.status.iloc[0].startswith("unavailable"):
        raise ValueError("BAS closed-set identification must remain unavailable, not zero")

    for relative in FINAL_FIGURES:
        path = root / relative
        if path.suffix == ".png":
            _validate_png(path)
        elif "<svg" not in path.read_text(encoding="utf-8")[:1000]:
            raise ValueError(f"Unreadable SVG figure: {relative}")

    inventory_path = root / "results/INVENTORY.md"
    if not inventory_path.is_file():
        raise FileNotFoundError("results/INVENTORY.md is required for the final inventory")
    readme = inventory_path.read_text(encoding="utf-8")
    undocumented = [relative for relative in FINAL_TABLES + FINAL_FIGURES if relative not in readme]
    if undocumented:
        raise ValueError("results/INVENTORY.md does not inventory: " + ", ".join(undocumented))
    lower_readme = readme.lower()
    for phrase in ("held-out", "descriptive/in-sample", "exploratory", "cd_raw"):
        if phrase not in lower_readme:
            raise ValueError(f"results/README.md must state the {phrase!r} distinction")


def run() -> float:
    started = time.monotonic()
    validate_inputs()
    before = _snapshot_v1()
    with tempfile.TemporaryDirectory(prefix="drm-run-all-") as directory:
        work = Path(directory)
        for number, stage in enumerate(STAGES, start=1):
            stage_started = time.monotonic()
            print(f"[{number}/{len(STAGES)}] {stage.name} ...", flush=True)
            try:
                stage.runner(work)
                _publish_stage(stage, work)
            except Exception as error:
                raise RuntimeError(
                    f"Required stage failed: {stage.name}: {error}"
                ) from error
            elapsed = time.monotonic() - stage_started
            print(f"[{number}/{len(STAGES)}] {stage.name}: complete in {elapsed:.1f}s", flush=True)
    validate_results()
    verify_manifest(ROOT / "data/v1.0/SHA256SUMS")
    if before != _snapshot_v1():
        raise RuntimeError("data/v1.0 changed during regeneration")
    elapsed = time.monotonic() - started
    print(
        f"Regenerated {len(FINAL_TABLES)} final tables and {len(FINAL_FIGURES)} figures "
        f"in {elapsed:.1f}s; data/v1.0 is unchanged.",
        flush=True,
    )
    return elapsed


SUPPLEMENTARY_FILES = {
    'task_d': (
        ('list_lure_predictions.csv', 'list_lure_predictions.csv'),
        ('candidate_rankings.csv', 'candidate_rankings.csv'),
        ('candidate_coverage.csv', 'candidate_coverage.csv'),
        ('ranking_metrics.csv', 'ranking_metrics.csv'),
        ('task_d_comparison.png', 'task_d_comparison.png'),
        ('task_d_comparison.svg', 'task_d_comparison.svg'),
        ('TASK_D.md', 'TASK_D.md'),
    ),
    'residual': (
        ('item_level.csv', 'item_level.csv'),
        ('residuals.md', 'residuals.md'),
    ),
    'dissociation': (
        ('figs/recall_vs_recognition.png', 'figs/recall_vs_recognition.png'),
        ('results/dissociation.md', 'results/dissociation.md'),
    ),
}


def _compare(generated, approved, label):
    if not generated.is_file() or not approved.is_file():
        raise FileNotFoundError(f'{label}: missing generated or approved artifact')
    if generated.read_bytes() != approved.read_bytes():
        raise ValueError(f'{label}: differs from finalized artifact; stopping')


def reproduce_supplementary(work_dir):
    """Execute existing entry points in isolation and compare scientific outputs."""
    supplement = work_dir / 'supplementary'
    task = supplement / 'task_d'
    residual = supplement / 'residual'
    dissociation = supplement / 'dissociation'
    for directory in (task, residual, dissociation):
        directory.mkdir(parents=True, exist_ok=True)
    commands = (
        (sys.executable, '-m', 'experiments.lure_ranking',
         '--output-dir', str(task)),
        (sys.executable, '-m', 'experiments.residual_analysis',
         '--item-output', str(residual / 'item_level.csv'),
         '--note-output', str(residual / 'residuals.md')),
        (sys.executable, '-m', 'tools.build_dissociation_figure',
         '--output-root', str(dissociation)),
    )
    for command in commands:
        subprocess.run(command, cwd=ROOT, check=True)

    for source, expected in SUPPLEMENTARY_FILES['task_d']:
        _compare(task / source, ROOT / 'results/task_d' / expected,
                 f'Task D/{source}')
    for source, expected in SUPPLEMENTARY_FILES['residual']:
        canonical = (ROOT / 'results/item_level.csv' if expected == 'item_level.csv'
                     else ROOT / 'notes/residuals.md')
        _compare(residual / source, canonical, f'Residual/{source}')
    for source, expected in SUPPLEMENTARY_FILES['dissociation']:
        _compare(dissociation / source, ROOT / expected, f'Dissociation/{source}')
    # Task D provenance.json records the current Git commit, so its SHA
    # may differ from the historical approved artifact without any scientific
    # output changing. The generated provenance remains available for inspection.
    return supplement


def run_headline(output_root=ROOT, work_dir=None, include_supplementary=False):
    """Preserve origin/main's isolated recall/recognition headline workflow.

    With include_supplementary, also rerun Task D, residual and dissociation
    entry points in isolation and compare them with the approved artifacts.
    """

    output_root = Path(output_root).resolve()
    work_dir = Path(work_dir).resolve() if work_dir else output_root / ".week13-derived"
    canonical = {
        behavior: ROOT / "results" / f"{behavior}_cv"
        for behavior in ("recall", "recognition")
    }
    for protected in (
        ROOT / "data",
        ROOT / "models",
        ROOT / "similarity",
        ROOT / "eval",
        ROOT / "experiments",
        ROOT / "results",
        ROOT / "docs",
    ):
        if work_dir == protected or protected in work_dir.parents:
            raise ValueError("Work directory must be outside protected source/result directories")
    directories = {}
    for behavior, runner in (
        ("recall", human_recall),
        ("recognition", human_recognition),
    ):
        destination = work_dir / f"{behavior}_cv"
        runner.run(destination)
        for name in SCIENTIFIC_FILES:
            _compare(destination / name, canonical[behavior] / name, f"{behavior}/{name}")
        directories[behavior] = destination
    headline = build_headline_figure.build(output_root, directories=directories)
    if include_supplementary:
        reproduce_supplementary(work_dir)
    return headline


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="validate required inputs and existing final outputs without regenerating",
    )
    parser.add_argument(
        "--headline-only",
        "--core-only",
        dest="headline_only",
        action="store_true",
        help="run the preserved isolated recall/recognition Week 13 headline workflow "
        "(--core-only is an alias)",
    )
    parser.add_argument(
        "--compare-supplementary",
        action="store_true",
        help="with --headline-only, also rerun Task D, residual and dissociation "
        "entry points in isolation and compare them with the approved outputs",
    )
    parser.add_argument("--output-root", type=Path, default=ROOT)
    parser.add_argument("--work-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.check_only:
            validate_inputs()
            validate_results()
            print("Required inputs and all final outputs are valid.")
        elif args.headline_only:
            run_headline(
                args.output_root, args.work_dir,
                include_supplementary=args.compare_supplementary,
            )
            print(
                "Recomputed recall and recognition; scientific artifacts match. "
                "Week 13 outputs regenerated."
            )
            if args.compare_supplementary:
                print("Task D, residual and dissociation outputs match approved artifacts.")
        elif args.compare_supplementary:
            parser.error("--compare-supplementary requires --headline-only/--core-only")
        else:
            run()
    except Exception as error:
        print(f"run_all.py failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
