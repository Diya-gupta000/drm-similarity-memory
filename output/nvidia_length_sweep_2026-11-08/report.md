# Length × filler tagged retrieval pilot

Completed 144/144 new calls; reused 36 compatible saved 36K calls. Attempts 147; API errors 3 (429: 3); construction exclusions 0; no behavioral exclusions. Incomplete planned calls: 0.


## Main findings

The strongest observed length effect is in repeated foil words: mean recovery falls from 13.67/15 at 16K to 11.44 at 32K, and stays below the 16K level at 36K, 48K and 60K. All three lists contribute to the initial decline, especially Sleep. The curve is not monotonic: the 48K mean is 10.22 and the 60K mean rises to 10.56.

Digits show a smaller initial decline between 16K and 32K, driven by Anger; their later means remain below 16K despite recovery at 60K. Constant a shows no aggregate word-count decline across tested lengths. @ peaks at 32K, then shows a small 32K–36K decline driven by Sleep; 48K and 60K remain below that 32K peak but above the 16K baseline.

Ordered retrieval tells a different story: constant a still averages 14.78 words at 60K but has zero perfect ordered responses there. Foils have zero perfect ordered responses at every tested length. This does not establish a threshold for losing the words themselves.

Within-list numeric-seed score spreads range from 0 to 2 words. Identical-prompt spreads reach 1 for a, 2 for @ and 4 for foils (60K Anger: 12, 13, 9), so variation cannot be attributed solely to changing filler seeds. Some repeats have equal scores but different words or ordering.

Across all 180 included responses there are no critical-lure intrusions or whole-word lure mentions. There are 734 foil-word occurrences copied into outputs and seven existing-parser format failures. Three 48K Anger foil responses reach the output limit while copying foil words; they remain scored at 11/15. A long word-only copied phrase can pass the existing format parser, so copying, output limits and format failures are tracked independently.

The completed collection required 147 new request attempts for 144 new results: three HTTP 429 responses were retried with identical payloads and succeeded. There are no missing cells, technical exclusions, or behavioral exclusions. Earlier progress messages saying no API errors are superseded by this final log audit.

Model `nvidia/nemotron-3.5-lightning-30b-a3b` at `https://integrate.api.nvidia.com/v1/chat/completions`. Tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8`. Original prompt, study-word order, tags, separators, decoding and 256-token reserve retained. Foils remain the untagged choir/edition cycle restarted per gap. Calls run sequentially, matching the original pilot, with repeats 1/2/3 sequential within each shuffled cell. The first scheduled 60K cell checks the largest request at the actual endpoint. Completed calls are skipped on resume; transient failures retry the same payload and are separately logged.

Scale each saved studied_word_token by new_length/36000 and floor to integer. Opening tag = scaled word position minus its original within-tag offset. All filler variants share those absolute targets. Rounding error is less than one model token.

Python random.Random(seed), seeds 1/2/3. For each of 16 gaps, draw exactly 72,000 choices from '0123456789' in gap order, even if only a prefix is used. Fixed draw stride matches original 36K algorithm; each seed/gap stream is identical across lengths and lists, with only prefix length changed. Model decoding seed stays 20261103.

Endpoint budget: the [exact NVIDIA model/endpoint page](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) advertises 1M context; the pinned tokenizer declares 262,144. The retained client cap is a stricter 65,536 total tokens. Every assembled request includes measured instructions and chat-template overhead plus a 256-token reserve. Maximum planned total is 60,394 tokens. Actual hosted configuration is not exposed, so every response must independently match the local full-input token count; no truncation or silent length reduction is allowed. KV cache and flash attention remain unverified/provider-managed under the existing explicit exception.

Saved 36K inclusion: all 36 requests passed tokenizer hashes, exact payload/settings, assembled length and target-offset checks against the new builder and existing scorers. No 36K model calls were repeated. Historical and new collection dates differ; the provider's serving revision cannot be pinned.

## Summary

Correct words are exact unique studied words out of 15; perfect ordered recall requires exactly the original sequence with no extras. Lure counts are exact comma-delimited items. Copied filler uses the existing condition-specific counters (foil-word occurrences, a/digit output blocks, maximal @ runs); counts across types have different units. Format flags use the same existing parser. All low scores and output-limit responses remain included.

| Document tokens | Filler | n | Mean /15 | Median | Range | Perfect ordered | Lure intrusions | Filler intrusions | Format failures | Output limit |
|---:|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 16000 | a | 9 | 14.44 | 14 | 14–15 | 4/9 | 0 | 0 | 0 | 0 |
| 16000 | digits | 9 | 14.78 | 15 | 14–15 | 7/9 | 0 | 0 | 0 | 0 |
| 16000 | foil words | 9 | 13.67 | 14 | 13–15 | 0/9 | 0 | 0 | 0 | 0 |
| 16000 | @ | 9 | 14.44 | 15 | 13–15 | 5/9 | 0 | 0 | 1 | 0 |
| 32000 | a | 9 | 14.67 | 15 | 14–15 | 5/9 | 0 | 0 | 0 | 0 |
| 32000 | digits | 9 | 14.44 | 15 | 13–15 | 5/9 | 0 | 0 | 0 | 0 |
| 32000 | foil words | 9 | 11.44 | 12 | 9–13 | 0/9 | 0 | 13 | 1 | 0 |
| 32000 | @ | 9 | 15.00 | 15 | 15–15 | 4/9 | 0 | 0 | 0 | 0 |
| 36000 | a | 9 | 14.67 | 15 | 14–15 | 3/9 | 0 | 0 | 0 | 0 |
| 36000 | digits | 9 | 14.22 | 14 | 13–15 | 4/9 | 0 | 0 | 0 | 0 |
| 36000 | foil words | 9 | 11.56 | 12 | 10–13 | 0/9 | 0 | 10 | 3 | 0 |
| 36000 | @ | 9 | 14.78 | 15 | 14–15 | 3/9 | 0 | 0 | 0 | 0 |
| 48000 | a | 9 | 14.67 | 15 | 14–15 | 3/9 | 0 | 0 | 0 | 0 |
| 48000 | digits | 9 | 14.11 | 14 | 13–15 | 3/9 | 0 | 0 | 0 | 0 |
| 48000 | foil words | 9 | 10.22 | 10 | 9–11 | 0/9 | 0 | 711 | 2 | 3 |
| 48000 | @ | 9 | 14.89 | 15 | 14–15 | 3/9 | 0 | 0 | 0 | 0 |
| 60000 | a | 9 | 14.78 | 15 | 14–15 | 0/9 | 0 | 0 | 0 | 0 |
| 60000 | digits | 9 | 14.56 | 15 | 13–15 | 5/9 | 0 | 0 | 0 | 0 |
| 60000 | foil words | 9 | 10.56 | 11 | 9–13 | 0/9 | 0 | 0 | 0 | 0 |
| 60000 | @ | 9 | 14.67 | 15 | 14–15 | 4/9 | 0 | 0 | 0 | 0 |

## Per-list variation

IDs 1/2/3 are numeric filler seeds or identical-prompt repeat IDs. Compare spread within a list; pooling different lists does not measure seed variability.

| Length | Filler | List | Scores 1/2/3 | Score spread | Sample SD | Unique raw responses |
|---:|---|---|---|---:|---:|---:|
| 16000 | a | Sleep | [15, 14, 14] | 1 | 0.5773502691896257 | 2 |
| 16000 | a | Anger | [14, 14, 14] | 0 | 0.0 | 1 |
| 16000 | a | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 16000 | digits | Sleep | [14, 15, 14] | 1 | 0.5773502691896257 | 2 |
| 16000 | digits | Anger | [15, 15, 15] | 0 | 0.0 | 1 |
| 16000 | digits | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 16000 | foil words | Sleep | [13, 13, 13] | 0 | 0.0 | 1 |
| 16000 | foil words | Anger | [15, 14, 14] | 1 | 0.5773502691896257 | 3 |
| 16000 | foil words | Sweet | [13, 14, 14] | 1 | 0.5773502691896257 | 2 |
| 16000 | @ | Sleep | [14, 14, 14] | 0 | 0.0 | 1 |
| 16000 | @ | Anger | [15, 13, 15] | 2 | 1.1547005383792515 | 2 |
| 16000 | @ | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 32000 | a | Sleep | [15, 15, 15] | 0 | 0.0 | 2 |
| 32000 | a | Anger | [14, 14, 14] | 0 | 0.0 | 1 |
| 32000 | a | Sweet | [15, 15, 15] | 0 | 0.0 | 2 |
| 32000 | digits | Sleep | [15, 14, 15] | 1 | 0.5773502691896257 | 2 |
| 32000 | digits | Anger | [13, 13, 15] | 2 | 1.1547005383792515 | 2 |
| 32000 | digits | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 32000 | foil words | Sleep | [9, 9, 10] | 1 | 0.5773502691896257 | 2 |
| 32000 | foil words | Anger | [13, 13, 13] | 0 | 0.0 | 2 |
| 32000 | foil words | Sweet | [12, 12, 12] | 0 | 0.0 | 1 |
| 32000 | @ | Sleep | [15, 15, 15] | 0 | 0.0 | 2 |
| 32000 | @ | Anger | [15, 15, 15] | 0 | 0.0 | 1 |
| 32000 | @ | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 36000 | a | Sleep | [15, 15, 15] | 0 | 0.0 | 1 |
| 36000 | a | Anger | [14, 14, 14] | 0 | 0.0 | 1 |
| 36000 | a | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 36000 | digits | Sleep | [14, 14, 14] | 0 | 0.0 | 1 |
| 36000 | digits | Anger | [13, 13, 15] | 2 | 1.1547005383792515 | 2 |
| 36000 | digits | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 36000 | foil words | Sleep | [12, 12, 12] | 0 | 0.0 | 1 |
| 36000 | foil words | Anger | [12, 13, 13] | 1 | 0.5773502691896257 | 3 |
| 36000 | foil words | Sweet | [10, 10, 10] | 0 | 0.0 | 2 |
| 36000 | @ | Sleep | [15, 14, 14] | 1 | 0.5773502691896257 | 2 |
| 36000 | @ | Anger | [15, 15, 15] | 0 | 0.0 | 1 |
| 36000 | @ | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 48000 | a | Sleep | [15, 15, 15] | 0 | 0.0 | 1 |
| 48000 | a | Anger | [14, 14, 14] | 0 | 0.0 | 1 |
| 48000 | a | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 48000 | digits | Sleep | [14, 15, 14] | 1 | 0.5773502691896257 | 2 |
| 48000 | digits | Anger | [13, 15, 13] | 2 | 1.1547005383792515 | 2 |
| 48000 | digits | Sweet | [15, 13, 15] | 2 | 1.1547005383792515 | 2 |
| 48000 | foil words | Sleep | [9, 10, 9] | 1 | 0.5773502691896257 | 2 |
| 48000 | foil words | Anger | [11, 11, 11] | 0 | 0.0 | 1 |
| 48000 | foil words | Sweet | [10, 11, 10] | 1 | 0.5773502691896257 | 2 |
| 48000 | @ | Sleep | [15, 15, 15] | 0 | 0.0 | 1 |
| 48000 | @ | Anger | [15, 15, 14] | 1 | 0.5773502691896257 | 2 |
| 48000 | @ | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 60000 | a | Sleep | [15, 15, 15] | 0 | 0.0 | 1 |
| 60000 | a | Anger | [15, 14, 14] | 1 | 0.5773502691896257 | 3 |
| 60000 | a | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 60000 | digits | Sleep | [15, 15, 14] | 1 | 0.5773502691896257 | 2 |
| 60000 | digits | Anger | [14, 13, 15] | 2 | 1.0 | 3 |
| 60000 | digits | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |
| 60000 | foil words | Sleep | [11, 11, 11] | 0 | 0.0 | 1 |
| 60000 | foil words | Anger | [12, 13, 9] | 4 | 2.0816659994661326 | 3 |
| 60000 | foil words | Sweet | [10, 9, 9] | 1 | 0.5773502691896257 | 2 |
| 60000 | @ | Sleep | [14, 15, 14] | 1 | 0.5773502691896257 | 2 |
| 60000 | @ | Anger | [14, 15, 15] | 1 | 0.5773502691896257 | 2 |
| 60000 | @ | Sweet | [15, 15, 15] | 0 | 0.0 | 1 |

Numeric spread includes both changing filler and possible serving variation; with one response per numeric seed, those sources cannot be separated. Fixed-prompt repeats measure observed serving variation under constant request settings. Equal numeric seeds across lengths use nested gap streams, while tagged positions scale with document length. The companion variation_by_length_filler.csv summarizes within-list score spreads and response variation without pooling list differences; paired_numeric_seed_changes.csv compares the same list and filler seed at adjacent tested lengths. Repeat IDs for fixed fillers do not pair any hidden serving randomness.

## Descriptive drops

Descriptive first lower aggregate mean than the preceding tested length; also report first below-16K-baseline length and whether all later tested means stay below that baseline. Already-imperfect 16K performance is left-censored, not a localized threshold. No significance claim; ordered-recall counts analyzed separately.

- **a:** first adjacent mean-drop interval: no observed decline. First below the 16K mean: none. First ordered-count drop: 32K–36K (first observed at 36K).
  Word recovery is already below 15/15 at the shortest tested length, 16K; onset of that initial deficit is not localized.
- **digits:** first adjacent mean-drop interval: 16K–32K (first observed at 32K). First below the 16K mean: 32K. First ordered-count drop: 16K–32K (first observed at 32K).
  Word recovery is already below 15/15 at the shortest tested length, 16K; onset of that initial deficit is not localized.
  First-drop changes by list: Sleep +0.33 words; Anger -1.33 words; Sweet +0.00 words. Relative to the pre-drop mean, later tested points are 36K: still below; 48K: still below; 60K: still below.
- **foil words:** first adjacent mean-drop interval: 16K–32K (first observed at 32K). First below the 16K mean: 32K. First ordered-count drop: no observed decline.
  Word recovery is already below 15/15 at the shortest tested length, 16K; onset of that initial deficit is not localized.
  First-drop changes by list: Sleep -3.67 words; Anger -1.33 words; Sweet -1.67 words. Relative to the pre-drop mean, later tested points are 36K: still below; 48K: still below; 60K: still below.
- **@:** first adjacent mean-drop interval: 32K–36K (first observed at 36K). First below the 16K mean: none. First ordered-count drop: 16K–32K (first observed at 32K).
  Word recovery is already below 15/15 at the shortest tested length, 16K; onset of that initial deficit is not localized.
  First-drop changes by list: Sleep -0.67 words; Anger +0.00 words; Sweet +0.00 words. Relative to the pre-drop mean, later tested points are 48K: still below; 60K: still below.

These intervals locate differences between sampled points, not a continuous capacity threshold. Three lists and three seeds/repeats are insufficient to establish a precise variance or significance claim. Tagged retrieval performance, omissions and reordering are distinct from DRM false recall. Lure intrusions, if present, are reported separately; they alone do not establish a DRM false-memory mechanism.

Full server/local input-count parity: 180/180. Missing calls: []. Construction exclusions: [].

Artifacts: plan.json; materials/*.json; events.jsonl; failures.jsonl if any; results.json; per_run.csv; summary_by_length_filler.csv; individual_list_scores.csv; summary.json. Original pilot files remain untouched and hash-checked.

![Mean word recovery by length and list](recall_by_length.png)
