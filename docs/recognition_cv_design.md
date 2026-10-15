# Five-space 2025 false-recognition CV design

Specified before recognition implementation or result inspection on 2026-10-14,
at HEAD 7c0353ef22ae8448309693daea742f32d9747c84, under the user's explicit
authorization. This design extends the validated Week 11 recall framework.
The older SPEC/project plan names the 2001 recognition outcome; for this new
experiment only, the user explicitly requires the finalized 2025 criterion.
This does not redefine the historical 2001 descriptive baseline or recall work.

## Criterion and frozen inputs

Use data/criterion.csv:false_recognition_2025, exactly copied from
data/criterion/chang_2025.csv:false_recognition_raw (Chang workbook CD_Raw).
Check all 55 unique list keys and exact source value strings before conversion
to numeric arrays. Only whitespace trimming and case folding of keys are allowed.
Require finite rates in [0,1]. Never load false-recall values, 2001 recognition
values, or CD_BiasCorrected for fitting, evaluation, support, or selection.
CD_BiasCorrected remains preserved as a secondary source field; no secondary
analysis is added here. Source manifests and representation caches are verified.

Reuse the frozen five spaces and outcome-independent support implementation.
Expected common support is 51 lists, excluding Army, Citizen, City, Rubber;
derive membership from all 15 available similarities in every space, not from
these expectations or outcomes. Repository order: BAS, TASA LSA, GloVe,
bare DistilBERT, phonological. Keep signed cubic echo E = sum_i s_i^3,
all 15 traces, native similarities, and model code unchanged.

## Shared folds, calibration, and metrics

Reuse sorted-list LOOCV across all five spaces: 51 held-out folds, 50 training
lists per fold, 255 predictions. Each space/fold independently fits y_hat=a+bE
with unrestricted intercept and nonnegative slope using only training values.
Negative unconstrained slope or constant training echo gives b=0 and the
training outcome mean. No clipping, dropped folds, tuning, or outcome-based
support changes. Fail on invalid inputs or fold results.

Primary metric: pooled held-out RMSE, lower is better; minimum ranks for ties.
Secondary metrics: MAE and Pearson r/Spearman rho of held-out predictions
versus observed recognition. Also report separately labeled raw-echo
correlations. These are not interchangeable with prediction correlations.

## Prespecified uncertainty

Recognition seed is **12001**, fixed here before viewing results. Reuse
NumPy default_rng (PCG64), 10,000 paired list resamples of size N with replacement,
identical indices across spaces, and 95% percentile intervals with linear
quantiles. Compute all ten paired differences RMSE(a)-RMSE(b) in repository
order; negative favors a. No multiplicity adjustment or refitting. Intervals
condition on fixed held-out predictions; overlapping LOOCV training sets and
unmodeled training uncertainty limit inference. Settings otherwise mirror recall.

## Outputs and reproducibility

Command: .venv/bin/python -m experiments.human_recognition
Default directory: results/recognition_cv/. Support and scores are recomputed
from frozen inputs; stale results and historical baseline metrics are never read.
Reuse recall field structure, with observed_false_recognition and
predicted_false_recognition replacing the recall-specific column names.
Write fold_predictions.csv, metrics.csv, bootstrap_intervals.csv,
pairwise_rmse_differences.csv, support.csv, list_scores.csv, README.md,
and provenance.json. CSV precision is 17 significant digits, README precision
is six decimal places. Preserve all canonical recall artifacts.

Run twice in clean derived directories and compare full bytes and hashes,
then compare to canonical recognition files. Record environment, HEAD, inputs,
code, seed, support, commands, and outputs in reproducibility.md. Test criterion
substitutions, read boundaries, held-out leakage, shared support/folds, pairing,
metric computation, deterministic outputs, stale-output independence, and
unchanged scientific inputs; run the full repository suite and source validators.
