# Similarity-combination experiment: Week 3 diagnostics

## Scope and verification

Week 3 is a diagnostic explanation of the four fixed Week 2 combinations. The
frozen Week 1 input SHA-256 was verified as
`cd8b905103fcb8401479d2666f640f3715ed033b2dbbd18c34a6bbcc76a2fc93`. Every Week 2 output hash passed, and all 16 saved
RMSE/MAE rows plus all 16 component differences reproduced exactly before the
diagnostic calculations. No model was refit, no prediction was clipped, no list
was removed, and no weight or pair was added or optimized.

`week2_bootstrap_rmse_differences.csv` is a byte-identical copy of the original
10,000-resample, seed-20261029 paired bootstrap table. Differences remain hybrid
RMSE minus component RMSE, so negative values favor the hybrid.

## Error complementarity

Signed error is prediction minus observed rate. Population covariance uses
division by N=51 so that the error-moment identities align exactly with mean
squared error. Opposite-direction errors require a strictly negative product;
an exact zero is reported separately. Error correlation describes co-movement,
but averaging also depends on each model's bias, error variance and magnitude,
and the error cross-product. For each pair,
`MSE(average) = [MSE(A) + MSE(B) + 2 mean(error_A × error_B)] / 4`.
The maximum absolute numerical residual across all stored moment identities was
6.94e-18.

| outcome | pair | error r | error covariance | opposite n | opposite fraction |
| --- | --- | --- | --- | --- | --- |
| False recognition (2025 CD_Raw) | BAS + DistilBERT | 0.7946 | 0.0098 | 8 | 0.1569 |
| False recognition (2025 CD_Raw) | BAS + GloVe | 0.8650 | 0.0113 | 5 | 0.0980 |
| False recognition (2025 CD_Raw) | DistilBERT + GloVe | 0.9192 | 0.0120 | 7 | 0.1373 |
| False recognition (2025 CD_Raw) | BAS + LSA | 0.8639 | 0.0117 | 7 | 0.1373 |
| False recall (2001) | BAS + DistilBERT | 0.7665 | 0.0225 | 5 | 0.0980 |
| False recall (2001) | BAS + GloVe | 0.7781 | 0.0226 | 5 | 0.0980 |
| False recall (2001) | DistilBERT + GloVe | 0.9840 | 0.0363 | 4 | 0.0784 |
| False recall (2001) | BAS + LSA | 0.7659 | 0.0231 | 6 | 0.1176 |

Across the four prespecified pairs, the descriptive correlation between pair
error correlation and RMSE benefit versus the better component was
-0.873
for recognition and
0.980
for recall. With only four pairs per outcome these values are unstable diagnostics,
not evidence that error correlation alone predicts ensemble performance.

## BAS + DistilBERT recognition diagnostic

List categories compare the hybrid squared error with each component on the
same list:

| category | lists |
| --- | --- |
| improves_only_vs_distilbert | 23 |
| improves_only_vs_bas | 22 |
| improves_on_both | 6 |

Lists where averaging improved on both: Cold, Cup, Doctor, Fruit, Sleep, Whiskey.

| list | observed | BAS predicted | DistilBERT predicted | hybrid predicted | reduction vs BAS | reduction vs DistilBERT |
| --- | --- | --- | --- | --- | --- | --- |
| Cold | 0.6753 | 0.7059 | 0.6252 | 0.6656 | 0.0008 | 0.0024 |
| Cup | 0.5145 | 0.5744 | 0.4173 | 0.4958 | 0.0032 | 0.0091 |
| Doctor | 0.6296 | 0.6632 | 0.5724 | 0.6178 | 0.0010 | 0.0031 |
| Fruit | 0.5630 | 0.6089 | 0.5406 | 0.5748 | 0.0020 | 0.0004 |
| Sleep | 0.7246 | 0.7852 | 0.6080 | 0.6966 | 0.0029 | 0.0128 |
| Whiskey | 0.6320 | 0.5457 | 0.7275 | 0.6366 | 0.0074 | 0.0091 |

Lists where averaging was worse than both or tied: None.

None.

Because a 50/50 prediction lies between its two component predictions, its
absolute error cannot exceed both component absolute errors on the same list;
the observed count of zero is therefore a geometric property of averaging, not
evidence selected after inspecting outcomes.

Largest changes versus BAS:

| direction | list_id | observed | BAS predicted | DistilBERT predicted | hybrid predicted | squared-error reduction |
| --- | --- | --- | --- | --- | --- | --- |
| largest reduction | Spider | 0.5434 | 0.7157 | 0.5340 | 0.6249 | 0.0230 |
| largest reduction | Trash | 0.7319 | 0.5668 | 0.7309 | 0.6488 | 0.0204 |
| largest reduction | Justice | 0.7481 | 0.5412 | 0.6251 | 0.5831 | 0.0156 |
| largest reduction | Smoke | 0.7621 | 0.5846 | 0.6581 | 0.6214 | 0.0117 |
| largest reduction | Thief | 0.7575 | 0.5615 | 0.6252 | 0.5934 | 0.0115 |
| largest increase | Chair | 0.7971 | 0.6780 | 0.5508 | 0.6144 | -0.0192 |
| largest increase | Bitter | 0.3188 | 0.5565 | 0.6118 | 0.5842 | -0.0139 |
| largest increase | Trouble | 0.3841 | 0.5540 | 0.6010 | 0.5775 | -0.0085 |
| largest increase | Flag | 0.7101 | 0.5850 | 0.5438 | 0.5644 | -0.0056 |
| largest increase | Needle | 0.7391 | 0.6255 | 0.5831 | 0.6043 | -0.0053 |

Largest changes versus DistilBERT:

| direction | list_id | observed | BAS predicted | DistilBERT predicted | hybrid predicted | squared-error reduction |
| --- | --- | --- | --- | --- | --- | --- |
| largest reduction | Chair | 0.7971 | 0.6780 | 0.5508 | 0.6144 | 0.0273 |
| largest reduction | Bitter | 0.3188 | 0.5565 | 0.6118 | 0.5842 | 0.0154 |
| largest reduction | Sleep | 0.7246 | 0.7852 | 0.6080 | 0.6966 | 0.0128 |
| largest reduction | Trouble | 0.3841 | 0.5540 | 0.6010 | 0.5775 | 0.0096 |
| largest reduction | Cup | 0.5145 | 0.5744 | 0.4173 | 0.4958 | 0.0091 |
| largest increase | Justice | 0.7481 | 0.5412 | 0.6251 | 0.5831 | -0.0121 |
| largest increase | Thief | 0.7575 | 0.5615 | 0.6252 | 0.5934 | -0.0094 |
| largest increase | Smoke | 0.7621 | 0.5846 | 0.6581 | 0.6214 | -0.0090 |
| largest increase | River | 0.7721 | 0.5901 | 0.6430 | 0.6166 | -0.0075 |
| largest increase | Trash | 0.7319 | 0.5668 | 0.7309 | 0.6488 | -0.0069 |

The concentration summary below uses positive per-list squared-error reductions;
it does not exclude any list from the primary comparison.

| component | component_label | net_squared_error_reduction | positive_squared_error_reduction | negative_squared_error_reduction | lists_helped_count | lists_hurt_count | largest_help_list | largest_help | largest_harm_list | largest_harm | top_1_share_of_positive_reduction | top_3_share_of_positive_reduction | top_5_share_of_positive_reduction | lists_for_50_percent_positive_reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bas | BAS | 0.0661 | 0.1506 | -0.0844 | 28 | 23 | Spider | 0.0230 | Chair | -0.0192 | 0.1531 | 0.3920 | 0.5458 | 5 |
| distilbert | DistilBERT | 0.0637 | 0.1484 | -0.0846 | 29 | 22 | Chair | 0.0273 | Justice | -0.0121 | 0.1839 | 0.3743 | 0.5006 | 5 |

The five largest positive list contributions account for
54.6%
of all positive squared-error reduction versus BAS and
50.1%
versus DistilBERT. The single largest contribution accounts for
15.3%
and
18.4%,
respectively. The point improvement is therefore meaningfully concentrated in
a small group of lists, but it is not driven by only one list; five lists are
needed to reach half of the positive reduction for each component, and harmful
list contributions offset part of those gains.

## Recognition versus recall

For recognition, BAS and DistilBERT had the lowest individual RMSEs and their
average had lower point RMSE than either, although both Week 2 paired intervals
included zero. For recall, BAS had much smaller errors than the other individual
models. Averaging BAS with DistilBERT, GloVe, or LSA reduced error relative to
the weaker component but diluted BAS's stronger predictions, producing higher
point RMSE than BAS. The pair tables quantify how bias, variance, covariance,
opposite-direction errors, and list-level help/harm counts differ by outcome.

## Original Week 2 uncertainty

| outcome | hybrid | component | RMSE difference | 95% lower | 95% upper |
| --- | --- | --- | --- | --- | --- |
| false_recognition_2025 | BAS + DistilBERT | BAS | -0.0060 | -0.0152 | 0.0026 |
| false_recognition_2025 | BAS + DistilBERT | DistilBERT | -0.0058 | -0.0136 | 0.0025 |
| false_recognition_2025 | BAS + GloVe | BAS | -0.0010 | -0.0082 | 0.0057 |
| false_recognition_2025 | BAS + GloVe | GloVe | -0.0068 | -0.0138 | 0.0000 |
| false_recognition_2025 | DistilBERT + GloVe | DistilBERT | 0.0007 | -0.0048 | 0.0065 |
| false_recognition_2025 | DistilBERT + GloVe | GloVe | -0.0053 | -0.0109 | 0.0001 |
| false_recognition_2025 | BAS + LSA | BAS | 0.0011 | -0.0056 | 0.0073 |
| false_recognition_2025 | BAS + LSA | LSA | -0.0091 | -0.0161 | -0.0022 |
| false_recall_2001 | BAS + DistilBERT | BAS | 0.0101 | -0.0049 | 0.0251 |
| false_recall_2001 | BAS + DistilBERT | DistilBERT | -0.0306 | -0.0457 | -0.0147 |
| false_recall_2001 | BAS + GloVe | BAS | 0.0099 | -0.0040 | 0.0235 |
| false_recall_2001 | BAS + GloVe | GloVe | -0.0293 | -0.0450 | -0.0140 |
| false_recall_2001 | DistilBERT + GloVe | DistilBERT | -0.0015 | -0.0076 | 0.0041 |
| false_recall_2001 | DistilBERT + GloVe | GloVe | -0.0000 | -0.0053 | 0.0058 |
| false_recall_2001 | BAS + LSA | BAS | 0.0127 | -0.0039 | 0.0303 |
| false_recall_2001 | BAS + LSA | LSA | -0.0334 | -0.0508 | -0.0157 |

These percentile intervals are unadjusted across planned comparisons and
condition on fixed held-out predictions. They do not refit calibration or
capture participant-level uncertainty.

## Figures and calculations

- `recognition_individual_hybrid_rmse`: saved Week 2 RMSE for all four individuals and hybrids; primary outcome.
- `recall_individual_hybrid_rmse`: the same calculation for the secondary outcome.
- `recognition_bas_distilbert_signed_errors`: list-level BAS error versus DistilBERT error; color is the hybrid help/harm category.
- `recognition_bas_distilbert_squared_error_reduction`: component squared error minus hybrid squared error for each list; positive favors the hybrid.

Each figure is saved as deterministic 300-dpi PNG and editable SVG. Every plotted
value appears in `week2_metric_verification.csv`, `list_level_errors.csv`, or
`bas_distilbert_recognition_lists.csv`.

## Limitations

All list-level findings are diagnostic. There are only 51 published lists,
leave-one-list-out training sets overlap heavily, model errors and pairs are
dependent, and multiple comparisons are unadjusted. Large per-list changes may
be influential without being errors or grounds for exclusion. These analyses
do not establish a biological memory mechanism or a uniquely superior model.

## Reproduction

```text
.venv/bin/python -m experiments.similarity_combination_week3
```
