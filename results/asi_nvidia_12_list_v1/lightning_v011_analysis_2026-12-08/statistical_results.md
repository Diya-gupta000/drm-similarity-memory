# Lightning v0.1.1 statistical results

## Observed outcomes

The analysis uses 4,261 validated trials from the 4,284-slot frozen manifest, across 51 lists, seven lengths, and three planned filler seeds per list-length-outcome cell. A replay validated 586 historical and 3,675 parallel receipts, with disjoint slot IDs and matching frozen request hashes. Failed attempts contribute no outcomes. The 23 unresolved slots appear in the trial table with blank outcomes. See [audit receipt](output/audit.json) and [unresolved slots](output/unresolved_slots.csv).

The frozen recall score counts distinct studied words recovered after normalization, up to 15 per valid recall trial. The recall denominator is 15 times the number of validated recall trials. The other denominators are the numbers of validated recognition trials. Studied-word YES measures hits at position eight; YES to a critical lure or unrelated foil measures false recognition. The mean below is the pooled observed fraction. Pointwise 95% percentile intervals resample all outcomes of each list together, with 10,000 draws and seed 20261119. Equal-list-weighted estimates are also available in the [long-format summary](output/summary_by_length_task.csv).

| Context | Correct recall | Studied-word hits | Critical-lure YES | Unrelated-foil YES |
|---:|---:|---:|---:|---:|
| 16K | 2272/2280 · 99.65% [99.26, 99.96] | 153/153 · 100.00% [100.00, 100.00] | 19/153 · 12.42% [5.23, 20.92] | 8/152 · 5.26% [0.66, 11.26] |
| 32K | 2284/2295 · 99.52% [99.00, 99.91] | 152/152 · 100.00% [100.00, 100.00] | 44/152 · 28.95% [17.11, 41.18] | 18/152 · 11.84% [4.61, 20.39] |
| 64K | 2259/2295 · 98.43% [97.69, 99.08] | 153/153 · 100.00% [100.00, 100.00] | 58/152 · 38.16% [26.49, 49.67] | 40/152 · 26.32% [15.23, 38.16] |
| 128K | 2080/2280 · 91.23% [89.14, 93.24] | 152/152 · 100.00% [100.00, 100.00] | 122/151 · 80.79% [70.67, 90.13] | 86/152 · 56.58% [44.08, 68.67] |
| 256K | 1694/2280 · 74.30% [72.63, 76.17] | 151/151 · 100.00% [100.00, 100.00] | 129/152 · 84.87% [75.00, 93.42] | 110/153 · 71.90% [60.13, 83.01] |
| 512K | 1445/2295 · 62.96% [61.00, 64.88] | 147/152 · 96.71% [92.05, 100.00] | 148/152 · 97.37% [94.04, 100.00] | 144/153 · 94.12% [88.89, 98.04] |
| 768K | 1102/2295 · 48.02% [45.19, 50.89] | 153/153 · 100.00% [100.00, 100.00] | 151/151 · 100.00% [100.00, 100.00] | 150/150 · 100.00% [100.00, 100.00] |

At 16K, 145 of 152 recall trials returned all 15 studied words. At 768K, zero of 153 did. All observed recognition responses at 768K were YES, including 151 critical lures and 150 unrelated foils. A collapsed empirical bootstrap interval at 100% reflects the sample ceiling.

## Trends and nonlinear patterns

For each list, estimate a slope across its seven observed seed-averaged rates against log₂(context length). Report the mean of the 51 list slopes and a two-sided t test and 95% t interval over lists. This gives each list and length equal weight and avoids treating item opportunities or seed repeats as independent trials. For the lure-specific contrast, subtract the unrelated-foil rate within each list and length before estimating a slope. Holm adjustment covers the five slope tests. Separate five-test families cover the quadratic term and the 768K–16K contrast. The latter tests are secondary. The t interval assumes approximately normal sampling behavior for the mean list contrast.

| Hypothesis | Effect per doubling (pp) | 95% CI | Holm p | Finding |
|---|---:|---:|---:|---|
| Correct item recall | -9.27 | [-9.66, -8.89] | 9.34e-43 | Supported decline |
| Studied-word hits | -0.26 | [-0.61, +0.08] | 0.266 | Decline not supported |
| Critical-lure YES | +16.83 | [+14.87, +18.79] | 3.16e-22 | Supported increase |
| Unrelated-foil YES | +18.46 | [+16.98, +19.94] | 2.32e-29 | Supported increase |
| Lure minus foil | -1.63 | [-4.19, +0.92] | 0.266 | Overall change not supported |

Recall showed an accelerating decline on the log₂ scale (quadratic coefficient −2.26 pp per squared centered log₂ unit, adjusted p = 1.13 × 10⁻²³). The other adjusted quadratic tests ranged from .117 to .295. The estimated lure–foil gap peaked at 128K (23.86 pp, pointwise 95% interval 7.52 to 39.87) and fell to 0 at 768K, where both responses reached ceiling. This descriptive shape had an adjusted quadratic p of .117 and an adjusted endpoint p of .308. The points and intervals at all lengths are in [lure-specific excess](output/lure_specific_excess.csv).

## Missingness and response audit

The missing counts by seed slot are 6, 10 and 7. Doctor has three missing trials. Bread, King, Lion, Mutton and Trouble each have two. All affected list-length-outcome cells retain two of three planned trials, so all 51 lists contribute at every length. Four failures were confirmed pre-send, six were HTTP 429 rejections, and 13 have unknown provider outcomes (12 connection failures and one HTTP 502). None supplied a scored outcome. The [denominator ledger](output/denominators_by_list_length_seed_task.csv) records every planned cell.

| Context | Recall n | Studied n | Lure n | Foil n |
|---:|---:|---:|---:|---:|
| 16K | 152 | 153 | 153 | 152 |
| 32K | 153 | 152 | 152 | 152 |
| 64K | 153 | 153 | 152 | 152 |
| 128K | 152 | 152 | 151 | 152 |
| 256K | 152 | 151 | 152 | 153 |
| 512K | 153 | 152 | 152 | 153 |
| 768K | 153 | 153 | 151 | 150 |

Complete-data bounds assign each missing recognition outcome 0 or 1 and each missing recall outcome 0 or 15 solely to obtain the theoretical extremes. For slopes, each missing value is placed at the bound that minimizes or maximizes the linear contrast. These are identification bounds on estimates, separate from confidence intervals.

| Outcome | Worst-case slope range (pp per doubling) | Worst-case 768K − 16K range (pp) |
|---|---:|---:|
| Correct item recall | [-9.30, -9.20] | [-51.63, -50.98] |
| Studied-word hits | [-0.37, -0.21] | [+0.00, +0.00] |
| Critical-lure YES | [+16.54, +16.83] | [+86.27, +87.58] |
| Unrelated-foil YES | [+18.16, +18.51] | [+92.16, +94.77] |
| Lure minus foil | [-1.97, -1.33] | [-8.50, -4.58] |

No assignment can reverse the point-estimate trends for recall or either false recognition rate. Bounds for the 128K lure excess are 22.88 to 24.84 pp and for 768K are −1.31 to 1.96 pp. The weak studied-hit and lure-excess point-estimate slopes have stable signs under these bounds, while their observed sampling intervals still cross zero.

All 4,261 receipts passed the frozen parser. Archived failures did not become observations. Valid recall included 12 responses with 40 duplicate mentions, 33 with 43 other wordlike intrusions, and one critical-lure mention. The frozen scorer counts distinct exact studied matches and retains intrusion flags separately. No valid output was excluded for these flags. The [response audit](output/response_audit.csv) provides the affected IDs.

## Human DRM, BAS and similarity-space associations

All 51 NVIDIA lists match the ordered 15 studied items and critical lure in the canonical Appendix A data. The frozen human norms and mean BAS match Appendix B. The separate repository Stadler criterion CSV independently cross-checks 33 of these lists. The fixed 51-list intersection also has all five archived human-arm raw MINERVA-2-style echo scores. These are sums of cubic similarities for BAS, LSA, GloVe, DistilBERT, and phonological similarity. The match table also preserves the archived linear activation values so the echo and linear measures remain distinguishable. No human calibration coefficients were transferred.

For each predictor, compute a Pearson correlation with the NVIDIA list’s mean critical-lure YES rate across the seven equally weighted lengths. Fisher 95% intervals are pointwise. Two-sided p-values are adjusted across seven predictors within each analysis. Spearman correlations and the sensitivity excluding Foot and Smell are provided in the [association file](output/human_nvidia_associations.csv).

| Predictor | Lists | Pearson r | 95% CI | Holm p |
|---|---:|---:|---:|---:|
| Published human lure false recognition | 51 | +0.412 | [+0.154, +0.618] | 0.0185 |
| Published mean BAS | 51 | +0.351 | [+0.083, +0.571] | 0.0695 |
| BAS cubic echo | 51 | +0.249 | [-0.028, +0.491] | 0.389 |
| LSA cubic echo | 51 | +0.116 | [-0.165, +0.379] | 1 |
| GloVe cubic echo | 51 | +0.164 | [-0.117, +0.420] | 1 |
| DistilBERT cubic echo | 51 | +0.029 | [-0.248, +0.302] | 1 |
| Phonological cubic echo | 51 | -0.005 | [-0.280, +0.271] | 1 |

Published human lure false recognition was positively associated with NVIDIA lure YES (r = .412, adjusted p = .019). Excluding Foot and Smell gave r = .386 and adjusted p = .043. Published mean BAS was positive before adjustment (r = .351, unadjusted p = .012), with adjusted p = .070. None of the archived cubic echo associations passed the adjusted .05 level. These are exploratory associations between list aggregates. The results do not test out-of-sample prediction or establish shared human–model mechanisms.

See [limitations](limitations.md) for denominators, uncertainty, and interpretation boundaries.
