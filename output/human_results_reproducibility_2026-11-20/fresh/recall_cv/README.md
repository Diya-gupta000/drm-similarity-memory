# Five-Space False-Recall Cross-Validation

## Pre-specified design

See ../../docs/recall_cv_design.md, written before implementation and comparisons.
Shared dynamic support: 51 lists; excluded: Army, Citizen, City, Rubber.
LOOCV uses identical sorted list folds for all five spaces, with 50
training lists per fold. Fixed echo is sum of 15 signed cubed similarities.
Training-only least-squares calibration: free intercept, slope >= 0; constant
training echo or negative unconstrained slope yields the training mean (slope 0).
Predictions are not clipped. Primary ranking metric is pooled held-out RMSE;
secondary MAE and Pearson/Spearman describe held-out predictions. Separate
raw_echo correlation columns in metrics.csv preserve SPEC's descriptive convention.
Undefined correlations are explicitly identified in the status columns.

Paired list bootstrap: 10000 shared resamples, seed 11001, NumPy PCG64,
95% percentile intervals with linear quantiles. No refitting.
No outcome-based tuning or post-hoc metric selection occurred.

## Results

| space | n_lists | rmse | mae | pearson_r | spearman_rho | ci_lower | ci_upper | rank_by_rmse | out_of_range_count | zero_slope_fold_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bas | 51 | 0.152068 | 0.129245 | 0.584768 | 0.634956 | 0.128217 | 0.175464 | 1 | 0 | 0 |
| lsa | 51 | 0.198166 | 0.165909 | -0.189458 | -0.170976 | 0.166672 | 0.230055 | 5 | 0 | 0 |
| glove | 51 | 0.191298 | 0.162486 | -0.054453 | -0.053430 | 0.165213 | 0.215108 | 3 | 0 | 0 |
| transformer | 51 | 0.192746 | 0.161473 | -0.034387 | 0.085850 | 0.164716 | 0.218759 | 4 | 0 | 0 |
| phonological | 51 | 0.191270 | 0.163097 | -0.792236 | -0.992932 | 0.165972 | 0.214506 | 2 | 0 | 50 |

## Uncertainty

Intervals above are for RMSE. All paired differences below are RMSE(a)-RMSE(b);
negative favors a. Intervals are descriptive and not multiplicity-adjusted.

| space_a | space_b | rmse_difference | ci_lower | ci_upper |
| --- | --- | --- | --- | --- |
| bas | lsa | -0.046098 | -0.080075 | -0.013956 |
| bas | glove | -0.039229 | -0.065088 | -0.013202 |
| bas | transformer | -0.040677 | -0.069197 | -0.012275 |
| bas | phonological | -0.039202 | -0.065627 | -0.012174 |
| lsa | glove | 0.006869 | -0.007446 | 0.025586 |
| lsa | transformer | 0.005420 | -0.008451 | 0.018815 |
| lsa | phonological | 0.006896 | -0.005512 | 0.026797 |
| glove | transformer | -0.001448 | -0.012960 | 0.009341 |
| glove | phonological | 0.000027 | -0.007684 | 0.008056 |
| transformer | phonological | 0.001475 | -0.010670 | 0.015898 |

## Interpretation

bas showed the lowest cross-validated RMSE under the pre-specified fixed-model
comparison. This does not establish a neural mechanism or definitive ranking.

Zero-slope folds predict the training recall mean. Under LOOCV this mean is
(sum of all outcomes minus the held-out outcome)/(N-1), so an intercept-only
predictor can have a strongly negative held-out prediction correlation despite
near-mean RMSE. The zero_slope_fold_count column makes this calibration behavior
explicit; raw-echo correlations are separately reported. This is a diagnostic
of the fixed calibration, not a reason to change the primary metric.

## Diagnostic comparison with the preserved linear in-sample baseline

| space | rmse | rank_by_rmse | linear_in_sample_rmse | linear_in_sample_rank | cv_minus_linear_rmse |
| --- | --- | --- | --- | --- | --- |
| bas | 0.152068 | 1 | 0.128115 | 1 | 0.023953 |
| lsa | 0.198166 | 5 | 0.181110 | 2 | 0.017056 |
| glove | 0.191298 | 3 | 0.181885 | 3 | 0.009412 |
| transformer | 0.192746 | 4 | 0.184150 | 4 | 0.008595 |
| phonological | 0.191270 | 2 | 0.187042 | 5 | 0.004229 |

Rankings differ; this is reported without changing the design. The historical baseline uses a linear sum and full-sample calibration; the CV analysis uses cubic echo and held-out calibration. Differences therefore combine model and evaluation effects, not just a CV penalty. Positive cv_minus_linear_rmse means weaker predictive error; negative means lower error. No requirement enforces either direction.

## Limitations

The sample contains 51 lists and representations may be correlated.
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

Exact supported lists: Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.
