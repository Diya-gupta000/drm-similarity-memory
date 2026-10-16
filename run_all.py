"""Recompute finalized CV analyses, check regression, and rebuild Week 13 outputs."""
import argparse
from pathlib import Path

from experiments import human_recall, human_recognition
from similarity.common import ROOT
from tools.build_headline_figure import build, SCIENTIFIC_FILES


def run(output_root=ROOT, work_dir=None):
    output_root = Path(output_root).resolve()
    work_dir = Path(work_dir).resolve() if work_dir else output_root / '.week13-derived'
    canonical = {b: ROOT / 'results' / (b + '_cv') for b in ['recall', 'recognition']}
    # Avoid accidental rewriting of any research source or historical artifact.
    for protected in [ROOT / 'data', ROOT / 'models', ROOT / 'similarity', ROOT / 'eval',
                      ROOT / 'experiments', ROOT / 'results', ROOT / 'docs']:
        if work_dir == protected or protected in work_dir.parents:
            raise ValueError('Work directory must be outside protected source/result directories')
    directories = {}
    for behavior, runner in [('recall', human_recall), ('recognition', human_recognition)]:
        destination = work_dir / (behavior + '_cv')
        runner.run(destination)  # Recompute; never use saved results as predictions.
        for name in SCIENTIFIC_FILES:
            if (destination / name).read_bytes() != (canonical[behavior] / name).read_bytes():
                raise ValueError(f'{behavior}/{name}: differs from finalized analysis; stopping')
        directories[behavior] = destination
    return build(output_root, directories=directories)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-root', type=Path, default=ROOT)
    parser.add_argument('--work-dir', type=Path)
    args = parser.parse_args()
    run(args.output_root, args.work_dir)
    print('Recomputed recall and recognition; scientific artifacts match. Week 13 outputs regenerated.')
