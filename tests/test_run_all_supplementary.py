"""Focused packaging tests for the complete one-command human-arm runner."""
from pathlib import Path
import shutil

import pytest

import run_all
from similarity.common import ROOT


def test_supplementary_dispatch_and_artifact_matching(tmp_path, monkeypatch):
    called = []

    def fake_run(command, cwd, check):
        assert cwd == ROOT and check
        called.append(tuple(command))
        if 'experiments.lure_ranking' in command:
            destination = Path(command[command.index('--output-dir') + 1])
            for src, dst in run_all.SUPPLEMENTARY_FILES['task_d']:
                shutil.copyfile(ROOT / 'results/task_d' / dst, destination / src)
        elif 'experiments.residual_analysis' in command:
            item = Path(command[command.index('--item-output') + 1])
            note = Path(command[command.index('--note-output') + 1])
            shutil.copyfile(ROOT / 'results/item_level.csv', item)
            shutil.copyfile(ROOT / 'notes/residuals.md', note)
        elif 'tools.build_dissociation_figure' in command:
            destination = Path(command[command.index('--output-root') + 1])
            for src, dst in run_all.SUPPLEMENTARY_FILES['dissociation']:
                target = destination / src
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / dst, target)
        else:
            raise AssertionError(f'Unexpected command: {command}')

    monkeypatch.setattr(run_all.subprocess, 'run', fake_run)
    output = run_all.reproduce_supplementary(tmp_path)
    assert len(called) == 3
    assert output == tmp_path / 'supplementary'
    assert all(call[0] == run_all.sys.executable for call in called)


def test_supplementary_mismatch_is_blocking(tmp_path, monkeypatch):
    def fake_run(command, cwd, check):
        destination = tmp_path / 'supplementary'
        if 'experiments.lure_ranking' in command:
            out = destination / 'task_d'
            for src, dst in run_all.SUPPLEMENTARY_FILES['task_d']:
                shutil.copyfile(ROOT / 'results/task_d' / dst, out / src)
            (out / 'ranking_metrics.csv').write_text('corrupt\n')
        elif 'experiments.residual_analysis' in command:
            out = destination / 'residual'
            shutil.copyfile(ROOT / 'results/item_level.csv', out / 'item_level.csv')
            shutil.copyfile(ROOT / 'notes/residuals.md', out / 'residuals.md')
        else:
            out = destination / 'dissociation'
            for src, dst in run_all.SUPPLEMENTARY_FILES['dissociation']:
                target = out / src
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / dst, target)

    monkeypatch.setattr(run_all.subprocess, 'run', fake_run)
    with pytest.raises(ValueError, match='Task D/ranking_metrics.csv'):
        run_all.reproduce_supplementary(tmp_path)


def test_reject_corrupt_or_missing_scientific_outputs(tmp_path):
    generated = tmp_path / 'generated.csv'
    approved = tmp_path / 'approved.csv'
    generated.write_text('1,2\n')
    approved.write_text('1,2\n')
    run_all._compare(generated, approved, 'sample')
    generated.write_text('1,3\n')
    with pytest.raises(ValueError, match='sample'):
        run_all._compare(generated, approved, 'sample')
    generated.unlink()
    with pytest.raises(FileNotFoundError, match='sample'):
        run_all._compare(generated, approved, 'sample')
