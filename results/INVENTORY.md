# Original five-representation results and combination-study navigation

This directory contains the finalized analysis outputs for the five implemented
similarity spaces. The primary behavioral results are the held-out false-recall
and 2025 false-recognition comparisons. Descriptive/in-sample baselines,
representation QC, Task D, and exploratory residual diagnostics are retained
with their narrower interpretations; they are not substitutes for the held-out
comparisons.

`run_all.py` regenerates and validates the original five-representation release
described below. The later fixed 50/50 similarity-combination study is a
separate, frozen Week 1–4 package and is not part of that runner. Its final
report, figures, validation summary, and reproduction instructions are under
[`results/similarity_combination_week4/`](similarity_combination_week4/).

## Environment and command

From a clean checkout, create the pinned environment and run the pipeline:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python run_all.py
```

`python run_all.py` is the single regeneration command. Paths resolve from the
repository location, so the command also works when invoked by absolute path
from another working directory. Every stage writes first to a fresh temporary
directory and is published only after all expected stage outputs exist. A
missing required input or failed stage returns a nonzero exit code. Use
`python run_all.py --check-only` to validate inputs and already generated
outputs without rewriting them.

On the pinned local environment, expect roughly 1–3 minutes for the analysis
pipeline after dependencies are installed. A first dependency installation may
take longer. No network access, credentials, model download, or manual data step
is required after checkout because the compact representation artifacts are
tracked.

## Versioned inputs and criteria

The immutable `data/v1.0/` release supplies:

- `appendix_a.csv`: 55 DRM lists × 15 studied words and published Appendix A BAS;
- `appendix_b.csv`: the authoritative 2001 list-level false-recall criterion and
  the preserved historical 2001 recognition field; and
- `SHA256SUMS`: the frozen release manifest.

The final 2025 recognition analysis deliberately does **not** use the older
2001 recognition field. It uses `data/criterion.csv:false_recognition_2025`,
copied exactly from `data/criterion/chang_2025.csv:false_recognition_raw`, the
published `CD_Raw` critical-distractor acceptance rate without prior recall.
Residual diagnostics use the documented `MGS` gist field. Both source manifests
and the 275-value joined criterion table are validated before analysis.

`data/v1.0` alone is not sufficient to execute all five spaces or the 2025
analyses. The clean checkout must also contain the tracked compact TASA LSA,
GloVe, and DistilBERT vector files and metadata under `data/lsa/`,
`data/embeddings/`, and `data/transformer/`, plus `data/phonemes.csv`. The
representation-only correlation QC additionally uses the tracked external-USF
BAS subset under `data/bas/`; the primary behavioral model instead uses
published Appendix A BAS. `run_all.py` lists every required dependency and
fails explicitly rather than downloading or substituting data.

All behavioral comparisons recompute the complete five-space intersection from
representation availability. It contains 51 lists; Army, Citizen, City, and
Rubber are excluded because at least one required space lacks complete 15-pair
coverage. The outcome values do not determine support.

## Scientific methods preserved

The held-out analyses use the fixed signed cubic echo
`E = sum_i similarity_i^3` across exactly 15 studied words. Each space and
outcome has a training-only affine calibration with unrestricted intercept and
nonnegative slope. Negative unconstrained slopes and constant echoes use the
training-outcome mean (zero-slope fallback), predictions remain unclipped, and
all spaces use identical sorted leave-one-list-out folds.

Pooled held-out RMSE is the primary prediction metric; MAE and correlations are
secondary. Recall uncertainty uses 10,000 paired list resamples with seed
11001. Recognition uses 10,000 paired list resamples with seed 12001. These
intervals condition on completed held-out predictions and do not refit
calibration. Task D uses 5,000 list resamples with seed 20261015. Exploratory
gist–residual correlations use 10,000 list resamples with seed 13001. All use
NumPy PCG64 and fixed percentile-interval rules already defined by their
validated generators.

## Included analyses

| Stage | Status and sample | Purpose |
| --- | --- | --- |
| Representation similarity QC | Descriptive, outcome-free; 825 list-position pairs | Audits coverage and correlations among native similarity scores. External-USF BAS here is QC material, not the primary published-BAS input. |
| BAS cubic-echo diagnostic | Descriptive; 51 common-support lists from 55 | Audits the raw published-BAS cubic echo before calibrated model comparison. |
| Linear single-space baselines | Descriptive/in-sample; primary N=51, secondary N=55 BAS/DistilBERT, 52 LSA/GloVe, 51 phonology | Preserves the older linear summed-similarity baseline; it is not held-out or MINERVA-2. |
| False-recall comparison | Final held-out analysis; N=51 | Five-space cubic LOOCV using authoritative 2001 false recall. |
| False-recognition comparison | Final held-out analysis; N=51 | Five-space cubic LOOCV using 2025 recall-unconfounded `CD_Raw`. |
| Task D | Separate capability analysis; N=51 primary | Compares across-list false-recall ranking with within-list closed-set selection among published critical-lure candidates. BAS identification is unavailable, not zero. |
| Residual diagnostics | Exploratory/post hoc; N=51 primary | Identifies large held-out list-level errors and explores verified gist ratings without causal claims. |
| Recall/recognition synthesis | Presentation synthesis of finalized CV outputs; N=51 | Shows the two held-out RMSE profiles together; connecting lines are descriptive, not an interaction test. |

## Separate completed similarity-combination package

| Stage | Directory | Purpose |
| --- | --- | --- |
| Week 1 | [`similarity_combination_week1/`](similarity_combination_week1/) | Freezes the 51-list analysis input, calibrated out-of-fold predictions, baseline verification, and provenance. |
| Week 2 | [`similarity_combination_week2/`](similarity_combination_week2/) | Evaluates the four prespecified 50/50 prediction averages and paired 10,000-resample RMSE differences using seed 20261029. |
| Week 3 | [`similarity_combination_week3/`](similarity_combination_week3/) | Provides diagnostic list-level signed/squared errors, complementarity tables, and publication figures without changing models or weights. |
| Week 4 | [`similarity_combination_week4/`](similarity_combination_week4/) | Provides the final scientific report, research summary, presentation figures, validation table, and cross-week provenance. |

The primary combination outcome is Chang et al. (2025) recall-unconfounded
`CD_Raw` false recognition; Roediger et al. (2001) false recall is secondary.
BAS + DistilBERT has the lowest numerical recognition RMSE (0.105450), compared
with BAS (0.111430) and DistilBERT (0.111217), but both paired intervals against
its components include zero. BAS remains the strongest evaluated recall
predictor (RMSE 0.152068). These are fixed-pair findings, not optimized weights
or statistically established general superiority.

The learned-weighting and orthographic placeholders produce no results. Full
behavioral-LLM collection remains unimplemented and has no DRM result; the
preserved synthetic Qwen smoke output is technical evidence only. The optional
Stadler 1999 robustness analysis is also not specified or run. Static audit prose such as each CV directory's
`reproducibility.md` and `notes/sanity_memo.md` documents earlier validation but
is not a generated figure or table.

## Final figure and table inventory

### Representation-only QC

| Artifact | Purpose |
| --- | --- |
| [`results/space_correlations/pair_similarities.csv`](space_correlations/pair_similarities.csv) | 825 scored study-word/lure pairs and common-support flags. |
| [`results/space_correlations/coverage.csv`](space_correlations/coverage.csv) | Per-space scoreable and missing pair counts. |
| [`results/space_correlations/common_support_pearson.csv`](space_correlations/common_support_pearson.csv) | Five-space Pearson matrix on identical pair support. |
| [`results/space_correlations/pairwise_complete_pearson.csv`](space_correlations/pairwise_complete_pearson.csv) | Pairwise-complete descriptive sensitivity matrix. |
| [`results/space_correlations/pairwise_complete_n.csv`](space_correlations/pairwise_complete_n.csv) | Pair counts underlying the pairwise-complete matrix. |
| [`results/space_correlations/common_support_heatmap.png`](space_correlations/common_support_heatmap.png) and [`results/space_correlations/common_support_heatmap.svg`](space_correlations/common_support_heatmap.svg) | Visualizes the common-support score correlations. |

### BAS cubic-echo diagnostic

| Artifact | Purpose |
| --- | --- |
| [`results/bas_echo/trace_activations.csv`](bas_echo/trace_activations.csv) | All 825 published-BAS trace activations. |
| [`results/bas_echo/list_echoes.csv`](bas_echo/list_echoes.csv) | One BAS cubic echo and coverage status per canonical list. |
| [`results/bas_echo/false_recall_comparison.csv`](bas_echo/false_recall_comparison.csv) | The 51-list raw-echo/false-recall comparison. |
| [`results/bas_echo/summary_statistics.csv`](bas_echo/summary_statistics.csv) | Raw-echo correlations, support, and distribution summary. |
| [`results/bas_echo/bas_echo_false_recall.png`](bas_echo/bas_echo_false_recall.png) and [`results/bas_echo/bas_echo_false_recall.svg`](bas_echo/bas_echo_false_recall.svg) | Raw BAS cubic echo against observed false recall; no fitted line. |

### Descriptive/in-sample linear baselines

| Artifact | Purpose |
| --- | --- |
| [`results/single_space_baselines/primary_common_metrics.csv`](single_space_baselines/primary_common_metrics.csv) | Ten space × outcome metrics on identical N=51 support. |
| [`results/single_space_baselines/secondary_space_specific_metrics.csv`](single_space_baselines/secondary_space_specific_metrics.csv) | Space-specific-coverage sensitivity metrics. |
| [`results/single_space_baselines/list_predictions.csv`](single_space_baselines/list_predictions.csv) | All list, outcome, support, and space predictions/exclusions. |
| [`results/single_space_baselines/missing_pairs.csv`](single_space_baselines/missing_pairs.csv) | Exact unscoreable pairs responsible for coverage loss. |
| [`results/single_space_baselines/pair_similarities.csv`](single_space_baselines/pair_similarities.csv) | Native input scores used by the linear baseline. |

### Final held-out false recall

| Artifact | Purpose |
| --- | --- |
| [`results/recall_cv/fold_predictions.csv`](recall_cv/fold_predictions.csv) | 255 training-only LOOCV predictions and calibration diagnostics. |
| [`results/recall_cv/metrics.csv`](recall_cv/metrics.csv) | Five-space pooled held-out performance. |
| [`results/recall_cv/bootstrap_intervals.csv`](recall_cv/bootstrap_intervals.csv) | Paired-list RMSE intervals. |
| [`results/recall_cv/pairwise_rmse_differences.csv`](recall_cv/pairwise_rmse_differences.csv) | Ten descriptive paired RMSE differences. |
| [`results/recall_cv/support.csv`](recall_cv/support.csv) | All 55 lists, inclusion status, and exclusion reasons. |
| [`results/recall_cv/list_scores.csv`](recall_cv/list_scores.csv) | Fixed cubic echoes on the 51 eligible lists. |

### Final held-out 2025 false recognition

| Artifact | Purpose |
| --- | --- |
| [`results/recognition_cv/fold_predictions.csv`](recognition_cv/fold_predictions.csv) | 255 training-only LOOCV predictions using `CD_Raw`. |
| [`results/recognition_cv/metrics.csv`](recognition_cv/metrics.csv) | Five-space pooled held-out performance. |
| [`results/recognition_cv/bootstrap_intervals.csv`](recognition_cv/bootstrap_intervals.csv) | Paired-list RMSE intervals. |
| [`results/recognition_cv/pairwise_rmse_differences.csv`](recognition_cv/pairwise_rmse_differences.csv) | Ten descriptive paired RMSE differences. |
| [`results/recognition_cv/support.csv`](recognition_cv/support.csv) | Shared 55-list coverage audit. |
| [`results/recognition_cv/list_scores.csv`](recognition_cv/list_scores.csv) | Fixed cubic echoes on the same 51 lists. |

### Task D: ranking and closed-set identification

| Artifact | Purpose |
| --- | --- |
| [`results/task_d/list_lure_predictions.csv`](task_d/list_lure_predictions.csv) | Across-list fixed echoes, LOO predictions, and benchmark diagnostics. |
| [`results/task_d/candidate_rankings.csv`](task_d/candidate_rankings.csv) | Candidate-level closed-set scores and ranks. |
| [`results/task_d/candidate_coverage.csv`](task_d/candidate_coverage.csv) | Candidate-pool, studied-word exclusion, and answer-eligibility audit. |
| [`results/task_d/ranking_metrics.csv`](task_d/ranking_metrics.csv) | Ranking/identification estimates, intervals, paired differences, and fallback flags. |
| [`results/task_d/task_d_comparison.png`](task_d/task_d_comparison.png) and [`results/task_d/task_d_comparison.svg`](task_d/task_d_comparison.svg) | Separates across-list ranking from within-list closed-set identification. |

### Exploratory residual diagnostics and synthesis

| Artifact | Purpose |
| --- | --- |
| [`results/item_level.csv`](item_level.csv) | 550 list × space × outcome rows; despite the filename, these are list-level critical-lure outcomes, not participant responses. |
| [`figs/recall_vs_recognition.png`](../figs/recall_vs_recognition.png) | Presentation synthesis of the two finalized held-out RMSE profiles. |

`notes/residuals.md`, `results/task_d/TASK_D.md`, the two CV `README.md`
files, `results/dissociation.md`, and provenance JSON files document methods,
source hashes, caveats, and generated-output hashes.

## Findings supported by the regenerated outputs

- BAS has the lowest false-recall held-out RMSE (0.1521) on the common 51-list
  sample.
- Bare DistilBERT has the numerically lowest 2025 false-recognition RMSE
  (0.1112), essentially tied with BAS (0.1114); their descriptive paired interval
  includes zero. Different winning labels alone do not establish a behavioral
  dissociation.
- Phonological calibration uses the training-mean fallback in 50/51 recall folds
  and 51/51 recognition folds. Its strongly negative held-out correlations are
  fallback artifacts, not meaningful inverse prediction; raw-echo correlations
  are reported separately.
- Task D's closed-set identification chooses among the 55 published critical
  lures, not unrestricted intrusion words. GloVe identifies 45/51, DistilBERT
  42/51, LSA 37/51, and phonology 2/51; BAS is unavailable because its table
  only scores each list's known lure.
- Residual and gist findings are exploratory. The selected large-error lists
  illustrate model limitations and do not establish participant strategies,
  causal mechanisms, or a new confirmatory hypothesis.

## Reproducibility limits

Pinned packages, fixed seeds, Agg rendering, and tracked compact inputs make the
pipeline deterministic in the validated environment. Exact image bytes can
still vary across Python, Matplotlib, font, or operating-system versions even
when numeric CSVs agree. The list bootstrap does not represent participant-level
uncertainty; recall and recognition come from different studies and participant
samples. LOOCV training sets overlap, and the original recall/recognition
bootstrap intervals condition on fitted held-out predictions rather than
refitting calibration. The one-command runner validates these limitations; it
does not change them.

## Week 13 headline package

| Artifact | Purpose |
| --- | --- |
| [results/headline_comparison.csv](headline_comparison.csv) | Ten behavior × space headline estimates copied from the validated CV tables. |
| [results/headline_qc.csv](headline_qc.csv) | Exact field-by-field checks against the canonical sources. |
| [results/headline_audit.json](headline_audit.json) | Source, code, provenance, and derived-output hashes. |
| [figs/headline_comparison.png](../figs/headline_comparison.png) | Validated two-panel Week 13 headline figure. |

The generated [headline results note](README.md) contains the reusable paragraph,
caption, numerical summary, diagnostic caveats, and reproduction instructions.
