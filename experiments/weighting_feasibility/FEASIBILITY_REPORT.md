# Similarity-Weighting Feasibility Report

> Exploratory analysis only. This is not confirmatory evidence and does not change the project proposal.

## Data and scope

The 55-list workbook supplies 2001 false recall, 2001 false recognition after recall, and 2025 false recognition collected without prior recall. The primary 2025 target is the workbook's bias-corrected critical-lure acceptance rate. Three association-derived lure-to-list spaces were runnable: Nelson MBAS, Nelson MFAS, and De Deyne MBAS. The fixed activation is the sum across 15 studied words (15 times the supplied list mean).

The workbook's `DSM_SSim` was excluded because it is similarity among studied words rather than critical-lure-to-list similarity, so substituting it would change the memory equation. Human gist ratings were also excluded. No transformer, static lure-to-list embedding, or phonological activation file/model was available, so no BAS+transformer figure was fabricated.

## Pairwise sweep result

- **recall_2001:** best pair was `bas_nelson` + `bas_dedeyne` (RMSE 0.1309); mean selected alpha on `bas_nelson` was 1.00, an endpoint.
- **recognition_2025_unconfounded:** best pair was `bas_nelson` + `bas_dedeyne` (RMSE 0.0880); mean selected alpha on `bas_nelson` was 1.00, an endpoint.
- **recognition_2001_prior_recall:** best pair was `bas_nelson` + `bas_dedeyne` (RMSE 0.1708); mean selected alpha on `bas_nelson` was 1.00, an endpoint.

Across the primary recall and 2025 recognition targets, the best pair selected 100% Nelson BAS. Thus the pair sweep ties the best endpoint rather than demonstrating useful combination.

## 1. Does weighting improve held-out prediction?

- **recall_2001:** mean inner training-list CV improvement was +0.0008 RMSE. Best held-out single = `bas_nelson`; held-out RMSE 0.1309 vs mixture 0.1333 (improvement -0.0023).
- **recognition_2025_unconfounded:** mean inner training-list CV improvement was +0.0008 RMSE. Best held-out single = `bas_nelson`; held-out RMSE 0.0880 vs mixture 0.0889 (improvement -0.0009).
- **recognition_2001_prior_recall:** mean inner training-list CV improvement was +0.0014 RMSE. Best held-out single = `bas_nelson`; held-out RMSE 0.1707 vs mixture 0.1745 (improvement -0.0038).

Weights improved the inner training-list cross-validation objective in some folds, but the statements above use only predictions for lists excluded from every fitting and selection step. Held-out results are the decision criterion.

## 2. How large is the improvement?

- **recall_2001:** RMSE change = +0.0023 (-1.8% improvement); MAE change = +0.0016 (-1.5% improvement); Pearson change = -0.012; Spearman change = -0.011.
- **recognition_2025_unconfounded:** RMSE change = +0.0009 (-1.0% improvement); MAE change = +0.0008 (-1.1% improvement); Pearson change = -0.014; Spearman change = -0.004.
- **recognition_2001_prior_recall:** RMSE change = +0.0038 (-2.2% improvement); MAE change = +0.0048 (-3.7% improvement); Pearson change = -0.040; Spearman change = +0.010.

Bootstrap 95% intervals are in `results/bootstrap_uncertainty.csv`; intervals crossing zero do not support a reliable advantage.

## 3. Are the learned weights stable?

- **recall_2001:** bas_nelson: mean 0.91, SD 0.02, IQR 0.01, near-zero 0%; fas_nelson: mean 0.09, SD 0.02, IQR 0.01, near-zero 0%; bas_dedeyne: mean 0.00, SD 0.00, IQR 0.00, near-zero 100%.
- **recognition_2025_unconfounded:** bas_nelson: mean 0.82, SD 0.02, IQR 0.02, near-zero 0%; fas_nelson: mean 0.18, SD 0.02, IQR 0.02, near-zero 0%; bas_dedeyne: mean 0.00, SD 0.00, IQR 0.00, near-zero 100%.
- **recognition_2001_prior_recall:** bas_nelson: mean 0.80, SD 0.04, IQR 0.02, near-zero 0%; fas_nelson: mean 0.20, SD 0.03, IQR 0.02, near-zero 0%; bas_dedeyne: mean 0.00, SD 0.01, IQR 0.00, near-zero 96%.

Large SD/IQR values or frequent boundary weights mean that nearly identical training sets chose substantially different mixtures.

## 4. Are the weights scientifically interpretable?

Interpretation is limited because all three runnable spaces are association-derived; this is not yet a clean association-versus-distributional comparison. A stable, substantial BAS weight can still be noted, but unstable fold weights should not be given a strong theoretical meaning.

## 5. Do recall and recognition prefer different mixtures?

- `bas_dedeyne` mean weight: recall 0.00; 2025 recognition 0.00; 2001 recognition 0.00.
- `bas_nelson` mean weight: recall 0.91; 2025 recognition 0.82; 2001 recognition 0.80.
- `fas_nelson` mean weight: recall 0.09; 2025 recognition 0.18; 2001 recognition 0.20.

## 6. Is improvement driven by a small number of lists?

- **recall_2001:** the largest evaluation change came from removing `king;rubber`; RMSE improvement changed from -0.0023 to +0.0006.
- **recognition_2025_unconfounded:** the largest evaluation change came from removing `bitter;rubber`; RMSE improvement changed from -0.0009 to +0.0007.
- **recognition_2001_prior_recall:** the largest evaluation change came from removing `king;rubber`; RMSE improvement changed from -0.0038 to -0.0004.

The full ranked diagnostic is in `results/influential_lists.csv`. It evaluates influence on the fixed out-of-fold predictions, so it does not conceal post-hoc refitting.

## 7. Is optimization promising or mostly overfitting?

**NOT PROMISING YET** — the optimized mixture does not beat the best individual space on held-out RMSE; training-list flexibility therefore looks like overfitting.

Permutation results are in `results/permutation_check.csv`; a null-at-least-real fraction near or above 0.05 is another warning that the apparent gain is not exceptional.

## Most informative next experiment

Compute one preregistered transformer critical-lure-to-each-studied-word similarity score for all 55 lists, aggregate it with the identical summed-similarity rule, and rerun the frozen BAS+transformer alpha sweep. That directly tests the theoretically important complementarity claim without expanding the optimizer.
