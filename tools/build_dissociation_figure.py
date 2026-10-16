"""Synthesize finalized recall/recognition results; never fit or alter analyses."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from eval.bootstrap import paired_rmse_bootstrap
from experiments import human_recall, human_recognition
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER

BEHAVIORS = ('recall', 'recognition')
LABELS = {'bas': 'BAS', 'lsa': 'TASA LSA', 'glove': 'GloVe',
          'transformer': 'Bare DistilBERT', 'phonological': 'Phonological'}
CATEGORY = 'suggestive / partial dissociation'


def read(path):
    return pd.read_csv(path, float_precision='round_trip')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_sources(results_root=ROOT / 'results'):
    """Verify source hashes, criterion, support, saved metrics and uncertainty."""
    results_root = Path(results_root)
    human_recall.verify_inputs()
    rows, audits = [], {}
    shared_lists = None
    for behavior in BEHAVIORS:
        runner = human_recall if behavior == 'recall' else human_recognition
        directory = results_root / (behavior + '_cv')
        meta = json.loads((directory / 'provenance.json').read_text())
        if (meta['seed'] != runner.SEED or meta['bootstrap_n'] != runner.BOOTSTRAP_N
                or meta['confidence_level'] != runner.CONFIDENCE_LEVEL
                or meta['primary_metric'] != 'pooled_oof_rmse' or meta['folds'] != 'leave-one-list-out'):
            raise ValueError('Finalized settings changed')
        if behavior == 'recognition' and meta['criterion'] != 'false_recognition_2025 <- false_recognition_raw <- CD_Raw':
            raise ValueError('Recognition criterion must remain CD_Raw')
        for name, digest in meta['input_hashes'].items():
            if sha(ROOT / name) != digest:
                raise ValueError(f'Approved input changed: {name}')
        for name, digest in meta['output_hashes'].items():
            if sha(directory / name) != digest:
                raise ValueError(f'Canonical result changed: {name}')
        support = read(directory / 'support.csv')
        lists = support.loc[support.included, 'list'].tolist()
        if shared_lists is not None and lists != shared_lists:
            raise ValueError('Recall and recognition support differ')
        shared_lists = lists
        if lists != meta['supported_lists'] or support.loc[~support.included, 'list'].tolist() != meta['excluded_lists']:
            raise ValueError('Provenance support differs')
        folds = read(directory / 'fold_predictions.csv')
        criterion = runner.load_recall() if behavior == 'recall' else runner.load_recognition()
        observed_col, predicted_col = 'observed_false_' + behavior, 'predicted_false_' + behavior
        for space in ORDER:
            block = folds[folds.space == space].sort_values('held_out_list')
            expected_y = np.array([criterion.loc[normalize_word(k)] for k in lists])
            if not np.array_equal(block[observed_col].to_numpy(), expected_y):
                raise ValueError('Saved predictions use the wrong criterion')
        metrics = read(directory / 'metrics.csv')
        recalculated = runner.summarize(folds, lists)
        pd.testing.assert_frame_equal(metrics, recalculated, check_exact=True)
        intervals = read(directory / 'bootstrap_intervals.csv')
        differences = read(directory / 'pairwise_rmse_differences.csv')
        y = folds[folds.space == ORDER[0]].sort_values('held_out_list')[observed_col]
        predictions = folds.pivot(index='held_out_list', columns='space', values=predicted_col)
        ci, paired = paired_rmse_bootstrap(y, predictions.loc[lists, list(ORDER)], ORDER, seed=runner.SEED)
        pd.testing.assert_frame_equal(intervals, ci, check_exact=True)
        pd.testing.assert_frame_equal(differences, paired, check_exact=True)
        table = metrics.merge(intervals[['space', 'ci_lower', 'ci_upper']], on='space').set_index('space')
        if len(table) != len(ORDER) or set(table.index) != set(ORDER):
            raise ValueError('All five finalized spaces must be present exactly once')
        if not (table.n_lists == len(lists)).all():
            raise ValueError('Support counts disagree')
        for space in ORDER:
            rows.append(dict(behavior=behavior, space=space, **table.loc[space].to_dict()))
        audits[behavior] = dict(differences=differences, meta=meta,
                               source_hashes={p.name: sha(p) for p in sorted(directory.iterdir()) if p.is_file()})
    return pd.DataFrame(rows), audits


def plot(table, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    with plt.rc_context({'font.family': 'DejaVu Sans', 'font.size': 11,
                         'axes.spines.top': False, 'axes.spines.right': False}):
        fig, ax = plt.subplots(figsize=(11, 6.2))
        positions = np.arange(len(ORDER))
        for index, space in enumerate(ORDER):
            values = table[table.space == space].set_index('behavior').loc[list(BEHAVIORS)]
            ax.plot([index-.13, index+.13], values.rmse, color='#b8c0c6', linewidth=1.3, zorder=1)
        for behavior, offset, color, marker in [('recall', -.13, '#286090', 'o'),
                                                ('recognition', .13, '#a65424', 's')]:
            data = table[table.behavior == behavior].set_index('space').loc[list(ORDER)]
            ax.errorbar(positions+offset, data.rmse,
                        yerr=np.vstack([data.rmse-data.ci_lower, data.ci_upper-data.rmse]),
                        fmt=marker, color=color, ecolor=color, markersize=8, elinewidth=1.5,
                        capsize=5, label='False ' + behavior, zorder=3)
        ax.set_xticks(positions, [LABELS[s].replace('Bare DistilBERT', 'Bare\nDistilBERT') for s in ORDER])
        ax.set_xlim(-.55, len(ORDER)-.45)
        ax.set_ylim(0, table.ci_upper.max()*1.20)
        ax.yaxis.set_major_locator(MultipleLocator(.05))
        ax.set_ylabel('Pooled held-out RMSE')
        ax.grid(axis='y', alpha=.20, linewidth=.7)
        ax.legend(loc='upper right', frameon=False)
        n = int(table.n_lists.iloc[0])
        fig.suptitle('Recall and recognition under a fixed memory model', fontsize=17, x=.09, ha='left')
        fig.text(.09, .88, f'{n} common DRM lists · LOOCV · Lower RMSE = better · 95% paired-bootstrap intervals',
                 fontsize=11, color='#3d4750')
        ph = table[table.space == 'phonological'].set_index('behavior')
        fig.text(.09, .065, 'Different study criteria: connecting lines are descriptive, not an interaction test.\n'
                 f'Phonological training-mean fallback: {int(ph.loc["recall", "zero_slope_fold_count"])}/{n} recall folds; '
                 f'{int(ph.loc["recognition", "zero_slope_fold_count"])}/{n} recognition folds.',
                 fontsize=10, color='#3d4750', linespacing=1.6)
        fig.subplots_adjust(left=.09, right=.97, top=.80, bottom=.23)
        output = Path(output); output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output, dpi=300, metadata={'Software': 'drm-similarity-memory'})
        plt.close(fig)
    return table[['behavior', 'space', 'n_lists', 'rmse', 'ci_lower', 'ci_upper']].copy()


def memo(table, audits):
    def row(behavior, space):
        return table[(table.behavior == behavior) & (table.space == space)].iloc[0]
    def estimate(r):
        return f'{r.rmse:.6f} (95% CI [{r.ci_lower:.6f}, {r.ci_upper:.6f}])'
    r, d, b = row('recall', 'bas'), row('recognition', 'transformer'), row('recognition', 'bas')
    pr, pn = row('recall', 'phonological'), row('recognition', 'phonological')
    recdiff = audits['recognition']['differences']
    bas_bert = recdiff[(recdiff.space_a == 'bas') & (recdiff.space_b == 'transformer')].iloc[0]
    contains_zero = int(((recdiff.ci_lower <= 0) & (recdiff.ci_upper >= 0)).sum())
    recall_bas = audits['recall']['differences'].query('space_a == "bas"')
    recall_advantages = int((recall_bas.ci_upper < 0).sum())
    summary = table[['behavior','space','n_lists','rmse','ci_lower','ci_upper','mae','pearson_r','spearman_rho','rank_by_rmse']].copy()
    from experiments.human_recall import markdown_table
    return f'''# Recall vs Recognition Comparison

Decision memo for the December meeting. This is synthesis and presentation of
finalized results, not a new analysis or a record of an already-made decision.

## 1. Question

Does the best-performing similarity representation differ between false recall
and recall-unconfounded false recognition when the global-matching memory
mechanism is held fixed? Primary comparison: pooled held-out RMSE, lower is
better, using shared leave-one-list-out prediction on {int(r.n_lists)} DRM lists.

## 2. Core result

BAS had the lowest recall RMSE: **{estimate(r)}**. Bare DistilBERT had the
numerically lowest 2025 recognition RMSE: **{estimate(d)}**, almost identical
to BAS: **{estimate(b)}**. The stored recognition comparison is BAS minus
bare DistilBERT: RMSE difference {bas_bert.rmse_difference:.6f}, 95% interval
[{bas_bert.ci_lower:.6f}, {bas_bert.ci_upper:.6f}], which includes zero.
Reversing that subtraction does not change the inclusion of zero. The data do
not justify a strong claim that DistilBERT clearly beats BAS on recognition.

{markdown_table(summary)}

Rows retain repository space order in each behavior. Display values round to
six decimals; the source CSVs retain full precision. Correlations above refer
to held-out predictions, not raw echo intensity. N and exclusion identities
are shared: {', '.join(audits['recall']['meta']['excluded_lists'])} are excluded.

## 3. Interpretive standard and supported category

- **Strong dissociation:** persuasive evidence that different representations
  lead the two behaviors, including support for the alternative recognition
  winner and suitable cross-behavior uncertainty logic.
- **Suggestive / partial dissociation:** BAS has a clearer recall advantage,
  while recognition is compatible with very similar BAS and bare-DistilBERT fit.
- **No dissociation:** the same representation clearly dominates both behaviors.

**Best-supported description: {CATEGORY}.** BAS has the lowest recall
point estimate; all {recall_advantages} stored BAS-minus-other recall intervals
lie below zero, but these are conditional, descriptive and unadjusted. In
recognition, {contains_zero}/{len(recdiff)} paired intervals include zero;
only bare DistilBERT versus phonological excludes zero. BAS and DistilBERT
therefore cannot be separated persuasively for recognition using these results.
There is no formal representation-by-behavior interaction test here. Different
point-estimate winners alone do not establish a statistical dissociation, and
an interval containing zero does not establish equivalence either. A robust
cross-behavior conclusion would require a separately justified comparison
that respects the different norms and their uncertainty; none is run here.

## 4. Important caveats

Recall uses Roediger 2001 `data/v1.0/appendix_b.csv:false_recall`, checked
against `data/criterion.csv:false_recall_2001`. Recognition uses
`false_recognition_2025 <- false_recognition_raw <- CD_Raw`, from the joined
criterion and Chang 2025 source. It does not use 2001 recognition,
CD_BiasCorrected, or recall outcomes. These are different behavioral criteria,
collected in different study contexts; a lower absolute recognition RMSE does
not establish that recognition is easier or that a single model predicts
recognition more accurately in a directly comparable experimental setting.
The connectors in the figure show estimates, not within-participant changes.

The bootstrap conditions on saved held-out predictions without refitting;
LOOCV training sets overlap. Each behavior uses {audits['recall']['meta']['bootstrap_n']}
paired list resamples and 95% percentile intervals, with seed
{audits['recall']['meta']['seed']} for recall and {audits['recognition']['meta']['seed']}
for recognition. Pairwise intervals are descriptive and unadjusted; overlapping
marginal intervals are not themselves tests of differences.

Phonological recall RMSE ranks {int(pr.rank_by_rmse)}, but calibration predicts
the training mean in {int(pr.zero_slope_fold_count)}/{int(pr.n_lists)} folds,
with Pearson r={pr.pearson_r:.6f} and Spearman rho={pr.spearman_rho:.6f}.
Recognition has zero slope in {int(pn.zero_slope_fold_count)}/{int(pn.n_lists)}
folds, Pearson r={pn.pearson_r:.6f}, and Spearman rho={pn.spearman_rho:.6f}.
Under LOOCV a training-mean prediction moves inversely with the omitted outcome,
so competitive RMSE here is not useful list-level predictive structure or
meaningful inverse prediction. These results and calibration constraints are
retained unchanged. Predictive fit differences do not establish a neural
representation, brain mechanism, or causal explanation.

## 5. Recommended wording for poster, abstract, and paper

Across {int(r.n_lists)} commonly supported DRM lists, BAS provided the lowest
held-out RMSE for false recall under a fixed global-matching model. For 2025
recall-unconfounded false recognition, bare DistilBERT had the numerically
lowest RMSE, but BAS was almost identical and their descriptive paired
difference interval included zero. The pattern suggests that associative
strength has a clearer advantage for recall than for recognition, rather than
establishing different winning mechanisms for the two behaviors. Predictive
performance depends on how similarity is represented even when the memory
mechanism is held fixed.

## 6. December forks: documented options versus recommendations

No explicit dated December-fork list was found in the current repository.
The options below are reconstructed only from the explicit plan in
[`docs/project_plan.md`](../docs/project_plan.md), its referenced modules, the
completed audit records, and the user's optional Stadler roadmap. They are
meeting options, not previously agreed December commitments. No new scientific
fork is inferred from the ranking alone.

| Option and source | Question answered | Current motivation/status | Additional work required | Risks/limits | Meeting recommendation |
| --- | --- | --- | --- | --- | --- |
| Consolidate the confirmatory representation comparison; project plan, Primary question / Confirmatory representation comparison | How does representation affect fixed-model prediction across the two criteria? | Both finalized CV analyses exist; the present memo separates recall advantage from recognition near-tie. | Review the wording and figure; integrate the separately committed Week 13 presentation milestone through normal project review. | No interaction test; no clear recognition winner. | Foreground representation matters, with suggestive contrast as a secondary framing. |
| Optional Stadler robustness; user's roadmap and data/criterion/README.md | Does the qualitative pattern transfer to another published criterion set? | The documented, checksum-protected 36-list dataset is acquired; this robustness analysis has not been run. | Specify criterion, support, calibration/evaluation and uncertainty before inspecting robustness results. | Smaller, different norm set and support; not a participant-level replication. | Highest-priority optional analysis if time permits; keep separate from the finalized primary results. |
| Use completed list-level diagnostics; project-plan Outcomes and evaluation, notes/residuals.md, results/task_d/TASK_D.md | Where do predictions fail, and how do susceptibility ranking and candidate identification differ? | Saved-prediction residual and closed-set lure audits are already completed; results/item_level.csv contains list-level outcomes. | Discuss existing examples first; specify any additional diagnostic question before computing it. | Selected residuals are exploratory; closed-set lure identification is not unrestricted generation; BAS candidate scoring is unavailable. | Use completed audits as limitations and hypothesis generators, not new dissociation evidence; do not rerun completed work by default. |
| Representation mixtures/weights; project-plan Confirmatory/exploratory boundary and experiments/weighting_feasibility.py | Do combinations improve held-out performance beyond single spaces? | The plan explicitly reserves this exploratory scope; no weighting model is implemented. | Approve a nested training-only selection protocol, shared outer tests, baselines and fixed mechanism. | Overfitting and analysis-selection risk; small list sample; new scope. | Defer until a separate design and time budget are agreed. |
| Transformer/LLM behavioral experiment; same plan section and experiments/transformer_comparison.py | Does a model's generated false-memory behavior resemble human behavior? | Explicitly planned as exploratory, distinct from embedding geometry; no such experiment is implemented. | Specify prompts, samples, outcomes and evaluation independently. | Does not validate the current embedding-based recognition comparison; substantial additional scope. | Keep separate and defer for the present decision point. |
| Orthographic representation; project-plan Confirmatory representation comparison and similarity/orthographic.py | Does another similarity representation add explanatory coverage? | Orthographic similarity remains a planned sixth representation, outside the finalized five-space comparison. | Specify and validate a new representation and its coverage under a separately approved comparison. | Would create a new analysis; must not silently change the finalized support or headline. | Defer; preserve the existing five-space milestone. |

There is no documented fork requiring us to replace the primary RMSE with a
correlation metric, change calibration after the phonological fallback, or
rename closed-set identification as intrusion generation. Those are not
recommendations of this memo.

## 7. Recommendation for the joint decision meeting

Adopt the conservative near-tie interpretation for recognition and use
“representation matters under a fixed mechanism” as the main poster/abstract
message. Present the recall-versus-recognition contrast as suggestive, with
BAS's clearer recall advantage and the phonological diagnostic visible. Review
the completed residual and Task D audits as separate capabilities and caveats.
If there is capacity for one optional extension, agree a prospective Stadler
robustness protocol first; otherwise finish the existing presentation and
preserve the exploratory forks for later. This is a recommendation, not a
record that the team has selected a fork or completed optional work.

## 8. Open questions for the meeting

- Should the title foreground representation effects, with the suggestive
  recall/recognition contrast explained in the text rather than a strong
  dissociation claim?
- Is the descriptive near-tie framing sufficient for the poster and abstract,
  or does the team want a separately designed cross-behavior test before any
  stronger claim?
- Is there time for the optional Stadler analysis after a written protocol,
  and which criterion and support would that separate analysis use?
- Which already completed residual and closed-set examples best communicate
  limitations without conflating list susceptibility with lure identification?
- Should weighting, orthographic comparison and LLM behavioral work remain
  deferred until after the current presentation milestone?

## Sources, figure caption, and reproduction

![Recall versus recognition](../figs/recall_vs_recognition.png)

**Caption.** Five similarity spaces predict the two published criteria under
the same fixed global-matching model on {int(r.n_lists)} common lists. Points
show pooled held-out RMSE with 95% paired-bootstrap percentile intervals;
lower is better. Lines connect estimates descriptively, not an experimental
interaction test. All spaces and their original uncertainty are retained;
phonological calibration largely predicts the training mean.

The figure reads `results/recall_cv/metrics.csv` and `bootstrap_intervals.csv`,
and their counterparts in `results/recognition_cv/`. Interpretation also reads
both `pairwise_rmse_differences.csv` files; verification reads `support.csv`,
`fold_predictions.csv`, `provenance.json`, and the approved criterion sources.
It verifies input/output hashes, shared support, saved-outcome identity,
held-out metrics and paired-bootstrap calculations without fitting any model.

The current base checkout ({ROOT.name}) lacks Week 13's
`results/headline_comparison.csv`, `results/headline_qc.csv`, `results/README.md`,
`docs/week13_validation.md`, and `run_all.py`. Those artifacts were inspected
in Git at the existing Week 13 branch; they are not restored, regenerated,
merged, or modified by this task. The figure instead uses the explicitly allowed
finalized per-behavior sources, retaining the same values. No existing
recall/recognition outputs or scientific definitions are changed.

Run `.venv/bin/python -m tools.build_dissociation_figure` to regenerate both
artifacts. The PNG uses Agg, DejaVu Sans, fixed 300 dpi and static metadata for
deterministic rendering in the recorded dependency environment. This is a
presentation/decision-support output; no optional robustness, weighting, or
behavioral LLM experiment is performed.
'''


def build(output_root=ROOT, results_root=ROOT / 'results'):
    table, audits = load_sources(results_root)
    output_root = Path(output_root)
    figure = output_root / 'figs/recall_vs_recognition.png'
    plot(table, figure)
    note = output_root / 'results/dissociation.md'
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(memo(table, audits))
    return table


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-root', type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.output_root)
    print('Built recall/recognition comparison and cautious decision memo from canonical sources.')
