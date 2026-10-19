"""Checks for the project-wide one-command regeneration entry point."""

from pathlib import Path
import subprocess
import sys

import pytest

import run_all
from similarity.common import ROOT


def test_final_inventory_is_unique_relative_and_outside_data():
    assert len(run_all.FINAL_ARTIFACTS) == len(set(run_all.FINAL_ARTIFACTS))
    assert len(run_all.FINAL_TABLES) == 33
    assert len(run_all.FINAL_FIGURES) == 8
    for artifact in run_all.FINAL_ARTIFACTS:
        path = Path(artifact)
        assert not path.is_absolute()
        assert path.parts[0] in {"results", "notes", "figs"}
        assert "data" not in path.parts


def test_stage_order_places_dependencies_before_consumers():
    names = [stage.name for stage in run_all.STAGES]
    assert names.index("linear descriptive baselines") < names.index(
        "held-out false-recall comparison"
    )
    assert names.index("held-out false-recall comparison") < names.index(
        "exploratory list-level residual diagnostics"
    )
    assert names.index("held-out 2025 false-recognition comparison") < names.index(
        "recall-versus-recognition synthesis"
    )
    assert names.index("held-out 2025 false-recognition comparison") < names.index(
        "Week 13 headline comparison"
    )


def test_missing_dependency_fails_clearly(tmp_path):
    with pytest.raises(FileNotFoundError, match="data/v1.0 release alone is insufficient"):
        run_all.validate_inputs(tmp_path)


def test_results_inventory_lists_every_final_table_and_figure():
    readme = (ROOT / "results/INVENTORY.md").read_text(encoding="utf-8")
    for artifact in run_all.FINAL_TABLES + run_all.FINAL_FIGURES:
        assert artifact in readme


def test_existing_final_outputs_pass_pipeline_validation():
    run_all.validate_inputs()
    run_all.validate_results()


def test_check_only_works_outside_repository(tmp_path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "run_all.py"), "--check-only"],
        cwd=tmp_path,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "all final outputs are valid" in result.stdout


def test_removed_website_notification_workflow_remains_absent():
    assert not (ROOT / ".github/workflows/notify-website.yml").exists()
