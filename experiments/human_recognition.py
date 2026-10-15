"""Prespecified five-space LOOCV for Chang 2025 CD_Raw recognition."""
import argparse
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from eval.bootstrap import paired_rmse_bootstrap, BOOTSTRAP_N, CONFIDENCE_LEVEL
from eval.cross_validation import leave_one_list_out, validate_predictions
from experiments.human_recall import prepare_scores, verify_inputs, summarize as summarize_shared, markdown_table
from models.support import SUPPORT_INPUT_PATHS
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER
from tools.verify_checksums import sha256_file

SEED = 12001  # Prespecified in docs/recognition_cv_design.md.
OUTCOME = 'false_recognition'


def load_recognition():
    """Verify exact published text before converting the approved rate to floats."""
    original = pd.read_csv(ROOT / 'data/criterion/chang_2025.csv', dtype=str,
                           keep_default_na=False,
                           usecols=['critical_item', 'false_recognition_raw'])
    joined = pd.read_csv(ROOT / 'data/criterion.csv', dtype=str,
                         keep_default_na=False,
                         usecols=['list', 'false_recognition_2025'])
    original['critical_item'] = original.critical_item.map(normalize_word)
    joined['list'] = joined['list'].map(normalize_word)
    a = original.set_index('critical_item').false_recognition_raw.sort_index()
    b = joined.set_index('list').false_recognition_2025.sort_index()
    if (len(a) != 55 or len(b) != 55 or not a.index.is_unique or not b.index.is_unique
            or not a.index.equals(b.index) or not np.array_equal(a.to_numpy(), b.to_numpy())):
        raise ValueError('Joined recognition must exactly equal Chang CD_Raw source text')
    values = pd.to_numeric(b, errors='raise').astype(float)
    if not np.isfinite(values).all() or not values.between(0, 1).all():
        raise ValueError('Recognition rates must be finite and within [0,1]')
    return values


def summarize(folds, lists):
    validate_predictions(folds, lists, ORDER, outcome=OUTCOME)
    # Pure schema adapter to Week 11 metrics; no recall outcomes are read.
    return summarize_shared(folds.rename(columns={
        'observed_false_recognition': 'observed_false_recall',
        'predicted_false_recognition': 'predicted_false_recall',
    }), lists)


def results_note(metrics, intervals, differences, support):
    included = support.loc[support.included, 'list'].tolist()
    excluded = support.loc[~support.included, 'list'].tolist()
    table = metrics.merge(intervals[['space', 'ci_lower', 'ci_upper']], on='space')
    cols = ['space', 'n_lists', 'rmse', 'mae', 'pearson_r', 'spearman_rho',
            'ci_lower', 'ci_upper', 'rank_by_rmse', 'out_of_range_count',
            'zero_slope_fold_count']
    best = metrics.loc[metrics.rmse.idxmin(), 'space']
    unresolved = '; '.join(f'{r.space_a} vs {r.space_b}' for r in differences.itertuples()
                           if r.ci_lower <= 0 <= r.ci_upper)
    diagnostics = '; '.join(
        f'{r.space}: {r.zero_slope_fold_count} zero-slope folds, {r.out_of_range_count} out-of-range predictions'
        for r in metrics.itertuples())
    negative = metrics.loc[(metrics.pearson_r < 0) | (metrics.spearman_rho < 0), 'space'].tolist()
    return f'''# Five-Space 2025 False-Recognition Cross-Validation

## Prespecified design and criterion

See ../../docs/recognition_cv_design.md. Primary criterion:
data/criterion.csv:false_recognition_2025 <-
data/criterion/chang_2025.csv:false_recognition_raw <- Chang workbook CD_Raw.
All 55 unique keys and exact source strings are verified before float conversion.
No false-recall values, 2001 recognition values, or CD_BiasCorrected values are
loaded for this analysis. Appendix B contributes list identity only to support.
Known cross-study stimulus spelling discrepancies remain documented in
../../docs/criterion_table.md; the criterion is a published list-level rate.

Common support is {len(included)} lists, excluding {', '.join(excluded)}.
Reuse the Week 11 outcome-independent support, sorted shared LOOCV, and fixed
15-term signed cubic echo. Each fold trains on {len(included)-1} lists and predicts one.
Training-only calibration y_hat=a+bE has a free intercept and nonnegative slope;
negative unconstrained slope or constant training echo gives the training mean.
No clipping, tuning, dropped folds, or outcome-dependent exclusions.

Primary metric: pooled held-out RMSE (lower is better). Secondary MAE and
Pearson r/Spearman rho use held-out predictions. Separate raw_echo columns
are descriptive intensity correlations and do not control ranking.
Paired list bootstrap: {BOOTSTRAP_N} shared resamples, seed {SEED}, NumPy PCG64,
{CONFIDENCE_LEVEL:.0%} percentile intervals with linear quantiles; no refitting.
CSV floats retain 17 significant digits; displayed values round to six decimals.

## Results

{markdown_table(table[cols])}

## Pairwise uncertainty

Difference is RMSE(a)-RMSE(b); negative favors a. All ten comparisons are
reported. These intervals are descriptive and not multiplicity-adjusted.

{markdown_table(differences[['space_a', 'space_b', 'rmse_difference', 'ci_lower', 'ci_upper']])}

## Interpretation and diagnostics

Under the fixed global-matching model, {best} produced the lowest held-out RMSE.
Rank is a point-estimate summary, not evidence for a neural representation.
Read close performance using the paired intervals above; intervals containing
zero do not establish a directional difference, and marginal interval overlap
alone is not a comparison test. No formal superiority claim is made.
Paired intervals containing zero: {unresolved or "none"}.

Calibration diagnostics: {diagnostics}.
Spaces with negative held-out Pearson or Spearman correlations: {', '.join(negative) or 'none'}.
Zero-slope folds predict the training recognition mean. In LOOCV, a mean-only
predictor can have strongly negative prediction correlations because leaving
out a high outcome lowers the training mean. Near-mean RMSE therefore does
not imply useful representation structure. Undefined correlations are marked.

## Limitations

These are {len(included)} published list-level observations, not participant-level
predictions. Representations may be correlated. Bootstrap intervals condition
on completed predictions and omit refitting uncertainty; LOOCV training sets
overlap. Different study contexts and criterion construction limit direct
recall-versus-recognition interpretation. No historical 2001 baseline is used.

## Reproduction and outputs

Run `.venv/bin/python -m experiments.human_recognition`; use `--output-dir PATH`
for a clean independent directory. No saved predictions or stale outputs are read.
fold_predictions.csv contains coefficients, training counts and flags;
metrics.csv contains errors, prediction/raw-echo correlations and ranks;
bootstrap_intervals.csv and pairwise_rmse_differences.csv contain uncertainty;
support.csv records all 55 lists and exclusions; list_scores.csv contains echoes;
provenance.json records inputs, code, outputs and environment. See
reproducibility.md for the independent-run comparison.

Exact supported lists: {', '.join(included)}.
'''


def run(output=ROOT / 'results/recognition_cv'):
    output = Path(output).resolve()
    if output == ROOT / 'data' or (ROOT / 'data') in output.parents:
        raise ValueError('Cannot write outputs into scientific inputs')
    for protected in ['results/recall_cv', 'results/single_space_baselines', 'results/bas_echo']:
        path = ROOT / protected
        if output == path or path in output.parents:
            raise ValueError('Cannot overwrite historical results')
    verify_inputs()
    recognition = load_recognition()
    support, scores = prepare_scores()
    aligned = pd.Series([recognition.loc[normalize_word(name)] for name in scores.index],
                        index=scores.index)
    folds = leave_one_list_out(scores, aligned, outcome=OUTCOME)
    metrics = summarize(folds, scores.index)
    predictions = folds.pivot(index='held_out_list', columns='space',
                              values='predicted_false_recognition').loc[scores.index, list(ORDER)]
    intervals, differences = paired_rmse_bootstrap(aligned, predictions, ORDER, seed=SEED)
    if not np.allclose(metrics.rmse, intervals.estimate, rtol=1e-14, atol=0):
        raise ValueError('Bootstrap point estimates disagree with pooled RMSE')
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
    code.update([ROOT / 'docs/recognition_cv_design.md', ROOT / 'docs/recall_cv_design.md',
                 ROOT / 'models/SPEC.md', ROOT / 'requirements.txt'])
    def hashes(paths):
        return {str(p.relative_to(ROOT)): sha256_file(p) for p in sorted(paths)}
    provenance = dict(
        command='.venv/bin/python -m experiments.human_recognition',
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        python=sys.version, platform=platform.platform(),
        packages={p: importlib.metadata.version(p) for p in ['numpy', 'scipy', 'pandas', 'pytest']},
        dependency_source='requirements.txt', input_hashes=hashes(inputs), code_hashes=hashes(code),
        criterion='false_recognition_2025 <- false_recognition_raw <- CD_Raw',
        criterion_read_columns={'data/criterion.csv': ['list', 'false_recognition_2025'],
                                'data/criterion/chang_2025.csv': ['critical_item', 'false_recognition_raw']},
        seed=SEED, bootstrap_n=BOOTSTRAP_N, confidence_level=CONFIDENCE_LEVEL,
        primary_metric='pooled_oof_rmse', folds='leave-one-list-out',
        supported_lists=scores.index.tolist(),
        excluded_lists=support.loc[~support.included, 'list'].tolist(),
        output_hashes={name: sha256_file(output / name)
                       for name in sorted([f'{key}.csv' for key in tables] + ['README.md'])})
    (output / 'provenance.json').write_text(json.dumps(provenance, indent=2, sort_keys=True) + '\n')
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'results/recognition_cv')
    print(run(parser.parse_args().output_dir).to_string(index=False))
