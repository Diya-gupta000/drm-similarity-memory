# Similarity-combination analysis protocol

Status: **Week 1 decision lock; not yet executable for Week 2.** The scientific
choices below are fixed. The proposed bootstrap sample count and seed at the end
require team approval before this document can be marked fully frozen and before
any hybrid result is generated.

## Scope and predetermined comparisons

The experiment evaluates exactly four predetermined pairs:

1. BAS + DistilBERT
2. BAS + GloVe
3. DistilBERT + GloVe
4. BAS + LSA

All four pairs will be reported regardless of direction, magnitude, or apparent
performance. No pair may be removed or added after looking at hybrid results.

The primary outcome is Chang et al. (2025) recall-unconfounded critical-
distractor raw false recognition (`CD_Raw`). The secondary outcome is Roediger
et al. (2001) false recall. Both outcomes use the same audited 51-list support.

## Fixed combination rule

For list *l*, outcome *o*, and predetermined component models *A* and *B*, the
combined prediction is

`combined(l, o) = 0.5 × OOF_prediction(A, l, o) + 0.5 × OOF_prediction(B, l, o)`.

The inputs are the calibrated leave-one-list-out predictions in
`results/similarity_combination_week1/analysis_input.csv`, not raw similarities,
raw echo scores, full-sample fitted values, or in-sample predictions. Each
component is calibrated independently within each outcome and each held-out
fold. The combined prediction is not recalibrated or clipped.

The 50/50 weights are fixed. They will not be tuned, searched, selected, or
changed using any held-out outcome, either globally or within a fold. There is
no fallback to outcome-dependent weighting.

## Accuracy and component comparisons

RMSE over the 51 list-level predictions is the primary accuracy metric. MAE is
supplementary. Metrics are calculated separately for the primary and secondary
outcomes.

For every predetermined pair, report the combined model and both named
components. Report the combined-minus-component difference for each component
for RMSE and MAE; a negative difference means the combined model has lower
error. Do not replace these planned contrasts with a ranking-only summary.

## Paired list bootstrap

Use a nonparametric paired bootstrap over the 51 DRM lists. Within an outcome,
each resample uses one shared vector of 51 sampled list indices for the combined
model and both components, preserving their rowwise dependence. Recompute RMSE,
MAE, and each combined-minus-component difference on every resample. Report
two-sided 95% percentile intervals using NumPy's linear quantile method. Do not
refit calibrations within bootstrap samples: uncertainty is conditional on the
completed out-of-fold predictions and does not capture all training-sample
uncertainty. Report this limitation, the overlap among LOOCV training sets, and
the lack of participant-level inference.

All planned pair/component contrasts are descriptive and will be reported with
no post-hoc filtering. Do not claim improvement merely from a point estimate;
interpret paired intervals directly and disclose that multiple planned
comparisons are being shown.

## Data integrity and execution gate

Week 2 must read the frozen Week 1 input and verify its recorded SHA-256 before
calculating combinations. It must require 51 unique aligned list IDs; complete,
finite component predictions; and observed outcomes in `[0, 1]`. It must not
read Qwen/Ollama outputs, tune model prompts, change the foil manifest, alter
the common-support exclusions, or substitute the older full-sample linear
baseline.

Proposed bootstrap settings: **10,000 resamples** and random seed
**20261029**, using NumPy `default_rng` (PCG64). **Team approval is required.**
Until approval is recorded here, do not run the hybrid bootstrap or mark this
protocol fully frozen. After approval, record the approver/date and change only
the status of these settings; any later scientific change must be documented as
an explicit protocol amendment made before the affected analysis.
