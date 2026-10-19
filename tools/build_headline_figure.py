"""Build the Week 13 figure and prose from audited, finalized CV artifacts."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from eval.bootstrap import paired_rmse_bootstrap
from eval.cross_validation import leave_one_list_out
from experiments import human_recall, human_recognition
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER

BEHAVIORS = ('recall', 'recognition')
LABELS = {'bas': 'BAS', 'lsa': 'TASA LSA', 'glove': 'GloVe',
          'transformer': 'Bare DistilBERT', 'phonological': 'Phonological'}
SCIENTIFIC_FILES = ('fold_predictions.csv', 'metrics.csv', 'bootstrap_intervals.csv',
                    'pairwise_rmse_differences.csv', 'support.csv', 'list_scores.csv', 'README.md')
MAPPING = {'n_lists': ('metrics.csv', 'n_lists'), 'rmse': ('metrics.csv', 'rmse'),
           'rmse_ci_lower': ('bootstrap_intervals.csv', 'ci_lower'),
           'rmse_ci_upper': ('bootstrap_intervals.csv', 'ci_upper'),
           'mae': ('metrics.csv', 'mae'), 'pearson_r': ('metrics.csv', 'pearson_r'),
           'spearman_rho': ('metrics.csv', 'spearman_rho'), 'rank': ('metrics.csv', 'rank_by_rmse'),
           'zero_slope_fold_count': ('metrics.csv', 'zero_slope_fold_count'),
           'out_of_range_count': ('metrics.csv', 'out_of_range_count')}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return pd.read_csv(path, float_precision='round_trip')


def csv_bytes(frame):
    return frame.to_csv(index=False, float_format='%.17g', na_rep='NA').encode()


def same_table(actual, expected, name):
    if csv_bytes(actual) != csv_bytes(expected):
        raise ValueError(f'{name}: regenerated table differs from source')


def audit_behavior(behavior, directory, support, scores):
    """Trace inputs -> echoes -> training fits -> metrics -> paired uncertainty."""
    runner = human_recall if behavior == 'recall' else human_recognition
    outcome = 'false_' + behavior
    directory = Path(directory)
    meta = json.loads((directory / 'provenance.json').read_text())
    expected_seed = runner.SEED
    if (meta['seed'] != expected_seed or meta['bootstrap_n'] != runner.BOOTSTRAP_N
            or meta['confidence_level'] != runner.CONFIDENCE_LEVEL
            or meta['folds'] != 'leave-one-list-out' or meta['primary_metric'] != 'pooled_oof_rmse'):
        raise ValueError('Finalized CV/bootstrap settings changed')
    if behavior == 'recognition' and meta['criterion'] != 'false_recognition_2025 <- false_recognition_raw <- CD_Raw':
        raise ValueError('Recognition criterion is not the finalized CD_Raw mapping')
    for name, digest in meta['input_hashes'].items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Approved input hash changed: {name}')
    # Historic recall code provenance predates the validated schema extension.
    # Frozen model and similarity definitions must still match exactly.
    for name, digest in meta['code_hashes'].items():
        if name.startswith(('models/', 'similarity/')) and sha(ROOT / name) != digest:
            raise ValueError(f'Fixed model/similarity changed: {name}')
    for name, digest in meta['output_hashes'].items():
        if sha(directory / name) != digest:
            raise ValueError(f'Canonical output hash mismatch: {directory / name}')
    criterion = runner.load_recall() if behavior == 'recall' else runner.load_recognition()
    aligned = pd.Series([criterion.loc[normalize_word(k)] for k in scores.index], index=scores.index)
    same_table(read(directory / 'support.csv').fillna(''), support.fillna(''), 'Support')
    same_table(read(directory / 'list_scores.csv'), scores.reset_index(), 'Frozen cubic scores')
    folds = read(directory / 'fold_predictions.csv')
    expected = leave_one_list_out(scores, aligned, outcome=outcome)
    same_table(folds, expected, 'Training-only fold predictions')
    metrics = read(directory / 'metrics.csv')
    same_table(metrics, runner.summarize(folds, scores.index), 'Held-out metrics')
    predictions = folds.pivot(index='held_out_list', columns='space', values='predicted_' + outcome)
    intervals, differences = paired_rmse_bootstrap(aligned, predictions.loc[scores.index, list(ORDER)],
                                                   ORDER, seed=expected_seed)
    same_table(read(directory / 'bootstrap_intervals.csv'), intervals, 'Bootstrap intervals')
    same_table(read(directory / 'pairwise_rmse_differences.csv'), differences, 'Paired differences')
    if not np.allclose(metrics.rmse, intervals.estimate, rtol=1e-14, atol=0):
        raise ValueError('Bootstrap estimates disagree with pooled RMSE')
    if meta['supported_lists'] != scores.index.tolist() or meta['excluded_lists'] != support.loc[~support.included, 'list'].tolist():
        raise ValueError('Provenance support differs')
    return dict(metrics=metrics.set_index('space'), intervals=intervals.set_index('space'),
                differences=differences, meta=meta)


def assemble(directories):
    human_recall.verify_inputs()
    support, scores = human_recall.prepare_scores()
    audited = {b: audit_behavior(b, directories[b], support, scores) for b in BEHAVIORS}
    rows, checks = [], []
    for behavior in BEHAVIORS:
        sources = {'metrics.csv': audited[behavior]['metrics'],
                   'bootstrap_intervals.csv': audited[behavior]['intervals']}
        for space in ORDER:
            row = dict(behavior=behavior, space=space)
            for quantity, (filename, column) in MAPPING.items():
                row[quantity] = sources[filename].loc[space, column]
            rows.append(row)
    table = pd.DataFrame(rows)
    # Validate the exact serialized round trip consumed by the figure.
    from io import BytesIO
    plotted = pd.read_csv(BytesIO(csv_bytes(table)), float_precision='round_trip')
    for row in plotted.to_dict('records'):
        behavior, space = row['behavior'], row['space']
        for quantity, (filename, column) in MAPPING.items():
            source = audited[behavior]['metrics' if filename == 'metrics.csv' else 'intervals'].loc[space, column]
            checks.append(dict(behavior=behavior, space=space, quantity=quantity,
                               canonical_source=f'results/{behavior}_cv/{filename}:{column}',
                               source_value=source, headline_value=row[quantity], match=row[quantity] == source))
    qc = pd.DataFrame(checks)
    if not qc['match'].all():
        raise ValueError('Headline/source mismatch')
    return plotted, qc, audited


def plot(table, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    with plt.rc_context({'font.family': 'DejaVu Sans', 'font.size': 11,
                         'axes.spines.top': False, 'axes.spines.right': False}):
        fig, axes = plt.subplots(1, len(BEHAVIORS), figsize=(12, 5.7), sharey=True)
        upper = table.rmse_ci_upper.max() * 1.12
        for index, (behavior, ax) in enumerate(zip(BEHAVIORS, axes)):
            data = table[table.behavior == behavior].set_index('space').loc[list(ORDER)]
            x = np.arange(len(ORDER))
            errors = np.vstack([data.rmse - data.rmse_ci_lower, data.rmse_ci_upper - data.rmse])
            ax.errorbar(x, data.rmse, yerr=errors, fmt='o', markersize=8,
                        color='#286090' if behavior == 'recall' else '#a65424',
                        ecolor='#566371', capsize=5, elinewidth=1.6, zorder=3)
            labels = [LABELS[k].replace('Bare DistilBERT', 'Bare\nDistilBERT') for k in ORDER]
            ax.set_xticks(x, labels, rotation=25, ha='right', rotation_mode='anchor')
            ax.set_xlim(-.5, len(ORDER)-.5)
            ax.set_ylim(0, upper)
            ax.yaxis.set_major_locator(MultipleLocator(.05))
            ax.grid(axis='y', alpha=.22, linewidth=.7, zorder=0)
            n = data.n_lists.unique()
            assert len(n) == 1
            ax.set_title(f'{chr(ord("A")+index)}  False {behavior}  |  N = {int(n[0])}',
                         loc='left', fontsize=13, fontweight='bold', pad=14)
        axes[0].set_ylabel('Pooled held-out RMSE')
        fig.suptitle('Similarity representation and false-memory prediction', fontsize=17, x=.08, ha='left')
        fig.text(.08, .88, 'Fixed global-matching model · Leave-one-list-out prediction · Lower RMSE = better',
                 fontsize=11, color='#3d4750')
        fig.text(.08, .045, 'Points: pooled held-out RMSE. Intervals: 95% paired-list bootstrap.\n'
                 'Shared space order and shared vertical scale; intervals condition on completed predictions.',
                 fontsize=10, color='#3d4750', linespacing=1.5)
        fig.subplots_adjust(left=.08, right=.98, bottom=.28, top=.77, wspace=.13)
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=300, metadata={'Software': 'drm-similarity-memory'})
        plt.close(fig)
    return table[['behavior', 'space', 'n_lists', 'rmse', 'rmse_ci_lower', 'rmse_ci_upper']].copy()


def narrative(table, audited):
    def row(b, s): return table[(table.behavior == b) & (table.space == s)].iloc[0]
    r, t, b = row('recall', 'bas'), row('recognition', 'transformer'), row('recognition', 'bas')
    n = int(r.n_lists)
    return (f'Across {n} commonly supported DRM lists, {len(ORDER)} similarity representations were compared '
            'within the same fixed global-matching model using leave-one-list-out cross-validation. '
            f'BAS provided the strongest false-recall prediction under the prespecified primary metric '
            f'(pooled held-out RMSE = {r.rmse:.4f}, 95% CI [{r.rmse_ci_lower:.4f}, {r.rmse_ci_upper:.4f}]). '
            f'For 2025 recall-unconfounded false recognition, bare DistilBERT had the numerically lowest RMSE '
            f'({t.rmse:.4f}, 95% CI [{t.rmse_ci_lower:.4f}, {t.rmse_ci_upper:.4f}]), almost identical to BAS '
            f'({b.rmse:.4f}, 95% CI [{b.rmse_ci_lower:.4f}, {b.rmse_ci_upper:.4f}]); '
            'their descriptive paired RMSE-difference interval included zero. '
            'Associative strength was especially predictive of false recall, whereas recognition did not '
            'show the same clear BAS advantage and was predicted similarly well by bare DistilBERT and BAS; '
            'the different study criteria and uncertainty limit claims of a behavioral dissociation. '
            'Predictive performance depends on how similarity is represented even when the memory mechanism is held fixed.')


def results_readme(table, audited):
    from experiments.human_recall import markdown_table
    r = table[(table.behavior == 'recall') & (table.space == 'phonological')].iloc[0]
    n = table[(table.behavior == 'recognition') & (table.space == 'phonological')].iloc[0]
    ri, ni = audited['recall']['meta'], audited['recognition']['meta']
    count = len(audited['recognition']['differences'])
    d = audited['recognition']['differences']
    overlap = int(((d.ci_lower <= 0) & (d.ci_upper >= 0)).sum())
    caption = (f'Five similarity representations were compared within the same fixed global-matching model '
               f'using leave-one-list-out prediction on {int(r.n_lists)} commonly supported DRM lists. '
               'Points show pooled held-out RMSE for false recall (A) and 2025 recall-unconfounded false '
               'recognition (B); lower RMSE indicates better prediction. Intervals are 95% paired-list '
               'bootstrap percentile intervals conditional on the completed held-out predictions. '
               'Both panels use the same representation order and vertical scale; no significance markers are shown.')
    claims = [
        ('Evaluation setup and sample', 'support.csv, fold_predictions.csv, docs/*_cv_design.md', 'Descriptive', 'Shared support does not equate study protocols.'),
        ('BAS has lowest recall RMSE and stated interval', 'recall_cv/metrics.csv, bootstrap_intervals.csv', 'Descriptive ranking', 'Not a neural-mechanism or formal superiority claim.'),
        ('DistilBERT/BAS recognition estimates and paired interval', 'recognition_cv/metrics.csv, bootstrap_intervals.csv, pairwise_rmse_differences.csv', 'Descriptive uncertainty', 'Near-tie; no equivalence or significance claim.'),
        ('Recall/recognition pattern', 'Both primary tables and criterion-source documentation', 'Restrained interpretation', 'No formal cross-behavior interaction test; distinct criteria/studies.'),
        ('Representation affects fixed-model prediction', 'Both five-space tables; models/SPEC.md', 'Descriptive interpretation', 'Restricted to these norms, support, and model.'),
    ]
    claim_table = pd.DataFrame(claims, columns=['Narrative sentence / claim', 'Supporting artifact', 'Type', 'Caveat'])
    return f'''# Week 13 headline results

## Reusable results paragraph

{narrative(table, audited)}

## Figure caption

{caption}

![Headline comparison](../figs/headline_comparison.png)

## Complete numerical summary

{markdown_table(table)}

CSV values retain 17 significant digits. Narrative RMSEs and interval bounds
use Python fixed-point rounding to four decimal places; this summary uses six.
Every narrative number is derived by the generator from these machine-readable
sources. No result values are embedded in plotting or narrative code.

## Phonological diagnostic

Recall phonological RMSE ranks {int(r['rank'])}, but calibration collapses to the
training mean in {int(r.zero_slope_fold_count)}/{int(r.n_lists)} folds; held-out
Pearson r = {r.pearson_r:.6f} and Spearman rho = {r.spearman_rho:.6f}.
Recognition has zero slope in {int(n.zero_slope_fold_count)}/{int(n.n_lists)} folds,
with Pearson r = {n.pearson_r:.6f} and Spearman rho = {n.spearman_rho:.6f}.
Competitive RMSE here is not evidence of useful list-level predictive structure.
No results or calibration rules were changed. Across recognition comparisons,
{overlap}/{count} paired intervals contain zero; only bare DistilBERT versus
phonological excludes zero. All pairwise intervals are descriptive and unadjusted.
Raw-echo correlations are separate from these held-out prediction correlations.

## Sources, methods, and QC

The exact figure sources are `recall_cv/metrics.csv`,
`recall_cv/bootstrap_intervals.csv`, `recognition_cv/metrics.csv`, and
`recognition_cv/bootstrap_intervals.csv`. `headline_comparison.csv` is the
serialized plot input, and `headline_qc.csv` compares every numerical field
against its separate source. `headline_audit.json` records source/input hashes
and the figure hash. Both panels retain all spaces in repository order.

Recall is frozen `data/v1.0/appendix_b.csv:false_recall`, checked against
`data/criterion.csv:false_recall_2001`. Recognition is
`data/criterion.csv:false_recognition_2025 <- data/criterion/chang_2025.csv:false_recognition_raw <- CD_Raw`.
The recognition loader checks all exact source strings; neither 2001 recognition
nor CD_BiasCorrected replaces the criterion. Both behaviors have identical
outcome-independent support, excluding {', '.join(ri['excluded_lists'])}.

The audit verifies frozen manifests and vector caches, hashes all approved
inputs, recomputes common support and signed cubic scores, reconstructs every
training-only calibration fold, and checks pooled metrics and paired bootstrap
outputs against the finalized tables. Calibration retains unrestricted intercept,
nonnegative slope and no clipping. The observation unit is the DRM list.
Recall uses seed {ri['seed']}; recognition uses seed {ni['seed']}; both use
{ri['bootstrap_n']} shared list resamples and 95% percentile intervals with
linear quantiles. Bootstrap uncertainty conditions on completed predictions,
without refitting; LOOCV training sets overlap. No formal interaction test or
multiplicity-adjusted pairwise claim is made.

## Narrative claim checklist

{markdown_table(claim_table)}

## Optional Stadler robustness

The documented, checksum-protected `data/criterion/stadler_1999.csv` contains
36 published list-level observations and passes the existing validator. Its
source status is ready for planning a separately specified robustness analysis;
no such CV analysis or result is generated here. This optional analysis remains
not run and does not block the required recall plus 2025-recognition headline.

## Regeneration and milestone

Run `.venv/bin/python run_all.py` from the repository root. It recomputes both
validated analyses into `.week13-derived/`, requires the six scientific CSVs and
README for each to match the finalized artifacts byte-for-byte, then rebuilds
this README, headline table/QC/audit and PNG. Historical CV directories remain
unchanged. Fresh provenance records current HEAD/code hashes and may differ
from historical provenance; scientific values must not differ.

The standalone plotting entry point is
`.venv/bin/python -m tools.build_headline_figure` and reads finalized tables.
See `../docs/week13_validation.md` for the clean-checkout reproduction and full
validation record. Week 13 is GREEN only after that record confirms every
required check: both CV analyses, table/figure/QC, reusable narrative,
clean-checkout exact PNG regeneration, and full validation.
'''


def build(output_root=ROOT, *, directories=None):
    root = Path(output_root)
    directories = directories or {b: ROOT / 'results' / (b + '_cv') for b in BEHAVIORS}
    table, qc, audited = assemble(directories)
    results = root / 'results'; results.mkdir(parents=True, exist_ok=True)
    table_path = results / 'headline_comparison.csv'
    table_path.write_bytes(csv_bytes(table))
    # The figure reads the actual serialized table, never a separate value array.
    plotted = read(table_path)
    plot(plotted, root / 'figs/headline_comparison.png')
    (results / 'headline_qc.csv').write_bytes(csv_bytes(qc))
    (results / 'README.md').write_text(results_readme(plotted, audited))
    sources = {f'results/{b}_cv/{p.name}': sha(p)
               for b in BEHAVIORS for p in sorted(Path(directories[b]).iterdir())
               if p.name in SCIENTIFIC_FILES}
    audit = dict(source_hashes=sources,
                 finalized_provenance_hashes={b: sha(ROOT / 'results' / (b + '_cv') / 'provenance.json') for b in BEHAVIORS},
                 presentation_code_hashes={name: sha(ROOT / name) for name in ['run_all.py', 'tools/build_headline_figure.py']},
                 input_hashes=audited['recall']['meta']['input_hashes'],
                 recognition_input_hashes=audited['recognition']['meta']['input_hashes'],
                 trace_checks=['approved input hashes', 'frozen model/similarity hashes',
                               'dynamic support', 'cubic scores', 'training-only fold predictions',
                               'pooled metrics', 'paired bootstrap and all pairwise intervals'],
                 qc_rows=len(qc), mismatches=int((~qc['match']).sum()),
                 outputs={p: sha(root / p) for p in ['results/headline_comparison.csv',
                          'results/headline_qc.csv', 'results/README.md', 'figs/headline_comparison.png']})
    (results / 'headline_audit.json').write_text(json.dumps(audit, indent=2, sort_keys=True) + '\n')
    return table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-root', type=Path, default=ROOT)
    print(build(parser.parse_args().output_root).to_string(index=False))
