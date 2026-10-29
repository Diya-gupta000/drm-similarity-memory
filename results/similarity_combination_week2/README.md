# Similarity-combination experiment: Week 2 results

## Methods

The frozen Week 1 input SHA-256 was verified before calculation. For each of
the 51 lists and each outcome, each hybrid is exactly the arithmetic mean of
its two calibrated out-of-fold component predictions. No raw similarity was
averaged, no new calibration was fitted, no prediction was clipped, and no
weight or model pair was selected from the outcomes.

RMSE is primary and MAE is supplementary. Paired uncertainty uses 10,000
nonparametric list resamples from NumPy `default_rng` (PCG64), seed 20261029.
The same list-index matrix is used for every model comparison, and calibrations
are not refitted. Differences are hybrid RMSE minus component RMSE; negative
values favor the hybrid.

## Findings summary

Across the 16 planned outcome-by-hybrid-by-component comparisons, 4 paired percentile interval(s) were wholly below zero, 0 were wholly above zero, and 12 included zero. These are descriptive, unadjusted intervals over 51 published lists; they do not establish a uniquely superior representation or participant-level effect.

## False recognition (2025 CD_Raw)

### Individual and hybrid accuracy

| model | type | N | RMSE | MAE |
| --- | --- | --- | --- | --- |
| BAS | individual | 51 | 0.111430 | 0.093756 |
| DistilBERT | individual | 51 | 0.111217 | 0.093373 |
| GloVe | individual | 51 | 0.117179 | 0.095562 |
| LSA | individual | 51 | 0.121583 | 0.103984 |
| BAS + DistilBERT | hybrid | 51 | 0.105450 | 0.087514 |
| BAS + GloVe | hybrid | 51 | 0.110382 | 0.092287 |
| DistilBERT + GloVe | hybrid | 51 | 0.111870 | 0.092316 |
| BAS + LSA | hybrid | 51 | 0.112481 | 0.094666 |

### Paired RMSE comparisons

| hybrid | component | RMSE difference | 95% CI lower | 95% CI upper |
| --- | --- | --- | --- | --- |
| BAS + DistilBERT | BAS | -0.005980 | -0.015172 | 0.002626 |
| BAS + DistilBERT | DistilBERT | -0.005767 | -0.013633 | 0.002475 |
| BAS + GloVe | BAS | -0.001048 | -0.008159 | 0.005658 |
| BAS + GloVe | GloVe | -0.006797 | -0.013791 | 0.000043 |
| DistilBERT + GloVe | DistilBERT | 0.000653 | -0.004837 | 0.006507 |
| DistilBERT + GloVe | GloVe | -0.005309 | -0.010946 | 0.000129 |
| BAS + LSA | BAS | 0.001050 | -0.005598 | 0.007301 |
| BAS + LSA | LSA | -0.009102 | -0.016121 | -0.002230 |

## False recall (2001)

### Individual and hybrid accuracy

| model | type | N | RMSE | MAE |
| --- | --- | --- | --- | --- |
| BAS | individual | 51 | 0.152068 | 0.129245 |
| DistilBERT | individual | 51 | 0.192746 | 0.161473 |
| GloVe | individual | 51 | 0.191298 | 0.162486 |
| LSA | individual | 51 | 0.198166 | 0.165909 |
| BAS + DistilBERT | hybrid | 51 | 0.162179 | 0.138267 |
| BAS + GloVe | hybrid | 51 | 0.162009 | 0.138073 |
| DistilBERT + GloVe | hybrid | 51 | 0.191250 | 0.161481 |
| BAS + LSA | hybrid | 51 | 0.164741 | 0.139611 |

### Paired RMSE comparisons

| hybrid | component | RMSE difference | 95% CI lower | 95% CI upper |
| --- | --- | --- | --- | --- |
| BAS + DistilBERT | BAS | 0.010110 | -0.004893 | 0.025145 |
| BAS + DistilBERT | DistilBERT | -0.030567 | -0.045740 | -0.014736 |
| BAS + GloVe | BAS | 0.009940 | -0.003966 | 0.023511 |
| BAS + GloVe | GloVe | -0.029289 | -0.044953 | -0.013980 |
| DistilBERT + GloVe | DistilBERT | -0.001496 | -0.007611 | 0.004082 |
| DistilBERT + GloVe | GloVe | -0.000048 | -0.005299 | 0.005847 |
| BAS + LSA | BAS | 0.012672 | -0.003934 | 0.030267 |
| BAS + LSA | LSA | -0.033426 | -0.050802 | -0.015705 |

## Files and reproduction

- `hybrid_predictions.csv`: list-level component and 50/50 hybrid predictions.
- `performance.csv`: individual and hybrid RMSE/MAE.
- `component_comparisons.csv`: point differences versus both components.
- `bootstrap_rmse_differences.csv`: all paired RMSE intervals.
- `provenance.json`: frozen-input, code, resample-index, and output hashes.

```text
.venv/bin/python -m experiments.similarity_combination_week2
```

The bootstrap conditions on completed out-of-fold predictions. Overlapping
LOOCV training sets, multiple planned comparisons, and the absence of
participant-level resampling limit inference.
