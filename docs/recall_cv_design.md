# Week 11 false-recall CV design

Specified before implementation and before generating five-space CV comparisons,
under the user's Week 11 authorization, on branch diya/recall-cross-validation
at base commit ef6eb617827878c5631e9edfa5752defb5ffbc26.

## Inputs and fixed model

Use the frozen five representations in models/SPEC.md, in repository order:
bas, lsa, glove, transformer (bare DistilBERT), phonological. Reuse the existing
sign-preserving echo E = sum_i s_i^3 across exactly 15 traces without alteration.
Calculate support from current representation availability, independently of outcomes;
require complete support in all five spaces. Expected N=51, excluding Army,
Citizen, City, Rubber. These expectations are checks, never selection rules.
Read only list identity and false_recall from frozen data/v1.0/appendix_b.csv.
Check equality to data/criterion.csv:list,false_recall_2001. Never load recognition
columns. Approved fixed representation caches are inputs, not cached predictions.
Verify release manifests and representation cache checksums before analysis.

## Folds and calibration

Leave one list out, with list names sorted lexically for deterministic fold IDs
1..N. All spaces use exactly these folds. Each fold trains on N-1 lists (currently
50), applying the existing least-squares affine calibration with unrestricted
intercept and nonnegative slope. Negative unconstrained slope or constant training
echo gives slope zero and intercept equal to the training recall mean. The fit
function receives only training arrays, never the held-out outcome. Apply the
fit to the held-out echo without clipping. Retain every fold, including negative
or above-one predictions. Fail on missing/nonfinite inputs or predictions.
No global calibration, tuning, outcome-based exclusions, or random split selection.

## Metrics

Primary: pooled RMSE over the N held-out predictions (not mean single-fold RMSE).
Continuous absolute prediction error motivates this choice; lower is better.
Rank ascending RMSE, with equal scores assigned the same minimum rank.
Secondary: MAE, Pearson r and Spearman rho of held-out predictions versus recall,
as requested for Week 11. To preserve SPEC's separate correlation convention,
also report raw_echo_pearson_r and raw_echo_spearman_rho between uncalibrated E
and recall. These raw-echo correlations are descriptive, not calibrated CV fit.
Undefined correlations are explicitly marked; no secondary metric controls ranking.

## Uncertainty

After CV, draw 10,000 nonparametric list bootstrap samples using NumPy default_rng
(PCG64), seed 11001. Each sample contains N list indices with replacement, shared
across all five spaces. Recompute pooled RMSE for each sample. Report 95% percentile
intervals using NumPy's linear quantile method at .025 and .975. Also report all
10 paired differences RMSE(space_a)-RMSE(space_b), in repository space order;
negative favors a. No multiple-comparison adjustment: these are descriptive
pairwise intervals and do not establish a definitive winner.

This bootstrap conditions on the completed held-out predictions. It does not
refit models or measure all training-sample uncertainty; LOOCV training sets
overlap. It is not a formal independent test of ranking. No training resampling
within individual spaces is performed.

## Outputs, QC, reproducibility

Canonical command: .venv/bin/python -m experiments.human_recall
Outputs: results/recall_cv/{fold_predictions,metrics,bootstrap_intervals,
pairwise_rmse_differences,support,list_scores}.csv, README.md and provenance.json.
Support includes all 55 lists and exclusion reasons. Fold predictions include
fold coefficients, train count and out-of-range flags. Recompute everything from
scientific inputs; do not read old outputs for fitting, folds, support or metrics.
An optional existing linear in-sample table is read only after CV for explicitly
labeled QC. Its model differs, so weaker CV scores are not a required invariant.
Write results to a clean temporary output directory and compare a second run.
Record environment, code/input hashes, support and configuration. Preserve all
frozen inputs and historical baseline results. No post-hoc changes to this design.
