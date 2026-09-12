# Similarity-Weighting Feasibility Experiment

This directory is an isolated exploratory analysis. It does not alter the proposal, roadmap, core question, production analysis, or source data.

## Availability audit

The real Chang et al. (2025) 55-list supplementary workbook contains:

- Roediger et al. (2001) false recall for all 55 lists;
- Roediger et al. (2001) false recognition after prior recall for all 55 lists;
- 2025 false recognition measured without prior recall for all 55 lists (raw and bias-corrected);
- Nelson-norm mean BAS (`MBAS`) and FAS (`MFAS`) for all 55 lists;
- De Deyne-norm mean BAS (`MBAS_new`) for all 55 lists.

The 2025 primary recognition criterion is `CD_BiasCorrected`, the bias-corrected critical-lure acceptance rate collected without prior recall. The 2001 false-recognition measure is secondary.

## Included and excluded spaces

Included spaces are `bas_nelson`, `fas_nelson`, and `bas_dedeyne`. The unchanged global-matching activation is the sum of critical-lure-to-studied-item similarity across the 15-word list. Because the workbook supplies list means, activation is `15 * mean`; the constant factor is immaterial after fold-specific calibration.

`DSM_SSim` is excluded because the source notebook defines it as frequency-weighted pairwise similarity **among studied words**, not critical-lure-to-list similarity. Treating it as lure activation would silently change the memory equation. It is also missing for four lists. `MGS` is excluded because it is a human gist rating, not a similarity representation. The Google News vectors referenced by the source notebook are absent, and no transformer lure-to-list or phonological score table is present. Consequently, the requested BAS+transformer diagnostic cannot be produced honestly.

## Fixed modeling choices

- **Memory rule:** summed similarity; identical for every included space.
- **Normalization:** column-wise z-score using the current training fold only (`ddof=0`). Held-out values never affect means or scales.
- **Calibration:** one fixed affine least-squares mapping from activation to outcome, fit on training data only. Its structure is unchanged across spaces and mixtures.
- **Single-space evaluation:** leave-one-list-out cross-validation (LOOCV).
- **Pairwise selection:** nested LOOCV. For each outer held-out list, alpha is selected from `0.00, 0.05, ..., 1.00` by inner LOOCV RMSE on the remaining 54 lists. Alpha is then frozen before the outer prediction.
- **Multi-space selection:** within every outer fold, SLSQP minimizes inner-LOOCV RMSE under nonnegative weights summing to one. Only similarity weights vary.
- **Loss:** RMSE for alpha/weight selection. Pearson, Spearman, MAE, and RMSE are reported on outer predictions.
- **Missing data:** no imputation and no fabricated values. The run stops if any required included value is missing.
- **Randomness:** NumPy seed `20250818`; bootstrap defaults to 2,000 paired resamples and permutation to 10 complete nested shuffles.
- **Outcome separation:** recall and both recognition targets are fit independently and never combined.

The bootstrap resamples the already honest outer-fold prediction pairs, which measures uncertainty in held-out performance. Weight uncertainty resamples the 55 outer-fold learned weights. The influence diagnostic removes one or two observations from evaluation of the fixed outer predictions; it does not refit models post hoc.

## Run

Use an environment containing the root scientific dependencies plus `openpyxl`:

```bash
python experiments/weighting_feasibility/run_feasibility.py
```

For a quick deterministic verification:

```bash
python experiments/weighting_feasibility/run_feasibility.py --bootstrap 100 --permutations 2
```

All generated files stay in this directory. Raw workbooks are read-only inputs.
