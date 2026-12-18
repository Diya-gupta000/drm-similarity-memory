# What the archive says about order and filler

## Relative order shows early errors and stays high as recall falls

The first observed pairwise inversions in the balanced three-filler panel occur at 32K. Relative-order accuracy drops from 100.00% at 16K to 97.80% at 32K, a paired change of −2.20 percentage points (list-resampling interval −5.85 to −0.11). Identity rises from 97.04% to 98.02% over that step, a paired change of +0.99 points (−1.48 to +4.44). Ten of 27 replies at 32K have inversions, including seven with all 15 words. At 60K, 17 of 27 have inversions and ten of those retain all 15 words. The data show early order errors with near-ceiling identity scores. The data do not establish a sustained earlier breakdown, since relative-order accuracy recovers at 128K and 256K and stays above 96% throughout the panel.

From 16K to 768K, identity falls 43.70 points (−44.44 to −42.96), position-exact accuracy falls 47.41 points (−60.74 to −31.11) and conditional pair accuracy falls 2.53 points (−3.70 to −0.79). At 768K mean retention is 8.00 of 15 and mean Kendall’s tau is 0.949. Eight of 27 replies have inversions, and 16 have position losses with zero inversions, illustrating how omissions can shift the raw response indices. Seven at 32K have inversions with no omissions, so omissions cannot explain all order errors. The pair score conditions on the words the model chose to return. It leaves the order of omitted words unobserved, and shorter outputs give fewer pair opportunities.

| Tokens | Identity % | Position-exact % | Relative order % | Mean retained /15 |
| ---: | ---: | ---: | ---: | ---: |
| 16000 | 97.04 (94.81–100.00) | 83.21 (61.48–100.00) | 100.00 (100.00–100.00) | 14.56 (14.22–15.00) |
| 32000 | 98.02 (94.81–100.00) | 81.48 (57.78–98.52) | 97.80 (94.15–99.89) | 14.70 (14.22–15.00) |
| 36000 | 97.04 (94.81–100.00) | 73.33 (51.11–100.00) | 98.06 (96.51–100.00) | 14.56 (14.22–15.00) |
| 48000 | 97.04 (94.07–98.52) | 72.10 (57.04–93.33) | 97.18 (94.07–100.00) | 14.56 (14.11–14.78) |
| 60000 | 97.78 (95.56–100.00) | 74.57 (59.26–95.56) | 96.80 (93.04–99.68) | 14.67 (14.33–15.00) |
| 128000 | 87.65 (80.74–95.56) | 67.41 (49.63–79.26) | 98.95 (98.48–99.68) | 13.15 (12.11–14.33) |
| 256000 | 72.35 (64.44–87.41) | 48.89 (41.48–62.96) | 99.20 (98.02–100.00) | 10.85 (9.67–13.11) |
| 384000 | 67.16 (61.48–72.59) | 40.49 (38.52–42.96) | 97.60 (94.95–100.00) | 10.07 (9.22–10.89) |
| 512000 | 65.68 (63.70–66.67) | 36.05 (33.33–40.00) | 96.27 (93.13–97.97) | 9.85 (9.56–10.00) |
| 768000 | 53.33 (51.85–56.30) | 35.80 (30.37–39.26) | 97.47 (96.30–99.21) | 8.00 (7.78–8.44) |

Each row summarizes 27 replies and three fixed lists. Every reply in this balanced panel has a defined relative-order score. The separate word-filler data cover the five short lengths, including capped replies at 48K. The original prompt requested presentation order, so ambiguity about whether order was requested does not explain the observed inversions. This remains an exploratory reanalysis of a tagged-document retrieval task, with no independent test of stored order.

## Filler is associated with retrieval at fixed token counts

At 32K, alternating foil words yielded 103/135 studied-word matches (76.30%) versus 130/135 with seeded digits (96.30%). The paired gap was −20.00 points (−35.56 to −4.44). At 48K, word filler versus digits gave −25.93 points (−33.33 to −17.78). A normal-stop-only sensitivity still showed −30.00 points (−33.33 to −26.67) across the two remaining lists. Three Anger word-filler replies were truncated while copying foil words. Lower identity with word filler is visible across multiple lengths, including 32K where the truncations do not occur.

Among the three fillers available through 768K, the largest-length results were 85/135 for @, 79/135 for a and 52/135 for digits. The paired @-minus-digits gap was +24.44 points (+20.00 to +28.89) at 768K, versus −2.22 points (−4.44 to 0.00) at 16K. The paired change in that gap was +26.67 points (+20.00 to +33.33). At 256K, a exceeded digits by +11.11 points (+6.67 to +17.78). At 128K, a exceeded digits by +5.93 points (−2.22 to +13.33). These contrasts describe a filler-dependent length profile for these inputs. The fixed-length contrasts and the changes within each filler are tabulated separately.

| Length | Filler | Studied hits | Critical-lure false YES | Unrelated-foil false YES |
| ---: | --- | ---: | ---: | ---: |
| 128K | a | 9/9 | 3/9 | 0/9 |
| 128K | digits | 9/9 | 0/9 | 0/9 |
| 128K | @ | 9/9 | 0/9 | 0/9 |
| 256K | a | 9/9 | 6/9 | 0/9 |
| 256K | digits | 9/9 | 8/9 | 0/9 |
| 256K | @ | 9/9 | 0/9 | 0/9 |
| 768K | a | 9/9 | 6/9 | 0/9 |
| 768K | digits | 8/9 | 9/9 | 3/9 |
| 768K | @ | 8/9 | 6/9 | 0/9 |

All 315 recall replies had zero exact critical-lure intrusions. In recognition, studied hits and correct unrelated rejections were at ceiling through 512K, while critical-lure endorsements were already 14/27 at 256K. At 768K, only digit filler produced unrelated false alarms (3/9, one per list), alongside nine lure false alarms. The @ versus digits 768K foil contrast is −33.33 points, with a degenerate list interval because every list contributes the same difference. The corresponding lure contrast is −33.33 points with interval −100 to 0. The outcomes use single fixed probes and are sensitive to list identity. Word filler has no archived recognition comparison.

## Scoring and uncertainty

Recall uses the archived exact-match rule. Split on literal commas, trim leading and trailing whitespace, lowercase, drop empty fields and preserve punctuation and internal whitespace. Count unique exact matches out of 15. Position-exact scoring uses the resulting full sequence, so a duplicate or intrusion takes up a slot. A duplicate can earn position credit only at its one original position and can earn identity credit only once. Conditional order keeps the first occurrence of each studied item, then divides concordant pairs by all pairs in that subset. With zero or one distinct item the pair score and tau are undefined. Kendall’s tau is twice pair accuracy minus one for these untied ranks. The tables record omissions, duplicate counts, exact-lure intrusions and other entries. Other wordlike intrusions are operationally defined as unstudied lexical-looking entries after removing identified filler and the lure. They may include words related to the lure or copied from instructions. Recognition scores only a trimmed, case-normalized exact YES or NO on a normal stop.

The three flagged capped replies retain strict observed identity and are excluded from primary order aggregates. Observed-prefix scores remain available. Noncanonical formatting on a normal stop keeps its strict exact-match score and a separate diagnostic. Recovered attempts do not get their own trial rows. No terminal Lightning failures or malformed recognition completions occur in the included records. The script fails validation on an incomplete or invalid archive, so such an input cannot silently change the denominator.

Intervals are descriptive 95% empirical percentile intervals from enumerating all ordered resamples of observed DRM lists with replacement. With three lists that means 27 resamples, and endpoints have very low resolution. Each list has equal weight after averaging available slots. Paired intervals resample list means of within-list slot differences, never individual probes, seeds or calls. A one-list stratum has no cluster interval. Ceiling and floor endpoints may produce zero-width intervals even though generalization is uncertain. These exploratory contrasts carry no multiplicity-adjusted claims, population-level timing estimates or equivalence tests.

The results support a small early order discrepancy and sensitivity to filler at fixed length. They leave the causal role of filler properties, hosted collection differences, retrieval of omitted items and generalization to other lists unresolved. A matched structured-filler pilot is scientifically justified. A new order-instruction condition would repeat the archived prompt requirement. See [confounds](confound_audit.md), [trial and summary evidence](README.md) and the [pilot protocol](proposed_followup_protocol.md).
