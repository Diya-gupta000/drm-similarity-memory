# Nemotron 3.5 Lightning with seeded random-digit filler

Recognition errors increased overall with document length in this three-list pilot. All 27 recognition judgments per length were correct from 16K through 128K. Errors then numbered **8, 6, 8, and 13 out of 27** at 256K, 384K, 512K, and 768K. The dip at 384K makes the increase non-monotonic. Critical-lure false alarms drove the early increase. At 768K the model also missed one studied probe and said YES to three unrelated foils, one from each list. Mean recall declined from **14.78 to 5.78 words out of 15** between 16K and 768K, with a small rebound at 60K.

## Exact results

Each length has nine valid recall calls and 27 valid recognition calls (nine per probe type). Recall fractions divide the total correctly recalled words by nine trials. Recognition fractions divide YES responses by the number of valid calls for that probe type.

| Document tokens | Recall mean /15 (exact) | Studied hits | Critical-lure false YES | Unrelated-foil false YES | Valid recall / recognition | Failed attempts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16,000 | 14.78 (133/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 1 |
| 32,000 | 14.44 (130/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 0 |
| 36,000 | 14.22 (128/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 0 |
| 48,000 | 14.11 (127/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 0 |
| 60,000 | 14.56 (131/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 0 |
| 128,000 | 13.00 (117/9) | 9/9 | 0/9 | 0/9 | 9 / 27 | 0 |
| 256,000 | 10.11 (91/9) | 9/9 | 8/9 | 0/9 | 9 / 27 | 0 |
| 384,000 | 9.11 (82/9) | 9/9 | 6/9 | 0/9 | 9 / 27 | 2 |
| 512,000 | 9.00 (81/9) | 9/9 | 8/9 | 0/9 | 9 / 27 | 0 |
| 768,000 | 5.78 (52/9) | 8/9 | 9/9 | 3/9 | 9 / 27 | 0 |

Across all lengths, 90 recall calls and 270 recognition calls were valid. Three failed attempts recovered on retry. Sleep seed 2 recall was rate-limited at 16K, and Sleep seed 2 recall and studied-word recognition timed out at 384K. There were zero terminal failures and zero invalid recognition labels. Recall scoring retained partial responses under the archived exact-match rule.

## Comparison with the combined-filler analysis

The earlier analysis pooled seeded digits, repeated lowercase a, and repeated @. Both analyses show lower recall at longer lengths, a rise in lure false alarms from 256K with a dip at 384K, and the first unrelated-foil false alarms and studied-word misses at 768K. The differences are informative:

- Through 128K the pooled analysis had 3/27 lure false alarms at each length, all from Anger with repeated a. Digits yielded 0/9 at every one of those lengths.
- From 256K through 768K the digits-only lure false-YES rates were 8/9, 6/9, 8/9, and 9/9. The corresponding pooled rates were 14/27, 13/27, 20/27, and 21/27.
- All three pooled unrelated-foil false alarms at 768K occurred with digits (3/9 digits, 3/27 pooled). The studied-word hit rate was 8/9 with digits and 25/27 pooled.
- At 768K digits-only recall averaged 52/9 = 5.78 words, compared with 216/27 = 8.00 pooled.

The pooled values include the digits trials. The pilot used three DRM lists, one fixed probe of each type per list, and three digit seeds per list and length. The plotted variation describes these trials. Broader estimates would need more lists and probes, and the local archive cannot establish the hosted backend revision across collection dates.

## Matching and scoring

The completed audit identified five short lengths (16K, 32K, 36K, 48K, 60K) and five later stages (128K, 256K, 384K, 512K, 768K). Short recall uses the canonical sweep result set at Git commit `044ef889586cafca1e090e1c9dbf3180972ced27`, including the reused 36K digit responses exactly once. Short recognition uses the frozen tagged Lightning manifest and its smoke and full attempt records. The 128K and later stages use their matched manifests, documents and attempt archives. See the [completed audit inventory](../../docs/phoebe_asi_results_audit_2026-11-13/source_inventory.md) and [combined-filler audit](../../docs/phoebe_asi_results_audit_2026-11-13/long_context_verification.md).

Each of the 90 list × length × seed conditions matched one recall response and three recognition responses with identical SHA-256 study-document hashes. All 90 document hashes were distinct. The recount checks the saved bodies and prompt hashes, regenerating the long request payloads from the archived settings and document bytes. It checks the ordered tagged items against the 15 frozen study words, the digit gaps, the probe identities and the returned model and prompt-token count. Zero conditions were unmatched. Recall counts distinct exact matches after splitting on commas, trimming whitespace and lowercasing. Recognition accepts exactly YES or NO after trimming and uppercasing.

## Files

- [Recall PDF](recall_by_length.pdf) and [PNG](recall_by_length.png). Individual points identify list and digit seed. The line shows the mean over nine calls at each length.
- [Recognition PDF](recognition_by_length.pdf) and [PNG](recognition_by_length.png). Points show the rate per list across three seeded runs, and the line shows the overall rate. The three probe types have separate panels.
- [Exact digits and pooled summary](summary_by_length.csv), [trial scores and raw responses](trial_scores.csv), [failed attempts](failed_attempts.csv), and [unmatched conditions](unmatched_conditions.csv).
- [Offline recount and plotting script](analyze.py). Run `python results/nvidia_lightning_digits_only/analyze.py` with Matplotlib and the pinned Git object available locally.
