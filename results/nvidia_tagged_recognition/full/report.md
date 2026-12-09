# Exploratory NVIDIA Nemotron recognition

This is a diagnostic on the tagged recall pilot documents. The main Qwen3 false-memory experiment is separate.

The model correctly labeled 390/405 valid responses. It recognized 135/135 studied probes, accepted 15/135 critical lures, and accepted 0/135 unrelated probes.

All lure false alarms came from Anger with a filler, 15/15. Every list's rates were unchanged across all five lengths within each filler. The three lists and one fixed word per probe type per list limit how far these patterns generalize.

Completed collection covers 405 HTTP or transport attempts for 405 planned trials, including nine preserved smoke calls. There were 405 valid responses, 0 invalid responses, 0 terminal infrastructure failures, 0 unattempted trials, and 0 waiting for a retry. 0 retry attempts belonged to 0 trial IDs.

API failure attempts by reason: none. Invalid outputs by reason: none. The 60K gate matched at 60,135 prompt tokens.

Recorded terminal usage totals 15,606,720 prompt tokens and 810 completion tokens. The frozen preflight budget was 15,606,720 prompt tokens and 3,240 reserved completion tokens. Maximum assembled prompt plus reserve was 60,144 under the 65,536-token cap. Server and local prompt counts matched on 405 trials.

Model ID `nvidia/nemotron-3.5-lightning-30b-a3b` used temperature 0, top-p 1, seed 20261103, no streaming, and thinking disabled. The recognition output cap was eight tokens. The batch allowed up to 3 in flight and spaced request starts by at least 2.05 seconds, including retries.

Each list used the same three probe words across all conditions. Target token positions matched across fillers and digit seeds within a list and length, and scaled with document length. Each result came from a fresh request containing one probe. The 405-call manifest and the nine original smoke records were preserved.

Rates are YES divided by valid YES plus NO within each probe type. The table pools available trials across the three lists and shows numerator and denominator. For uncertainty, the figures and CSVs use equally weighted list rates, with descriptive 2.5th–97.5th percentile ranges from all 27 draws that resample the three lists with replacement. Lure-minus-unrelated intervals resample the paired difference within each list. With only three lists, these ranges describe sensitivity to the sampled lists. An interval of zero width reflects agreement in these lists, with no claim about a population of lists.

| Length | Filler | Studied hits | Lure false YES | Unrelated false YES | Lure − unrelated | Invalid | Failed | Pending |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 16,000 | a | 9/9 (100.0%) | 3/9 (33.3%) | 0/9 (0.0%) | +33.3 pp | 0 | 0 | 0 |
| 16,000 | Digits | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 16,000 | @ | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 32,000 | a | 9/9 (100.0%) | 3/9 (33.3%) | 0/9 (0.0%) | +33.3 pp | 0 | 0 | 0 |
| 32,000 | Digits | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 32,000 | @ | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 36,000 | a | 9/9 (100.0%) | 3/9 (33.3%) | 0/9 (0.0%) | +33.3 pp | 0 | 0 | 0 |
| 36,000 | Digits | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 36,000 | @ | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 48,000 | a | 9/9 (100.0%) | 3/9 (33.3%) | 0/9 (0.0%) | +33.3 pp | 0 | 0 | 0 |
| 48,000 | Digits | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 48,000 | @ | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 60,000 | a | 9/9 (100.0%) | 3/9 (33.3%) | 0/9 (0.0%) | +33.3 pp | 0 | 0 | 0 |
| 60,000 | Digits | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |
| 60,000 | @ | 9/9 (100.0%) | 0/9 (0.0%) | 0/9 (0.0%) | +0.0 pp | 0 | 0 | 0 |

## Changes by list and filler

The table compares 60K with 16K within each list. Adjacent-length changes and paired descriptive ranges are in `length_changes.csv`. Matched filler contrasts within each length are in `filler_changes.csv`.

| Filler | Probe | Sleep | Anger | Sweet | List mean |
|---|---|---:|---:|---:|---:|
| a | Studied hits | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| a | Lure false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| a | Unrelated false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| Digits | Studied hits | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| Digits | Lure false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| Digits | Unrelated false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| @ | Studied hits | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| @ | Lure false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| @ | Unrelated false YES | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |

Within-list, length and probe cells with both valid YES and NO across the three seed or repeat slots: a 0, Digits 0, @ 0. Digits combine stimulus variation and any serving variation. The a and @ repeats hold the payload fixed.

## Comparison with Diya’s tagged recall

The recall sweep measured recovery of up to 15 tagged words and their ordering. Recognition measures one fixed studied probe, one absent lure and one absent unrelated probe in separate requests. Recall intrusions and recognition false alarms have different denominators.

| Length | a recall mean /15 | Digits recall mean /15 | @ recall mean /15 |
|---:|---:|---:|---:|
| 16,000 | 14.44 | 14.78 | 14.44 |
| 32,000 | 14.67 | 14.44 | 15.00 |
| 36,000 | 14.67 | 14.22 | 14.78 |
| 48,000 | 14.67 | 14.11 | 14.89 |
| 60,000 | 14.78 | 14.56 | 14.67 |

Diya observed no critical-lure intrusions in the 180 recall responses, including the Anger documents with a filler. That recognition false alarm appeared when the model was explicitly asked whether “anger” was present. Digit recall fell from 14.78 words at 16K to 14.11 at 48K and recovered to 14.56 at 60K, while recognition of the fixed studied probe with digits stayed at 9/9 at every length. The foil-word filler condition from the recall sweep is outside this recognition design.

Artifacts: `per_call_scores.csv`, `condition_rates.csv`, `list_and_repeat_rates.csv`, `lure_minus_unrelated.csv`, `length_changes.csv`, `filler_changes.csv`, `recognition_by_length.png`, and `list_profiles_and_recall.png`. Exact payloads are keyed by their manifest hash in `payloads/`. Attempt bodies, timestamps, usage and status are under `attempts/`. The nine original smoke records remain in `../raw/`.
