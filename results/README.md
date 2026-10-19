# Week 13 headline results

## Reusable results paragraph

Across 51 commonly supported DRM lists, 5 similarity representations were compared within the same fixed global-matching model using leave-one-list-out cross-validation. BAS provided the strongest false-recall prediction under the prespecified primary metric (pooled held-out RMSE = 0.1521, 95% CI [0.1282, 0.1755]). For 2025 recall-unconfounded false recognition, bare DistilBERT had the numerically lowest RMSE (0.1112, 95% CI [0.0919, 0.1312]), almost identical to BAS (0.1114, 95% CI [0.0943, 0.1276]); their descriptive paired RMSE-difference interval included zero. Associative strength was especially predictive of false recall, whereas recognition did not show the same clear BAS advantage and was predicted similarly well by bare DistilBERT and BAS; the different study criteria and uncertainty limit claims of a behavioral dissociation. Predictive performance depends on how similarity is represented even when the memory mechanism is held fixed.

## Figure caption

Five similarity representations were compared within the same fixed global-matching model using leave-one-list-out prediction on 51 commonly supported DRM lists. Points show pooled held-out RMSE for false recall (A) and 2025 recall-unconfounded false recognition (B); lower RMSE indicates better prediction. Intervals are 95% paired-list bootstrap percentile intervals conditional on the completed held-out predictions. Both panels use the same representation order and vertical scale; no significance markers are shown.

![Headline comparison](../figs/headline_comparison.png)

## Complete numerical summary

| behavior | space | n_lists | rmse | rmse_ci_lower | rmse_ci_upper | mae | pearson_r | spearman_rho | rank | zero_slope_fold_count | out_of_range_count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recall | bas | 51 | 0.152068 | 0.128217 | 0.175464 | 0.129245 | 0.584768 | 0.634956 | 1 | 0 | 0 |
| recall | lsa | 51 | 0.198166 | 0.166672 | 0.230055 | 0.165909 | -0.189458 | -0.170976 | 5 | 0 | 0 |
| recall | glove | 51 | 0.191298 | 0.165213 | 0.215108 | 0.162486 | -0.054453 | -0.053430 | 3 | 0 | 0 |
| recall | transformer | 51 | 0.192746 | 0.164716 | 0.218759 | 0.161473 | -0.034387 | 0.085850 | 4 | 0 | 0 |
| recall | phonological | 51 | 0.191270 | 0.165972 | 0.214506 | 0.163097 | -0.792236 | -0.992932 | 2 | 50 | 0 |
| recognition | bas | 51 | 0.111430 | 0.094292 | 0.127641 | 0.093756 | 0.367895 | 0.372070 | 2 | 0 | 0 |
| recognition | lsa | 51 | 0.121583 | 0.103731 | 0.138624 | 0.103984 | 0.079377 | 0.057381 | 4 | 0 | 0 |
| recognition | glove | 51 | 0.117179 | 0.098060 | 0.135184 | 0.095562 | 0.213149 | 0.207621 | 3 | 0 | 0 |
| recognition | transformer | 51 | 0.111217 | 0.091922 | 0.131171 | 0.093373 | 0.370491 | 0.401801 | 1 | 0 | 0 |
| recognition | phonological | 51 | 0.121743 | 0.102947 | 0.140788 | 0.102676 | -1.000000 | -0.999955 | 5 | 51 | 0 |

CSV values retain 17 significant digits. Narrative RMSEs and interval bounds
use Python fixed-point rounding to four decimal places; this summary uses six.
Every narrative number is derived by the generator from these machine-readable
sources. No result values are embedded in plotting or narrative code.

## Phonological diagnostic

Recall phonological RMSE ranks 2, but calibration collapses to the
training mean in 50/51 folds; held-out
Pearson r = -0.792236 and Spearman rho = -0.992932.
Recognition has zero slope in 51/51 folds,
with Pearson r = -1.000000 and Spearman rho = -0.999955.
Competitive RMSE here is not evidence of useful list-level predictive structure.
No results or calibration rules were changed. Across recognition comparisons,
9/10 paired intervals contain zero; only bare DistilBERT versus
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
outcome-independent support, excluding Army, Citizen, City, Rubber.

The audit verifies frozen manifests and vector caches, hashes all approved
inputs, recomputes common support and signed cubic scores, reconstructs every
training-only calibration fold, and checks pooled metrics and paired bootstrap
outputs against the finalized tables. Calibration retains unrestricted intercept,
nonnegative slope and no clipping. The observation unit is the DRM list.
Recall uses seed 11001; recognition uses seed 12001; both use
10000 shared list resamples and 95% percentile intervals with
linear quantiles. Bootstrap uncertainty conditions on completed predictions,
without refitting; LOOCV training sets overlap. No formal interaction test or
multiplicity-adjusted pairwise claim is made.

## Narrative claim checklist

| Narrative sentence / claim | Supporting artifact | Type | Caveat |
| --- | --- | --- | --- |
| Evaluation setup and sample | support.csv, fold_predictions.csv, docs/*_cv_design.md | Descriptive | Shared support does not equate study protocols. |
| BAS has lowest recall RMSE and stated interval | recall_cv/metrics.csv, bootstrap_intervals.csv | Descriptive ranking | Not a neural-mechanism or formal superiority claim. |
| DistilBERT/BAS recognition estimates and paired interval | recognition_cv/metrics.csv, bootstrap_intervals.csv, pairwise_rmse_differences.csv | Descriptive uncertainty | Near-tie; no equivalence or significance claim. |
| Recall/recognition pattern | Both primary tables and criterion-source documentation | Restrained interpretation | No formal cross-behavior interaction test; distinct criteria/studies. |
| Representation affects fixed-model prediction | Both five-space tables; models/SPEC.md | Descriptive interpretation | Restricted to these norms, support, and model. |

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
