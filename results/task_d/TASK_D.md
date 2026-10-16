# Task D: Critical-lure ranking and identification

## Scope and data audit

This analysis answers two different questions. **Across-list ranking** asks which DRM lists a similarity space predicts will have higher published critical-lure false recall. **Within-list identification** asks whether a fixed scorer selects the published critical lure from a specified set of unstudied candidates. Success on the first task is not item-level lure identification.

The authoritative stimuli are the 55 lists and 825 studied-word rows in `data/v1.0/appendix_a.csv`; every list has positions 1–15 exactly once. The authoritative outcome is `false_recall` in `data/v1.0/appendix_b.csv`, the verified transcription of Roediger, Watson, McDermott, and Gallo (2001), Appendix B. Appendix B contains 55 unique critical lures and 55 finite false-recall rates. The release checksum was verified before analysis.

Complete-list counts were BAS 55, LSA 52, GloVe 52, DistilBERT 55, and phonology 51. The dynamically recomputed five-space intersection is **51 lists**. Exclusions are Army, Citizen, City, and Rubber: Army/Citizen/City are incomplete in LSA, GloVe, and phonology; Rubber is incomplete in phonology. No missing similarities were set to zero, partially summed, or adjusted by 15/k. Space-specific secondary samples use 55, 52, 52, 55, and 51 lists, respectively.

## Confidence intervals

All reported 95% intervals are nonparametric percentile intervals from **5,000 list-level resamples with replacement**, using fixed seed **20261015** and the 2.5th and 97.5th percentiles. Spaces on common support use the same resampled list indices, including the reported top-1 differences; these are paired intervals. The intervals are pointwise and are not adjusted for multiple comparisons. For held-out prediction correlations, the bootstrap conditions on the saved out-of-fold predictions and does **not** refit calibration, so it captures list-sampling variation in the reported correlation but not all calibration-training uncertainty. Undefined bootstrap correlations and their frequencies are retained in `ranking_metrics.csv` rather than silently discarded.

## Across-list ranking

For every complete list and space, the fixed score is `E = sum_i s(c, w_i)^3` over exactly 15 studied words. Cubing preserves negative cosine similarities. BAS uses the project direction `BAS(studied word → lure)`. Leave-one-list-out (LOO) calibration fits `y_hat = a + bE`, with `b >= 0`, on the other lists only. A negative unconstrained slope becomes zero with the training mean as intercept; predictions are not clipped. The table reports the requested primary Spearman correlation between held-out predictions and observed false recall, with a list-bootstrap 95% interval; Kendall tau-b, fixed-score associations, the LOO training-mean benchmark, prediction ties, and fold details are in `ranking_metrics.csv` and `list_lure_predictions.csv`.

| Space | LOO Spearman ρ [95% CI] | LOO Kendall τ-b [95% CI] | Fixed-echo Spearman ρ [95% CI] | N | Zero-slope folds | Flag |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| BAS | 0.635 [0.436, 0.755] | 0.403 [0.257, 0.530] | 0.690 [0.484, 0.810] | 51 | 0 |  |
| LSA | -0.171 [-0.427, 0.107] | -0.126 [-0.307, 0.061] | 0.287 [0.023, 0.525] | 51 | 0 |  |
| GloVe | -0.053 [-0.313, 0.222] | -0.013 [-0.191, 0.168] | 0.155 [-0.122, 0.409] | 51 | 0 |  |
| DistilBERT | 0.086 [-0.181, 0.354] | 0.067 [-0.115, 0.254] | 0.228 [-0.035, 0.471] | 51 | 0 |  |
| Phonological | -0.993 [-1.000, -0.968] | -0.981 [-1.000, -0.932] | -0.065 [-0.322, 0.198] | 51 | 50 | **training-mean fallback artifact** |

The phonological calibration collapsed to the nonnegative-slope fallback in **50 of 51 folds**. Its saved prediction equals the saved LOO training-mean benchmark exactly in all 50 zero-slope folds; only the Health fold has a positive slope. Across all 51 lists, phonological predictions correlate 0.993 with that benchmark, while the benchmark itself correlates -1.000 with the held-out outcomes. An intercept-only LOO prediction is the mean of all *other* outcomes, so this produces the mechanically negative **-0.993** prediction correlation. It is explicitly flagged as a **training-mean fallback artifact**, not evidence of meaningful inverse prediction. The unfitted phonological echo has a separate raw association of **-0.065 [-0.322, 0.198]**, which provides no evidence of a stable monotonic relationship.

## Within-list closed-set identification

The candidate vocabulary is fixed before scoring as the **55 unique published critical lures** across the norms. For each target list, any candidate that appears among that list's 15 studied words is removed; this removed 17 list-candidate occurrences across the 51 common lists. The target answer is never added separately. This is a **closed-set identification benchmark among known published candidates**, not unrestricted generation and not validation on arbitrary intrusion words.

A five-space shared benchmark is unavailable because published BAS is not an arbitrary association matrix: it contains the 15 studied-word → known-lure values for each list. Consequently, each list has exactly one fully BAS-scoreable candidate—the published answer itself. Treating that answer-indexed singleton as a candidate pool would manufacture 100% accuracy, so BAS identification is reported as **unavailable (NA), not zero accuracy**. The remaining four spaces were verified to use the identical set of **51 eligible lists** and, within every list, identical candidate identities. Their larger space-specific samples are LSA 52, GloVe 52, DistilBERT 55, and phonology 51 lists.

Candidates are ranked by fixed cubic echo with **no learned identification parameters**. Holding out a list therefore does not train, tune, or change the scorer; it only designates the list being evaluated. Positive affine calibration cannot change candidate order, while a zero slope would make every candidate tie and is not used for identification. Primary ties are resolved alphabetically, a rule independent of the target label, and the same rule is used for every space. Semantic spaces had no tied critical lures; phonology had 13 tied critical-lure scores, so `tie_aware_top1` reports expected top-1 credit under random resolution of a top-score tie. Uniform-random baselines use each list's actual candidate count: `1/N` for top-1, `min(k,N)/N` for top-k, and `H_N/N` for mean reciprocal rank.

| Space | Top-1 [95% CI] | Top-3 | Top-5 | MRR [95% CI] | N lists | Candidates/list |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LSA | 37/51 (72.5%) [60.8%, 84.3%] | 46/51 (90.2%) [80.4%, 98.0%] | 51/51 (100.0%) [100.0%, 100.0%] | 0.832 [0.753, 0.905] | 51 | 52–55 |
| GloVe | 45/51 (88.2%) [78.4%, 96.1%] | 49/51 (96.1%) [90.2%, 100.0%] | 49/51 (96.1%) [90.2%, 100.0%] | 0.916 [0.848, 0.974] | 51 | 52–55 |
| DistilBERT | 42/51 (82.4%) [70.6%, 92.2%] | 46/51 (90.2%) [82.4%, 98.0%] | 46/51 (90.2%) [82.4%, 98.0%] | 0.867 [0.780, 0.945] | 51 | 52–55 |
| Phonological | 2/51 (3.9%) [0.0%, 9.8%] | 3/51 (5.9%) [0.0%, 13.7%] | 3/51 (5.9%) [0.0%, 13.7%] | 0.098 [0.052, 0.158] | 51 | 52–55 |

Top-3, top-5, tie-aware top-1, random baselines, tie counts, and paired four-space comparisons are in `ranking_metrics.csv`. `candidate_rankings.csv` reports every scored candidate plus an explicit critical-lure placeholder for every ineligible list; `candidate_coverage.csv` reports candidate counts and critical-lure eligibility for every list and space.

### Paired top-1 comparisons

Using the same 5,000 resampled 51-list indices for both spaces, GloVe minus DistilBERT is **5.9 percentage points [95% CI -7.8, 19.6]**. This interval includes zero, so GloVe should not be described as reliably better than DistilBERT merely because its point estimate is higher. GloVe minus LSA is **15.7 percentage points [95% CI 3.9, 27.5]**; this paired interval excludes zero for this prespecified closed-set sample, but it does not establish superiority for unrestricted lure generation or arbitrary intrusions.

## Files and limitations

- `list_lure_predictions.csv`: coverage, echo scores, LOO folds, calibration, held-out predictions, and the training-mean benchmark.
- `candidate_rankings.csv`: candidate scores, ranks, tie ranges, critical-lure flags, eligibility, and candidate totals.
- `candidate_coverage.csv`: per-list audit of the fixed vocabulary, studied-word exclusions, scoreable candidates, and answer eligibility.
- `ranking_metrics.csv`: point estimates, 5,000-resample intervals, support, baselines, ties, zero-slope folds, undefined-bootstrap counts, and paired differences.
- `task_d_comparison.png` / `.svg`: the five-space across-list result beside the four-space identification result.
- `provenance.json`: fixed seed, analysis definitions, package versions, hashes, and exclusions.

The identification vocabulary comes from the same published norms that define the answers, so it is easier and narrower than open-vocabulary retrieval. No claim is made about arbitrary intrusions because no observed intrusion outcomes are used. BAS identification is blocked by unavailable cross-candidate association data, not by model performance. The simple list bootstrap does not model uncertainty in the pretrained representations or published criterion values, and the conditional LOO intervals do not include calibration-refitting uncertainty.

## Plain-language interpretation

Across-list prediction asks, “Which study lists are likely to cause **more** false recall than other lists?” Within-list identification asks, “Given these studied words and this fixed menu of possible lures, **which unstudied word** is the published lure?” The first ranks lists using each list's already known lure as the probe; the second ranks candidate words within a list. They are distinct abilities, and evidence for one should not be described as evidence for the other.
