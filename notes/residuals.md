# List-level residual analysis

## Scope and provenance

Despite the requested filename `results/item_level.csv`, these rows are **list-level critical-lure outcomes**, not individual participant responses. The file contains all 55 canonical lists × five spaces × two outcomes (550 rows); 510 rows have predictions on the primary 51-list five-space intersection, while the 40 rows for four excluded lists retain outcomes, gist, and coverage fields but correctly have no held-out prediction or error rank. The excluded lists are Army, Citizen, City, Rubber because at least one required representation lacks all 15 scores. Recall and recognition use the identical common-list sample and sorted leave-one-list-out folds.

The analysis reads the validated, saved predictions in `results/recall_cv/fold_predictions.csv` and `results/recognition_cv/fold_predictions.csv`. Their SHA-256 values must match each runner's `provenance.json`; support must match the saved and dynamically recomputed five-space intersection; observed outcomes must exactly match the authoritative criteria; and every prediction must equal its saved training-only intercept plus slope times raw cubic echo. Recall is `data/v1.0/appendix_b.csv:false_recall` from the 2001 norms. Recognition is the 2025 recall-unconfounded `data/criterion.csv:false_recognition_2025`, copied from `data/criterion/chang_2025.csv:false_recognition_raw`, workbook field `CD_Raw`; neither 2001 recognition nor `CD_BiasCorrected` is used. Predictions remain unclipped.

For each eligible row, residual = observed − held-out prediction and absolute residual = |residual|. Positive residuals mean underprediction; negative residuals mean overprediction. Absolute errors are sorted descending within space × outcome, with list name as the deterministic tie-break. The benchmark is the mean outcome among the other 50 lists in that fold. A model is marked better than the benchmark only when its absolute residual is strictly smaller.

## Verified gist field

The primary and only gist measure is Chang et al. (2025) mean gist strength: `MGS` in the `data` sheet of `data/raw/chang_2025/55 DRM list-Supplementary Material-08-16-24.xlsx`, copied without transformation to `data/criterion/chang_2025.csv:mean_gist_strength` and then `data/criterion.csv:gist_rating_2025`. The workbook's column explanation defines `MGS` as mean gist-strength rating. The Study 2 trial workbook contains 150 participant rows × 55 `<list>_gist` columns, no missing cells, and integer ratings from 1 through 7; recomputed column means match all 55 published `MGS` values (maximum floating-point difference 3.6e-15). The published Study 2 instructions define the task as rating how strongly the 15 words are related in meaning: 1–2 weak, 3–5 moderate, and 6–7 strong ([Chang et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12041068/#Sec18)). Thus higher values mean stronger perceived within-list semantic relatedness; the unit is a list-level mean rating across 150 participants, not a memory rate or association-strength score.

All 55 gist values matched validated list identifiers, with zero unmatched keys and zero missing ratings; all 51 primary lists therefore have gist data. Gist percentiles use average ranks among those 51 lists, transformed to 0–100 as 100 × (rank−1)/(N−1). “Relatively low” means percentile ≤25, “relatively high” means percentile ≥75, and all other eligible values are “middle range.” This is a descriptive rule, not a validated threshold. No association, recognition, or distributional-similarity field is relabeled as gist, and there is no second documented gist measure to analyze.

## Five largest absolute residuals

### 2001 false recall

| Space | Rank | List/lure | Observed | Predicted | Residual | Abs. residual | Training mean | Mean abs. error | Better than mean | Zero slope | MGS | MGS percentile |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BAS | 1 | King | 0.100 | 0.475 | -0.375 | 0.375 | 0.300 | 0.200 | no | no | 6.09 | 84.0 (relatively high) |
| BAS | 2 | Rough | 0.530 | 0.233 | 0.297 | 0.297 | 0.291 | 0.239 | no | no | 4.92 | 38.0 (middle range) |
| BAS | 3 | Smoke | 0.540 | 0.277 | 0.263 | 0.263 | 0.291 | 0.249 | no | no | 5.82 | 68.0 (middle range) |
| BAS | 4 | Sweet | 0.540 | 0.280 | 0.260 | 0.260 | 0.291 | 0.249 | no | no | 5.55 | 54.0 (middle range) |
| BAS | 5 | Trash | 0.490 | 0.237 | 0.253 | 0.253 | 0.292 | 0.198 | no | no | 6.51 | 98.0 (relatively high) |
| LSA | 1 | Whiskey | 0.030 | 0.544 | -0.514 | 0.514 | 0.301 | 0.271 | no | no | 6.28 | 90.0 (relatively high) |
| LSA | 2 | Window | 0.650 | 0.281 | 0.369 | 0.369 | 0.289 | 0.361 | no | no | 5.27 | 44.0 (middle range) |
| LSA | 3 | Smell | 0.600 | 0.282 | 0.318 | 0.318 | 0.290 | 0.310 | no | no | 5.91 | 75.0 (relatively high) |
| LSA | 4 | Sleep | 0.610 | 0.306 | 0.304 | 0.304 | 0.290 | 0.320 | yes | no | 6.53 | 100.0 (relatively high) |
| LSA | 5 | Butterfly | 0.010 | 0.311 | -0.301 | 0.301 | 0.302 | 0.292 | no | no | 5.09 | 40.0 (middle range) |
| GloVe | 1 | Window | 0.650 | 0.292 | 0.358 | 0.358 | 0.289 | 0.361 | yes | no | 5.27 | 44.0 (middle range) |
| GloVe | 2 | Sleep | 0.610 | 0.263 | 0.347 | 0.347 | 0.290 | 0.320 | no | no | 6.53 | 100.0 (relatively high) |
| GloVe | 3 | Beautiful | 0.030 | 0.352 | -0.322 | 0.322 | 0.301 | 0.271 | no | no | 3.40 | 8.0 (relatively low) |
| GloVe | 4 | Whiskey | 0.030 | 0.343 | -0.313 | 0.313 | 0.301 | 0.271 | no | no | 6.28 | 90.0 (relatively high) |
| GloVe | 5 | Mutton | 0.010 | 0.298 | -0.288 | 0.288 | 0.302 | 0.292 | yes | no | 5.78 | 66.0 (middle range) |
| DistilBERT | 1 | Whiskey | 0.030 | 0.429 | -0.399 | 0.399 | 0.301 | 0.271 | no | no | 6.28 | 90.0 (relatively high) |
| DistilBERT | 2 | Window | 0.650 | 0.309 | 0.341 | 0.341 | 0.289 | 0.361 | yes | no | 5.27 | 44.0 (middle range) |
| DistilBERT | 3 | Cup | 0.450 | 0.124 | 0.326 | 0.326 | 0.293 | 0.157 | no | no | 5.33 | 50.0 (middle range) |
| DistilBERT | 4 | Doctor | 0.600 | 0.275 | 0.325 | 0.325 | 0.290 | 0.310 | no | no | 6.07 | 82.0 (relatively high) |
| DistilBERT | 5 | Sleep | 0.610 | 0.300 | 0.310 | 0.310 | 0.290 | 0.320 | yes | no | 6.53 | 100.0 (relatively high) |
| Phonological | 1 | Window | 0.650 | 0.289 | 0.361 | 0.361 | 0.289 | 0.361 | no | yes | 5.27 | 44.0 (middle range) |
| Phonological | 2 | Sleep | 0.610 | 0.290 | 0.320 | 0.320 | 0.290 | 0.320 | no | yes | 6.53 | 100.0 (relatively high) |
| Phonological | 3 | Doctor | 0.600 | 0.290 | 0.310 | 0.310 | 0.290 | 0.310 | no | yes | 6.07 | 82.0 (relatively high) |
| Phonological | 4 | Smell | 0.600 | 0.290 | 0.310 | 0.310 | 0.290 | 0.310 | no | yes | 5.91 | 75.0 (relatively high) |
| Phonological | 5 | Bitter | 0.010 | 0.302 | -0.292 | 0.292 | 0.302 | 0.292 | no | yes | 3.75 | 14.0 (relatively low) |

### 2025 false recognition (`CD_Raw`)

| Space | Rank | List/lure | Observed | Predicted | Residual | Abs. residual | Training mean | Mean abs. error | Better than mean | Zero slope | MGS | MGS percentile |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BAS | 1 | Bitter | 0.319 | 0.557 | -0.238 | 0.238 | 0.600 | 0.281 | yes | no | 3.75 | 14.0 (relatively low) |
| BAS | 2 | Swift | 0.341 | 0.556 | -0.215 | 0.215 | 0.599 | 0.259 | yes | no | 2.92 | 2.0 (relatively low) |
| BAS | 3 | Justice | 0.748 | 0.541 | 0.207 | 0.207 | 0.591 | 0.157 | no | no | 5.97 | 80.0 (relatively high) |
| BAS | 4 | Thief | 0.757 | 0.562 | 0.196 | 0.196 | 0.591 | 0.166 | no | no | 6.41 | 94.0 (relatively high) |
| BAS | 5 | River | 0.772 | 0.590 | 0.182 | 0.182 | 0.591 | 0.181 | no | no | 5.56 | 57.0 (middle range) |
| LSA | 1 | Bitter | 0.319 | 0.585 | -0.266 | 0.266 | 0.600 | 0.281 | yes | no | 3.75 | 14.0 (relatively low) |
| LSA | 2 | Swift | 0.341 | 0.583 | -0.242 | 0.242 | 0.599 | 0.259 | yes | no | 2.92 | 2.0 (relatively low) |
| LSA | 3 | Chair | 0.797 | 0.594 | 0.203 | 0.203 | 0.590 | 0.207 | yes | no | 5.91 | 75.0 (relatively high) |
| LSA | 4 | River | 0.772 | 0.575 | 0.197 | 0.197 | 0.591 | 0.181 | no | no | 5.56 | 57.0 (middle range) |
| LSA | 5 | Trouble | 0.384 | 0.581 | -0.197 | 0.197 | 0.598 | 0.214 | yes | no | 4.66 | 32.0 (middle range) |
| GloVe | 1 | Bitter | 0.319 | 0.565 | -0.246 | 0.246 | 0.600 | 0.281 | yes | no | 3.75 | 14.0 (relatively low) |
| GloVe | 2 | Trouble | 0.384 | 0.608 | -0.224 | 0.224 | 0.598 | 0.214 | no | no | 4.66 | 32.0 (middle range) |
| GloVe | 3 | Swift | 0.341 | 0.564 | -0.223 | 0.223 | 0.599 | 0.259 | yes | no | 2.92 | 2.0 (relatively low) |
| GloVe | 4 | Chair | 0.797 | 0.580 | 0.217 | 0.217 | 0.590 | 0.207 | no | no | 5.91 | 75.0 (relatively high) |
| GloVe | 5 | Thief | 0.757 | 0.561 | 0.196 | 0.196 | 0.591 | 0.166 | no | no | 6.41 | 94.0 (relatively high) |
| DistilBERT | 1 | Bitter | 0.319 | 0.612 | -0.293 | 0.293 | 0.600 | 0.281 | no | no | 3.75 | 14.0 (relatively low) |
| DistilBERT | 2 | Chair | 0.797 | 0.551 | 0.246 | 0.246 | 0.590 | 0.207 | no | no | 5.91 | 75.0 (relatively high) |
| DistilBERT | 3 | Trouble | 0.384 | 0.601 | -0.217 | 0.217 | 0.598 | 0.214 | no | no | 4.66 | 32.0 (middle range) |
| DistilBERT | 4 | Swift | 0.341 | 0.551 | -0.210 | 0.210 | 0.599 | 0.259 | yes | no | 2.92 | 2.0 (relatively low) |
| DistilBERT | 5 | Flag | 0.710 | 0.544 | 0.166 | 0.166 | 0.592 | 0.118 | no | no | 5.83 | 72.0 (middle range) |
| Phonological | 1 | Bitter | 0.319 | 0.600 | -0.281 | 0.281 | 0.600 | 0.281 | no | yes | 3.75 | 14.0 (relatively low) |
| Phonological | 2 | Swift | 0.341 | 0.599 | -0.259 | 0.259 | 0.599 | 0.259 | no | yes | 2.92 | 2.0 (relatively low) |
| Phonological | 3 | Trouble | 0.384 | 0.598 | -0.214 | 0.214 | 0.598 | 0.214 | no | yes | 4.66 | 32.0 (middle range) |
| Phonological | 4 | Chair | 0.797 | 0.590 | 0.207 | 0.207 | 0.590 | 0.207 | no | yes | 5.91 | 75.0 (relatively high) |
| Phonological | 5 | Mutton | 0.399 | 0.598 | -0.200 | 0.200 | 0.598 | 0.200 | no | yes | 5.78 | 66.0 (middle range) |

Zero-slope folds predict the held-out fold's training mean exactly. Nonzero fallback counts were: 2001 false recall Phonological: 50/51; 2025 false recognition (CD_Raw) Phonological: 51/51. Large errors in these rows diagnose failure of the intercept-only fallback, not a phonological or other representation-specific mechanism.

## Exploratory gist–residual correlations

Each correlation uses all 51 eligible lists, not only the selected worst five. Intervals are 95% nonparametric percentile intervals from 10,000 shared list resamples with replacement, NumPy PCG64 seed 13001, and linear 2.5th/97.5th percentiles. The bootstrap conditions on the completed held-out predictions and does not refit calibration. Intervals are pointwise and not multiplicity-adjusted.

| Outcome | Space | Residual | Spearman rho [95% CI] | N | Undefined draws |
| --- | --- | --- | --- | --- | --- |
| 2001 false recall | BAS | signed | 0.056 [-0.215, 0.319] | 51 | 0 |
| 2001 false recall | BAS | absolute | 0.092 [-0.196, 0.375] | 51 | 0 |
| 2001 false recall | GloVe | signed | 0.276 [0.002, 0.519] | 51 | 0 |
| 2001 false recall | GloVe | absolute | -0.026 [-0.322, 0.278] | 51 | 0 |
| 2001 false recall | LSA | signed | 0.242 [-0.029, 0.490] | 51 | 0 |
| 2001 false recall | LSA | absolute | 0.003 [-0.287, 0.292] | 51 | 0 |
| 2001 false recall | Phonological | signed | 0.309 [0.052, 0.539] | 51 | 0 |
| 2001 false recall | Phonological | absolute | -0.008 [-0.291, 0.284] | 51 | 0 |
| 2001 false recall | DistilBERT | signed | 0.252 [-0.018, 0.500] | 51 | 0 |
| 2001 false recall | DistilBERT | absolute | -0.000 [-0.295, 0.293] | 51 | 0 |
| 2025 false recognition (CD_Raw) | BAS | signed | 0.243 [-0.048, 0.496] | 51 | 0 |
| 2025 false recognition (CD_Raw) | BAS | absolute | 0.174 [-0.135, 0.473] | 51 | 0 |
| 2025 false recognition (CD_Raw) | GloVe | signed | 0.325 [0.044, 0.560] | 51 | 0 |
| 2025 false recognition (CD_Raw) | GloVe | absolute | 0.033 [-0.264, 0.328] | 51 | 0 |
| 2025 false recognition (CD_Raw) | LSA | signed | 0.294 [0.017, 0.532] | 51 | 0 |
| 2025 false recognition (CD_Raw) | LSA | absolute | 0.077 [-0.232, 0.381] | 51 | 0 |
| 2025 false recognition (CD_Raw) | Phonological | signed | 0.446 [0.207, 0.635] | 51 | 0 |
| 2025 false recognition (CD_Raw) | Phonological | absolute | 0.002 [-0.308, 0.316] | 51 | 0 |
| 2025 false recognition (CD_Raw) | DistilBERT | signed | 0.306 [0.025, 0.547] | 51 | 0 |
| 2025 false recognition (CD_Raw) | DistilBERT | absolute | -0.034 [-0.331, 0.274] | 51 | 0 |

All ten signed-residual point estimates were positive. Pointwise intervals were entirely above zero for 2001 false recall GloVe, 2001 false recall Phonological, 2025 false recognition (CD_Raw) GloVe, 2025 false recognition (CD_Raw) LSA, 2025 false recognition (CD_Raw) Phonological, 2025 false recognition (CD_Raw) DistilBERT; the phonological entries in that set are dominated by training-mean fallback and must not be interpreted as phonological evidence. Every absolute-residual interval included zero. The verified ratings therefore offer a plausible descriptive account of systematic underprediction for some space/outcome combinations, especially 2025 recognition, but not a general account of which lists are difficult to predict.

These are exploratory list-level associations and do not support causal claims. The 2025 gist ratings and 2001 recall rates come from different participant samples and years; the 2025 recognition norms and gist ratings also came from separate studies and participant samples within Chang et al. Correlation with signed residual asks whether higher gist accompanies systematic underprediction (positive rho) or overprediction (negative rho); correlation with absolute residual asks whether higher gist accompanies greater prediction difficulty regardless of sign.

## Repeated and divergent errors

Lists appearing in at least two space-specific worst-five sets:

| Outcome | List/lure | Worst-five count | Spaces | Mean abs. residual |
| --- | --- | --- | --- | --- |
| 2001 false recall | Window | 4 | GloVe, LSA, Phonological, DistilBERT | 0.357 |
| 2001 false recall | Sleep | 4 | GloVe, LSA, Phonological, DistilBERT | 0.320 |
| 2001 false recall | Whiskey | 3 | GloVe, LSA, DistilBERT | 0.408 |
| 2001 false recall | Doctor | 2 | Phonological, DistilBERT | 0.318 |
| 2001 false recall | Smell | 2 | LSA, Phonological | 0.314 |
| 2025 false recognition (CD_Raw) | Bitter | 5 | BAS, GloVe, LSA, Phonological, DistilBERT | 0.265 |
| 2025 false recognition (CD_Raw) | Swift | 5 | BAS, GloVe, LSA, Phonological, DistilBERT | 0.230 |
| 2025 false recognition (CD_Raw) | Chair | 4 | GloVe, LSA, Phonological, DistilBERT | 0.218 |
| 2025 false recognition (CD_Raw) | Trouble | 4 | GloVe, LSA, Phonological, DistilBERT | 0.213 |
| 2025 false recognition (CD_Raw) | Thief | 2 | BAS, GloVe | 0.196 |
| 2025 false recognition (CD_Raw) | River | 2 | BAS, LSA | 0.190 |

The five largest across-space residual ranges for each outcome show cases where representations disagree most:

| Outcome | List/lure | Residual range | Most negative | Most positive |
| --- | --- | --- | --- | --- |
| 2001 false recall | Sleep | 0.453 | BAS -0.106 | GloVe 0.347 |
| 2001 false recall | Whiskey | 0.344 | LSA -0.514 | BAS -0.170 |
| 2001 false recall | Spider | 0.297 | BAS -0.177 | DistilBERT 0.120 |
| 2001 false recall | Car | 0.257 | BAS -0.201 | LSA 0.056 |
| 2001 false recall | Cold | 0.257 | BAS -0.110 | Phonological 0.147 |
| 2025 false recognition (CD_Raw) | Sleep | 0.223 | BAS -0.061 | GloVe 0.163 |
| 2025 false recognition (CD_Raw) | Whiskey | 0.188 | LSA -0.102 | BAS 0.086 |
| 2025 false recognition (CD_Raw) | Spider | 0.182 | BAS -0.172 | DistilBERT 0.009 |
| 2025 false recognition (CD_Raw) | Cup | 0.179 | Phonological -0.081 | DistilBERT 0.097 |
| 2025 false recognition (CD_Raw) | Music | 0.177 | LSA -0.195 | BAS -0.019 |

## Discussion examples

The following examples were selected because they had repeated worst-five errors or especially large across-space disagreement. They illustrate limitations of the fixed models; selection on large errors means they do not independently confirm a new hypothesis. “Observed” statements report the table, words, and verified rating; “plausible” statements are descriptive possibilities, not evidence about participant strategies or psychological mechanisms.

- **Window — 2001 false recall.** The critical lure is *Window*; the studied words are door, glass, pane, shade, ledge, sill, house, open, curtain, frame, view, breeze, sash, screen, shutter. The observed rate was 0.650. Predictions ranged from LSA 0.281 (residual +0.369) to BAS 0.434 (residual +0.216). MGS was 5.27, percentile 44.0 (middle range). Its middle-range gist rating does not offer a clear high-versus-low explanation for the error. Zero-slope fallback applies to Phonological; that error is a training-mean error and is not evidence for a phonological mechanism.
- **Sleep — 2001 false recall.** The critical lure is *Sleep*; the studied words are bed, rest, awake, tired, dream, wake, snooze, blanket, doze, slumber, snore, nap, peace, yawn, drowsy. The observed rate was 0.610. Predictions ranged from GloVe 0.263 (residual +0.347) to BAS 0.716 (residual -0.106). MGS was 6.53, percentile 100.0 (relatively high). The high gist rating is descriptively consistent with underprediction by most spaces, so omitted list-level semantic cohesion is one plausible issue. Zero-slope fallback applies to Phonological; that error is a training-mean error and is not evidence for a phonological mechanism.
- **Bitter — 2025 false recognition (CD_Raw).** The critical lure is *Bitter*; the studied words are sweet, sour, taste, chocolate, rice, cold, lemon, angry, hard, mad, acid, almonds, herbs, grape, fruit. The observed rate was 0.319. Predictions ranged from BAS 0.557 (residual -0.238) to DistilBERT 0.612 (residual -0.293). MGS was 3.75, percentile 14.0 (relatively low). The low gist rating is descriptively consistent with overprediction by most spaces, although the residuals cannot identify why. Zero-slope fallback applies to Phonological; that error is a training-mean error and is not evidence for a phonological mechanism.
- **Whiskey — 2025 false recognition (CD_Raw).** The critical lure is *Whiskey*; the studied words are drink, drunk, beer, liquor, gin, bottles, alcohol, rye, glass, wine, rum, bourbon, evil, bar, scotch. The observed rate was 0.632. Predictions ranged from BAS 0.546 (residual +0.086) to LSA 0.734 (residual -0.102). MGS was 6.28, percentile 90.0 (relatively high). The gist level does not align with the dominant residual direction, so gist alone does not explain this case. Zero-slope fallback applies to Phonological; that error is a training-mean error and is not evidence for a phonological mechanism.

## Limitations

This is a post hoc diagnostic of 51 published DRM lists. Worst-five selection exaggerates apparent extremity and should not be used for confirmatory inference, tuning, list exclusion, or redefining a representation. LOOCV training sets overlap, and the simple list bootstrap omits calibration-refitting, representation, criterion, and participant-level uncertainty. The gist measure describes perceived within-list semantic relatedness, but a residual can also reflect calibration, criterion sampling, association structure, lexical coverage, or other unmeasured list properties. In particular, phonological zero-slope residuals mostly compare outcomes with the training mean and cannot establish a phonological mechanism. The analysis does not observe participant strategies, trial-level false-memory responses, or causal effects of gist.

## Blocked comparisons

No requested gist comparison is blocked: the documented `MGS` field is genuine, complete, and matched for all 51 eligible lists. There is no second documented gist measure in the verified 2025 criterion data, so no additional gist-measure comparison is reported. Association-strength, semantic-similarity, and recognition fields are intentionally not substituted as exploratory gist measures.

## Reproduction

Run `.venv/bin/python -m experiments.residual_analysis`. The runner validates source manifests and saved-prediction hashes, recomputes coverage, verifies joins and arithmetic, ranks errors, bootstraps the exploratory correlations, and writes `results/item_level.csv` plus this note. It never recreates the removed website-notification workflow.
