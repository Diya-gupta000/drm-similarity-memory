"""Reproduce finalized human-memory outputs without altering scientific methods."""
import argparse
import subprocess
import sys
from pathlib import Path

from experiments import human_recall, human_recognition
from similarity.common import ROOT
from tools.build_headline_figure import build, SCIENTIFIC_FILES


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


def run(output_root=ROOT, work_dir=None, include_supplementary=False):
    output_root = Path(output_root).resolve()
    work_dir = Path(work_dir).resolve() if work_dir else output_root / '.week13-derived'
    canonical = {b: ROOT / 'results' / (b + '_cv') for b in ['recall', 'recognition']}
    # Preserve original protection against writing to scientific inputs and records.
    for protected in [ROOT / 'data', ROOT / 'models', ROOT / 'similarity', ROOT / 'eval',
                      ROOT / 'experiments', ROOT / 'results', ROOT / 'docs']:
        if work_dir == protected or protected in work_dir.parents:
            raise ValueError('Work directory must be outside protected source/result directories')
    directories = {}
    for behavior, runner in [('recall', human_recall), ('recognition', human_recognition)]:
        destination = work_dir / (behavior + '_cv')
        runner.run(destination)
        for name in SCIENTIFIC_FILES:
            _compare(destination / name, canonical[behavior] / name,
                     f'{behavior}/{name}')
        directories[behavior] = destination
    headline = build(output_root, directories=directories)
    if include_supplementary:
        reproduce_supplementary(work_dir)
    return headline


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-root', type=Path, default=ROOT)
    parser.add_argument('--work-dir', type=Path)
    parser.add_argument('--core-only', action='store_true',
                        help='Reproduce recall, recognition and headline only')
    args = parser.parse_args()
    run(args.output_root, args.work_dir, include_supplementary=not args.core_only)
    if args.core_only:
        print('Recall, recognition and Week 13 headline reproduced.')
    else:
        print('All required human-arm analyses reproduced and compared to approved outputs.')
