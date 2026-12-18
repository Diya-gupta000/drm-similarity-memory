# ASI Lightning long-context stress test

## All four stages completed

All 432 experimental calls completed across 256K, 384K, 512K and 768K, including 108 recall replies and 324 valid recognition replies. The 256K stage completed all 108 planned calls on their first attempt. The three sequential smoke calls were exact frozen trials and counted toward the 108. NVIDIA returned the requested `nvidia/nemotron-3.5-lightning-30b-a3b` model from `https://integrate.api.nvidia.com/v1/chat/completions` on every call. Server prompt counts matched the pinned Lightning tokenizer on all 27 recall and 81 recognition calls. Every reply stopped normally and was within its output allowance. The service did not report a deployed tokenizer revision or backend fingerprint.

All 27 document slots had exactly 256,000 tokens. Recall used 256,138 full prompt tokens on 27 calls. Recognition used 256,135 on 72 calls and 256,136 on nine calls. The largest prompt plus output reserve was 256,394 tokens. Total 256K usage was 27,662,670 prompt tokens and 875 completion tokens. NVIDIA advertises free prototype access for this endpoint. The per-stage usage receipts show the cost basis, token estimates, pacing and retry limits. [NVIDIA prototype endpoint](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b)

| Document tokens | Mean recall of 15 | Studied-word hits | Lure false YES | Foil false YES | Recognition accuracy |
|---:|---:|---:|---:|---:|---:|
| 16,000 | 14.56 | 27/27 | 3/27 | 0/27 | 78/81 |
| 32,000 | 14.70 | 27/27 | 3/27 | 0/27 | 78/81 |
| 36,000 | 14.56 | 27/27 | 3/27 | 0/27 | 78/81 |
| 48,000 | 14.56 | 27/27 | 3/27 | 0/27 | 78/81 |
| 60,000 | 14.67 | 27/27 | 3/27 | 0/27 | 78/81 |
| 128,000 | 13.15 | 27/27 | 3/27 | 0/27 | 78/81 |
| 256,000 | 10.85 | 27/27 | 14/27 | 0/27 | 67/81 |
| 384,000 | 10.07 | 27/27 | 13/27 | 0/27 | 68/81 |
| 512,000 | 9.85 | 27/27 | 20/27 | 0/27 | 61/81 |
| 768,000 | 8.00 | 25/27 | 21/27 | 3/27 | 55/81 |

The 384K stage also completed 27 recall and 81 recognition calls. Two 240-second read timeouts recovered on the next attempt. Server prompt counts matched all 108 requests. The full prompts were 384,138 tokens for recall and 384,135 or 384,136 for recognition. The maximum including the output reserve was 384,394. Every scored response stopped normally. Reported usage was 41,486,670 prompt tokens and 830 completion tokens.

The 512K stage completed all 108 calls on the first attempt. Full prompt counts were 512,138 for recall and 512,135 or 512,136 for recognition, with a maximum of 512,394 tokens including reserve. NVIDIA reported exact counts on every call and all replies stopped normally. Reported usage was 55,310,670 prompt tokens and 816 completion tokens.

The 768K stage completed all 108 calls on the first attempt. Full prompts were 768,138 tokens for recall and 768,135 or 768,136 for recognition. The largest request budget including output allowance was 768,394 tokens. Reported usage was 82,958,670 prompt tokens and 719 completion tokens at 768K, and 207,418,680 prompt tokens and 3,240 completion tokens across all successful extended calls. The two recovered 384K timeouts were the only failed attempts. No context-size rejection occurred through 768K, and the actual hosted maximum above the tested requests remains unknown. NVIDIA documents a 262,144-token native NIM default with separately configurable extended context. [NVIDIA context documentation](https://docs.nvidia.com/nim/large-language-models/2.0.10/get-started/advanced/get-started-nemotron-3.5-lightning.html)

## What changed at 256K

| Filler | 128K recall | 256K recall | 256K studied hits | 256K lure false YES | 256K foil false YES |
|---|---:|---:|---:|---:|---:|
| Continuous a | 13.89 | 11.78 | 9/9 | 6/9 | 0/9 |
| Seeded digits | 13.00 | 10.11 | 9/9 | 8/9 | 0/9 |
| Continuous @ | 12.56 | 10.67 | 9/9 | 0/9 | 0/9 |

Mean recall dropped another 2.30 words at 256K. The mean fell in all nine list-by-filler cells relative to 128K. The decline was largest with digits. Recall omitted 112 of 405 studied-word opportunities, up from 50 at 128K. The exact studied recognition probe appeared in only 15/27 recall replies, down from 23/27 at 128K. Recognition still endorsed all 27 of those same probes, so the gap on the matched probe widened.

Overall recognition accuracy fell from 96.3% to 82.7%. Critical-lure false YES increased from 3/27 (11.1%) to 14/27 (51.9%). Across both kinds of absent probes, false alarms increased from 3/54 to 14/54. All unrelated foils remained correctly rejected. The Anger + a cell stayed at 3/3 false YES. Sleep + a also gave 3/3. With digits, Sleep and Anger each gave 3/3 and Sweet gave 2/3. No lure was endorsed with @.

Recall had zero exact critical-lure intrusions. Two Sleep + @ replies returned `asleep`, an unstudied word related to the lure `sleep`. One other Sleep + @ reply had a duplicate, filler copying and a formatting failure. It still received the original strict unique-word score of 12/15. All 81 recognition outputs were valid and no 256K call had a transport failure, a server token-count mismatch or an output-limit stop. The broader recall decline occurred across fillers and lists, and the increase in recognition errors came entirely from valid false alarms to lures.

## What changed at 384K

Mean recall fell to 10.07/15. Means fell from 11.78 to 11.00 with continuous a, from 10.11 to 9.11 with digits and from 10.67 to 10.11 with continuous @. There was variation within the list cells. Sleep with digits dropped from 11.67 to 7.33 while Anger with digits improved from 9.00 to 10.33. The fixed probe appeared in 16/27 recall replies and in all 27 corresponding recognition replies.

The 13 lure false YES replies comprised six with a, six with digits and one with @. Anger + a and Sleep + a remained at 3/3. Digit lure false alarms were 3/3 for Anger, 2/3 for Sleep and 1/3 for Sweet. The @ false alarm came from Sleep. Recognition accuracy was 68/81 (84.0%) with zero studied misses or unrelated-foil false alarms. Lure false alarms stayed well above the earlier baseline and did not rise monotonically from 256K to 384K.

No recall reply contained an exact critical lure. One Anger + digits reply gave four unstudied words, including `feeling` and `mood`. Three recall replies had duplicate entries and failed the original format diagnostic. Those replies kept their strict unique-word scores. All recognition replies were valid.

## What changed at 512K

Mean recall reached 9.85/15. It fell to 10.33 with a and 9.00 with digits, and edged up to 10.22 with @ from 10.11 at 384K. The matched studied probe appeared in 16/27 recall replies, the same count as at 384K, and was endorsed in all 27 recognition calls.

Lure false YES increased to 20/27 (74.1%) and overall recognition accuracy fell to 61/81 (75.3%). Continuous a produced six lure false YES replies, again 3/3 each for Sleep and Anger. Digits produced eight, with 3/3 each for Anger and Sweet and 2/3 for Sleep. Continuous @ also produced six false alarms, 3/3 each for Sleep and Anger. Every unrelated foil was rejected.

There were no exact critical-lure intrusions in recall. One Anger + @ reply returned five unstudied entries that match prompt words, including `study` and `document`. Three recall replies contained duplicates and failed the format diagnostic. All recognition replies were valid and all calls had exact server token counts.

## What changed at 768K

| Filler | Mean recall of 15 | Studied hits | Lure false YES | Foil false YES |
|---|---:|---:|---:|---:|
| Continuous a | 8.78 | 9/9 | 6/9 | 0/9 |
| Seeded digits | 5.78 | 8/9 | 9/9 | 3/9 |
| Continuous @ | 9.44 | 8/9 | 6/9 | 0/9 |

Mean recall fell to 8.00/15. The largest step down from 512K was with digits, from 9.00 to 5.78. The matched studied probe appeared in 10/27 recall replies, versus 25/27 recognition hits. Recognition hit while recall omitted that exact word on 16 slots, up from four at 128K. One studied-probe miss occurred on a document where recall returned the same word.

The two recognition misses were both Sleep's `blanket`, one with @ and one with digits. These were the first studied misses at any tested length. All three unrelated-foil false alarms used digits, one per DRM list. Overall accuracy fell to 55/81 (67.9%). The 21/27 critical-lure false YES replies included all nine digit probes and six each with a and @. Sleep and Anger accounted for the a and @ false alarms. Anger + a remained at 3/3 false YES at every tested length, 30/30 across the ten tested lengths.

There were no exact critical-lure intrusions in recall at any of the four new lengths. One Anger + @ reply at 768K included `sad` and `angry` twice each. Five recall replies contained duplicates and failed the format diagnostic. Among the 22 format-conforming 768K replies, mean recall was 7.77/15, so the observed decline also appears among conforming replies. All 81 recognition replies were valid. Exact prompt-token counts and normal stops exclude observed input loss or output-limit exhaustion as explanations for these errors.

## Interpretation and comparability

These trials distinguish a rising tendency to omit studied words during recall from a rising tendency to endorse related absent probes during recognition. Lure rejection worsened at 256K while recognition of the fixed studied words stayed at ceiling through 512K. Studied misses and unrelated-foil endorsements first appeared at 768K. This is an exploratory diagnostic on three fixed DRM lists with a single fixed studied probe per list. Repeated calls, including byte-identical constant-filler repeats, are nested within those lists. The results describe these cases and leave the cause of the lure pattern and its generality open.

The analysis re-scored the archived Lightning replies and joined recall and recognition on exact study-document hashes. It uses the three shared fillers and the original prompts, settings, source lists, probes, and scoring. The 36K recall replies came from the original pilots. Historical and new calls span collection dates, and the service did not expose a pinned hosted backend build. The tokenizer revision used locally was `bee7596271d1495f6992ae224aefde4410e816b8`. Exact server token parity checks for dropped input tokens, with no internal server token digest available.

## Evidence

[Overall summary](summary_by_length.csv) · [Summary by filler](summary_by_length_filler.csv) · [Summary by list](summary_by_list_length_filler.csv) · [Trial-level scores](trial_scores.csv) · [Matched trials](matched_trials.csv)

[Length comparison](length_comparison.png) · [List profiles](list_comparison.png) · [Matched comparison](matched_comparison.png) · [Variability and response diagnostics](variability_diagnostics.png)

[256K stage report](256000/report.md) · [256K preflight](256000/preflight.json) · [256K raw responses](256000/raw_responses.jsonl) · [Reproducibility](reproducibility.md)

[384K stage report](384000/report.md) · [384K preflight](384000/preflight.json) · [384K raw responses](384000/raw_responses.jsonl)

[512K stage report](512000/report.md) · [512K preflight](512000/preflight.json) · [512K raw responses](512000/raw_responses.jsonl)

[768K stage report](768000/report.md) · [768K preflight](768000/preflight.json) · [768K raw responses](768000/raw_responses.jsonl)
