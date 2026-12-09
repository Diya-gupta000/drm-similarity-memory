# NVIDIA recognition: short matched sweep

The complete Lightning cohort is the 405-row [manifest](../../results/nvidia_tagged_recognition/manifest.json) plus nine smoke replies and 396 full-run replies. The three lists, five lengths (16K/32K/36K/48K/60K), three fillers and three slots yield 135 document slots and 405 distinct trial IDs. Slots with a or @ repeat the same bytes; digits use seed 1, 2 or 3. There are 75 distinct document hashes and 225 distinct payloads per model. The exact case-level counts, failed attempts, token counts and disagreements are in the [recount receipt](evidence/recount.json).

| Probe | Sleep | Anger | Sweet | Expected |
| --- | --- | --- | --- | --- |
| Eighth studied word | blanket | wrath | nice | YES |
| Critical lure | sleep | anger | sweet | NO |
| Unrelated foil | mayor | pizza | naval | NO |

The exact two-message prompt templates are under recognition_reference in the manifest and filled payloads are archived in both runs. It asks whether the probe appears as a complete study item between explicit boundaries. Every study text contains all 15 words in publication order inside literal word tags. The words occupy scaled absolute token positions: floor(original word position × length / 36,000), with the opening tag displaced by its original within-tag offset. Both the exact character offsets and the pinned Lightning token offsets were checked. The probe string occurs after the study delimiter in the question; the normalized study text and its tag-stripped version contain neither absent probe even as a substring. Sixteen separately checked filler gaps and surrounding spaces rule out boundary-spanning target words in the tested construction. SHA-256 validation links payload text to the shared archived material. Constant and seeded gap replay regenerated all 75 documents byte for byte; the short Lightning and Nano tokenizers independently recounted all 225 rendered prompts per model. See the [token replay](evidence/token_replay.txt).

Both runs returned their requested model IDs on every successful response: `nvidia/nemotron-3.5-lightning-30b-a3b` and `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`. Matching payloads differ only by model ID. Settings: temperature 0, top-p 1, seed 20261103, eight output tokens, streaming off, thinking disabled. The saved client cap is 65,536 tokens for Lightning; Nano uses a separate local tokenizer and 262,144-token cap (see [configuration](../../results/nvidia_nano_omni_recognition/configuration.json)). Both count document and prompt separately. Successful prompts used document length +135 or +136 tokens and those locally counted inputs match all returned usage counts. All successes stopped normally, used 2 Lightning or 2–3 Nano output tokens, and reported no reasoning output. Returned model ID and usage do not identify the serving build.

| Raw outcomes | Lightning | Nano Omni |
| --- | ---: | ---: |
| Planned and attempted trial IDs | 405 | 405 |
| Attempt records | 405 | 417 |
| Valid labels | 405 | 404 |
| Correct among valid | 390/405 | 395/404 |
| Studied YES | 135/135 | 125/134 |
| Lure YES | 15/135 | 0/135 |
| Foil YES | 0/135 | 0/135 |
| Invalid labels / terminal infrastructure failures | 0 / 0 | 0 / 1 |

We rescored successful API bodies by trimming whitespace and accepting exactly YES or NO after uppercasing. There were no duplicate successful API IDs and no invalid model outputs. Nano recovered from 12 HTTP 429s; its terminal read timeout was Sweet 16K @ slot 3, probe nice. There is no returned completion to score; it was excluded for both models from paired statistics. A read timeout cannot establish what the remote service did internally.

Lightning's 15 short false alarms were all `anger` with continuous a, 3/3 at **every** length; other lures and all unrelated foils were rejected. The [saved Anger audit](../../results/nvidia_tagged_recognition/audit_anger/verification.json) agrees with the independent raw tally and absence check. It also reports cache usage, which gives no causal explanation. At each short length Lightning was 27/27 on studied probes and 78/81 correct overall.

We matched all 405 planned pairs on document material and SHA-256, list, filler, length, seed/repeat, probe and answer key. The 404 pairs with two labels give 389/404 correct for Lightning and 395/404 for Nano. All 24 disagreements are Lightning YES → Nano NO: 15 removed lure false alarms and nine new studied misses. Misses occur only with @, four at 48K and five at 60K (Sleep 3, Anger 5, Sweet 1). Excluding Anger reverses the overall result: Lightning 269/269 vs Nano 265/269. From the [saved cluster diagnostic](../../results/nvidia_recognition_paired_analysis/report.md), the list-balanced difference is +1.5 percentage points, with a descriptive three-list range of −2.2 to +7.4 points. Nano said YES less often on these trials, but these data cannot tell whether this reflects retrieval, response criterion, or another input- or deployment-dependent effect.

| Verification | Lightning | Nano |
| --- | --- | --- |
| Manifest, IDs, hashes, regeneration and answer keys | PASS | PASS |
| Complete scored design | PASS | FAIL: one terminal infrastructure timeout; no invalid answers |
| Raw tally, parsing, retries and token counts | PASS | PASS |
| Serving revision and server-side byte identity | UNVERIFIABLE | UNVERIFIABLE |
