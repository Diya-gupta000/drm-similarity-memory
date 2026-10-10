"""Reproduce the pre-specified five-space cubic false-recall LOOCV analysis."""
import argparse
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from eval.bootstrap import paired_rmse_bootstrap, SEED, BOOTSTRAP_N, CONFIDENCE_LEVEL
from eval.cross_validation import leave_one_list_out, validate_predictions
from eval.metrics import evaluate
from models.echo import echo_intensity
from models.support import compute_primary_support, load_support_spaces, SUPPORT_INPUT_PATHS
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import load_pairs, score_pairs, ORDER
from tools.verify_checksums import verify_manifest, sha256_file


def verify_inputs():
    for directory in ['data/v1.0', 'data/criterion']:
        verify_manifest(ROOT / directory / 'SHA256SUMS')
    for directory in ['data/lsa', 'data/embeddings', 'data/transformer']:
        metadata = json.loads((ROOT / directory / 'metadata.json').read_text())
        if sha256_file(ROOT / directory / 'required_vectors.npz') != metadata['cache']['sha256']:
            raise ValueError(f'Fixed representation checksum mismatch: {directory}')


def load_recall():
    """Load only recall and identities, verifying the joined criterion copy."""
    original = pd.read_csv(ROOT / 'data/v1.0/appendix_b.csv',
                           usecols=['critical_item', 'false_recall'])
    joined = pd.read_csv(ROOT / 'data/criterion.csv',
                         usecols=['list', 'false_recall_2001'])
    original['critical_item'] = original.critical_item.map(normalize_word)
    joined['list'] = joined['list'].map(normalize_word)
    a = original.set_index('critical_item').false_recall.sort_index()
    b = joined.set_index('list').false_recall_2001.sort_index()
    if (len(a) != 55 or not a.index.is_unique or not b.index.is_unique
            or not a.index.equals(b.index) or not np.array_equal(a.to_numpy(), b.to_numpy())
            or not np.isfinite(a).all()):
        raise ValueError('Joined recall criterion does not equal frozen Appendix B')
    return a


def prepare_scores():
    support = compute_primary_support()
    pairs = score_pairs(load_pairs(), load_support_spaces())
    included = sorted(support.loc[support.included, 'list'])
    scores = pd.DataFrame(index=pd.Index(included, name='list'), columns=ORDER, dtype=float)
    for name in included:
        group = pairs[pairs['list'] == name].sort_values('position')
        for space in ORDER:
            scores.loc[name, space] = echo_intensity(group[space].to_numpy())
    return support, scores


def summarize(folds, lists):
    validate_predictions(folds, lists, ORDER)
    rows = []
    for space in ORDER:
        block = folds[folds.space == space].sort_values('held_out_list')
        y, pred = block.observed_false_recall, block.predicted_false_recall
        metrics = evaluate(y, pred, pred)
        raw = evaluate(y, pred, block.raw_model_score)
        rows.append(dict(space=space, n_lists=len(block), **metrics,
                         raw_echo_pearson_r=raw['pearson_r'],
                         raw_echo_spearman_rho=raw['spearman_rho'],
                         raw_echo_correlation_status=raw['correlation_status'],
                         out_of_range_count=int(block.out_of_range.sum()),
                         zero_slope_fold_count=int((block.slope == 0).sum())))
    metrics = pd.DataFrame(rows)
    metrics['rank_by_rmse'] = metrics.rmse.rank(method='min').astype(int)
    return metrics


def markdown_table(frame):
    def display(value):
        return f'{value:.6f}' if isinstance(value, (float, np.floating)) else str(value)
    return '\n'.join(['| ' + ' | '.join(frame.columns) + ' |',
                      '| ' + ' | '.join(['---'] * len(frame.columns)) + ' |'] +
                     ['| ' + ' | '.join(map(display, row)) + ' |'
                      for row in frame.itertuples(index=False, name=None)])


def results_note(metrics, intervals, differences, support):
    included = support.loc[support.included, 'list'].tolist()
    excluded = support.loc[~support.included, 'list'].tolist()
    table = metrics.merge(intervals[['space', 'ci_lower', 'ci_upper']], on='space')
    cols = ['space', 'n_lists', 'rmse', 'mae', 'pearson_r', 'spearman_rho',
            'ci_lower', 'ci_upper', 'rank_by_rmse', 'out_of_range_count',
            'zero_slope_fold_count']
    qc_path = ROOT / 'results/single_space_baselines/primary_common_metrics.csv'
    qc = 'Historical linear baseline unavailable; no QC comparison performed.'
    if qc_path.exists():
        old = pd.read_csv(qc_path)
        old = old[(old.outcome == 'false_recall') & (old.support_type == 'primary_common')]
        if set(old.space) != set(ORDER) or len(old) != len(ORDER):
            raise ValueError('Invalid historical QC table')
        old = old[['space', 'rmse']].rename(columns={'rmse': 'linear_in_sample_rmse'})
        old['linear_in_sample_rank'] = old.linear_in_sample_rmse.rank(method='min').astype(int)
        comparison = metrics[['space', 'rmse', 'rank_by_rmse']].merge(old, on='space')
        comparison['cv_minus_linear_rmse'] = comparison.rmse - comparison.linear_in_sample_rmse
        qc = markdown_table(comparison) + '\n\nRankings ' + (
            'agree.' if (comparison.rank_by_rmse == comparison.linear_in_sample_rank).all()
            else 'differ; this is reported without changing the design.')
        qc += (' The historical baseline uses a linear sum and full-sample calibration; '
               'the CV analysis uses cubic echo and held-out calibration. Differences '
               'therefore combine model and evaluation effects, not just a CV penalty. '
               'Positive cv_minus_linear_rmse means weaker predictive error; negative '
               'means lower error. No requirement enforces either direction.')
    best = metrics.loc[metrics.rmse.idxmin(), 'space']
    return f'''# Five-Space False-Recall Cross-Validation

## Pre-specified design

See ../../docs/recall_cv_design.md, written before implementation and comparisons.
Shared dynamic support: {len(included)} lists; excluded: {', '.join(excluded)}.
LOOCV uses identical sorted list folds for all five spaces, with {len(included)-1}
training lists per fold. Fixed echo is sum of 15 signed cubed similarities.
Training-only least-squares calibration: free intercept, slope >= 0; constant
training echo or negative unconstrained slope yields the training mean (slope 0).
Predictions are not clipped. Primary ranking metric is pooled held-out RMSE;
secondary MAE and Pearson/Spearman describe held-out predictions. Separate
raw_echo correlation columns in metrics.csv preserve SPEC's descriptive convention.
Undefined correlations are explicitly identified in the status columns.

Paired list bootstrap: {BOOTSTRAP_N} shared resamples, seed {SEED}, NumPy PCG64,
{CONFIDENCE_LEVEL:.0%} percentile intervals with linear quantiles. No refitting.
No outcome-based tuning or post-hoc metric selection occurred.

## Results

{markdown_table(table[cols])}

## Uncertainty

Intervals above are for RMSE. All paired differences below are RMSE(a)-RMSE(b);
negative favors a. Intervals are descriptive and not multiplicity-adjusted.

{markdown_table(differences[['space_a', 'space_b', 'rmse_difference', 'ci_lower', 'ci_upper']])}

## Interpretation

{best} showed the lowest cross-validated RMSE under the pre-specified fixed-model
comparison. This does not establish a neural mechanism or definitive ranking.

Zero-slope folds predict the training recall mean. Under LOOCV this mean is
(sum of all outcomes minus the held-out outcome)/(N-1), so an intercept-only
predictor can have a strongly negative held-out prediction correlation despite
near-mean RMSE. The zero_slope_fold_count column makes this calibration behavior
explicit; raw-echo correlations are separately reported. This is a diagnostic
of the fixed calibration, not a reason to change the primary metric.

## Diagnostic comparison with the preserved linear in-sample baseline

{qc}

## Limitations

The sample contains {len(included)} lists and representations may be correlated.
Bootstrap intervals condition on fixed held-out predictions and do not encompass
all training-sample uncertainty; LOOCV training sets overlap. Marginal interval
overlap alone is not a test of differences. Pairwise intervals are exploratory
uncertainty summaries, not evidence for a unique memory geometry.

## Reproduction and artifacts

Run `.venv/bin/python -m experiments.human_recall` from the repository root.
Use `--output-dir PATH` for a clean independent destination. The runner rebuilds
support, echoes, folds, metrics and intervals from frozen scientific inputs.
It reads historical metrics only after CV for the diagnostic above.

- fold_predictions.csv: one row per space and held-out list, coefficients and flags.
- metrics.csv: pooled errors, prediction correlations, raw-echo correlations and ranks.
- bootstrap_intervals.csv: RMSE intervals and fixed bootstrap settings.
- pairwise_rmse_differences.csv: all ten paired differences and intervals.
- support.csv: complete 55-list support and exclusion reasons.
- list_scores.csv: outcome-free echoes for included lists.
- provenance.json: environment, commit plus working-code hashes, input/output hashes.

Exact supported lists: {', '.join(included)}.
'''


def run(output=ROOT / 'results/recall_cv'):
    verify_inputs()
    support, scores = prepare_scores()
    recall = load_recall()
    aligned = pd.Series([recall.loc[normalize_word(name)] for name in scores.index],
                        index=scores.index)
    folds = leave_one_list_out(scores, aligned)
    metrics = summarize(folds, scores.index)
    predictions = folds.pivot(index='held_out_list', columns='space',
                              values='predicted_false_recall').loc[scores.index, list(ORDER)]
    intervals, differences = paired_rmse_bootstrap(aligned, predictions, ORDER)
    if not np.allclose(metrics.rmse, intervals.estimate, rtol=1e-14, atol=0):
        raise ValueError('Bootstrap point estimates disagree with pooled RMSE')
    output = Path(output).resolve()
    if output == ROOT / 'data' or (ROOT / 'data') in output.parents:
        raise ValueError('Cannot write outputs into scientific inputs')
    output.mkdir(parents=True, exist_ok=True)
    tables = dict(fold_predictions=folds, metrics=metrics, bootstrap_intervals=intervals,
                  pairwise_rmse_differences=differences, support=support,
                  list_scores=scores.reset_index())
    for name, frame in tables.items():
        frame.to_csv(output / f'{name}.csv', index=False, float_format='%.17g', na_rep='NA')
    (output / 'README.md').write_text(results_note(metrics, intervals, differences, support))
    inputs = set(SUPPORT_INPUT_PATHS) | {ROOT / 'data/criterion.csv'}
    for directory in ['data/v1.0', 'data/criterion']:
        inputs.update(p for p in (ROOT / directory).iterdir() if p.is_file())
    for directory in ['data/lsa', 'data/embeddings', 'data/transformer']:
        inputs.add(ROOT / directory / 'metadata.json')
    code = set()
    for directory in ['experiments', 'eval', 'models', 'similarity', 'tools']:
        code.update((ROOT / directory).glob('*.py'))
    code.update([ROOT / 'docs/recall_cv_design.md', ROOT / 'models/SPEC.md', ROOT / 'requirements.txt'])
    def hashes(paths):
        return {str(p.relative_to(ROOT)): sha256_file(p) for p in sorted(paths)}
    historical = ROOT / 'results/single_space_baselines/primary_common_metrics.csv'
    provenance = dict(
        command='.venv/bin/python -m experiments.human_recall',
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        python=sys.version, platform=platform.platform(),
        packages={p: importlib.metadata.version(p) for p in ['numpy', 'scipy', 'pandas', 'pytest']},
        dependency_source='requirements.txt', input_hashes=hashes(inputs), code_hashes=hashes(code),
        qc_only_hashes=hashes([historical]) if historical.exists() else {},
        seed=SEED, bootstrap_n=BOOTSTRAP_N, confidence_level=CONFIDENCE_LEVEL,
        primary_metric='pooled_oof_rmse', folds='leave-one-list-out',
        supported_lists=scores.index.tolist(),
        excluded_lists=support.loc[~support.included, 'list'].tolist(),
        output_hashes={p.name: sha256_file(p) for p in sorted(output.iterdir())
                       if p.name in {f'{name}.csv' for name in tables} | {'README.md'}})
    (output / 'provenance.json').write_text(json.dumps(provenance, indent=2, sort_keys=True) + '\n')
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'results/recall_cv')
    print(run(parser.parse_args().output_dir).to_string(index=False))
