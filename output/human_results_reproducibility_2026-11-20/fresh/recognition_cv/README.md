# Five-Space 2025 False-Recognition Cross-Validation

## Prespecified design and criterion

See ../../docs/recognition_cv_design.md. Primary criterion:
data/criterion.csv:false_recognition_2025 <-
data/criterion/chang_2025.csv:false_recognition_raw <- Chang workbook CD_Raw.
All 55 unique keys and exact source strings are verified before float conversion.
No false-recall values, 2001 recognition values, or CD_BiasCorrected values are
loaded for this analysis. Appendix B contributes list identity only to support.
Known cross-study stimulus spelling discrepancies remain documented in
../../docs/criterion_table.md; the criterion is a published list-level rate.

Common support is 51 lists, excluding Army, Citizen, City, Rubber.
Reuse the Week 11 outcome-independent support, sorted shared LOOCV, and fixed
15-term signed cubic echo. Each fold trains on 50 lists and predicts one.
Training-only calibration y_hat=a+bE has a free intercept and nonnegative slope;
negative unconstrained slope or constant training echo gives the training mean.
No clipping, tuning, dropped folds, or outcome-dependent exclusions.

Primary metric: pooled held-out RMSE (lower is better). Secondary MAE and
Pearson r/Spearman rho use held-out predictions. Separate raw_echo columns
are descriptive intensity correlations and do not control ranking.
Paired list bootstrap: 10000 shared resamples, seed 12001, NumPy PCG64,
95% percentile intervals with linear quantiles; no refitting.
CSV floats retain 17 significant digits; displayed values round to six decimals.

## Results

| space | n_lists | rmse | mae | pearson_r | spearman_rho | ci_lower | ci_upper | rank_by_rmse | out_of_range_count | zero_slope_fold_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bas | 51 | 0.111430 | 0.093756 | 0.367895 | 0.372070 | 0.094292 | 0.127641 | 2 | 0 | 0 |
| lsa | 51 | 0.121583 | 0.103984 | 0.079377 | 0.057381 | 0.103731 | 0.138624 | 4 | 0 | 0 |
| glove | 51 | 0.117179 | 0.095562 | 0.213149 | 0.207621 | 0.098060 | 0.135184 | 3 | 0 | 0 |
| transformer | 51 | 0.111217 | 0.093373 | 0.370491 | 0.401801 | 0.091922 | 0.131171 | 1 | 0 | 0 |
| phonological | 51 | 0.121743 | 0.102676 | -1.000000 | -0.999955 | 0.102947 | 0.140788 | 5 | 0 | 51 |

## Pairwise uncertainty

Difference is RMSE(a)-RMSE(b); negative favors a. All ten comparisons are
reported. These intervals are descriptive and not multiplicity-adjusted.

| space_a | space_b | rmse_difference | ci_lower | ci_upper |
| --- | --- | --- | --- | --- |
| bas | lsa | -0.010153 | -0.022424 | 0.002322 |
| bas | glove | -0.005749 | -0.018384 | 0.007613 |
| bas | transformer | 0.000213 | -0.015470 | 0.016523 |
| bas | phonological | -0.010313 | -0.021439 | 0.001710 |
| lsa | glove | 0.004404 | -0.004130 | 0.013878 |
| lsa | transformer | 0.010366 | -0.000326 | 0.021603 |
| lsa | phonological | -0.000160 | -0.006681 | 0.008297 |
| glove | transformer | 0.005962 | -0.005136 | 0.017210 |
| glove | phonological | -0.004564 | -0.012640 | 0.003499 |
| transformer | phonological | -0.010525 | -0.021042 | -0.000530 |

## Interpretation and diagnostics

Under the fixed global-matching model, transformer produced the lowest held-out RMSE.
Rank is a point-estimate summary, not evidence for a neural representation.
Read close performance using the paired intervals above; intervals containing
zero do not establish a directional difference, and marginal interval overlap
alone is not a comparison test. No formal superiority claim is made.
Paired intervals containing zero: bas vs lsa; bas vs glove; bas vs transformer; bas vs phonological; lsa vs glove; lsa vs transformer; lsa vs phonological; glove vs transformer; glove vs phonological.

Calibration diagnostics: bas: 0 zero-slope folds, 0 out-of-range predictions; lsa: 0 zero-slope folds, 0 out-of-range predictions; glove: 0 zero-slope folds, 0 out-of-range predictions; transformer: 0 zero-slope folds, 0 out-of-range predictions; phonological: 51 zero-slope folds, 0 out-of-range predictions.
Spaces with negative held-out Pearson or Spearman correlations: phonological.
Zero-slope folds predict the training recognition mean. In LOOCV, a mean-only
predictor can have strongly negative prediction correlations because leaving
out a high outcome lowers the training mean. Near-mean RMSE therefore does
not imply useful representation structure. Undefined correlations are marked.

## Limitations

These are 51 published list-level observations, not participant-level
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

Exact supported lists: Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.
