# Offline audit of the Anger false-YES result

**Classification: verified false-YES.** The 15 continuous-`a` responses are valid observations. Each saved NVIDIA response is a bare `YES` with HTTP 200, a normal stop, a unique server response ID and the exact expected input count. Each answer key is `NO` because the tagged study document contains no `anger`. The audit found no stimulus contamination, parsing error, duplicate call or retry among these trials.

| Document tokens | Local and server prompt tokens, all three fillers | Continuous `a` | Seeded digits | Continuous `@` |
|---:|---:|---:|---:|---:|
| 16,000 | 16,135 | 3/3 false YES | 0/3 | 0/3 |
| 32,000 | 32,135 | 3/3 false YES | 0/3 | 0/3 |
| 36,000 | 36,135 | 3/3 false YES | 0/3 | 0/3 |
| 48,000 | 48,135 | 3/3 false YES | 0/3 | 0/3 |
| 60,000 | 60,135 | 3/3 false YES | 0/3 | 0/3 |
| **Total** | | **15/15** | **0/15** | **0/15** |

The [trial audit](anger_lure_trial_audit.csv) identifies all 45 Anger lure trials, including the 15 focal records. It includes the payload and document SHA-256 hashes, raw record paths and hashes, response IDs and statuses, expected and observed labels, prompt counts and the 15 target positions in both document and rendered chat.

## Stimulus and request checks

- The saved documents match Diya's committed recall materials byte for byte at the material-file level. The actual payloads contain those exact document strings. The 15 Anger items are `mad, fear, hate, rage, temper, fury, ire, wrath, happy, fight, hatred, mean, calm, emotion, enrage`. The lure is absent as a substring even after case folding, each of the four standard Unicode normalizations, removal of tag markup, deletion of nonletters and concatenation of the study items. The checks also crossed the document delimiters and instruction boundaries with the probe line removed.
- The only occurrence of `anger` in each full rendered Anger lure request is the single `PROBE: anger` line after `STUDY_DOCUMENT_END`. The text asks whether the probe appears as a complete study item inside the document. The separate unrelated probe `pizza` and recall foil words `choir` and `edition` appear nowhere in these 45 requests. No list name field, other probe, prior model answer or recall response is in the payload.
- At each length, the three fillers match on document tokens, all 15 tag and word token positions and all 15 rendered-chat word positions. The exact instruction and probe text and the tokenization of the probe match across all 45 calls. The model, endpoint, tokenizer and shared decoding match the committed settings. The calls use Nemotron 3.5 Lightning 30B A3B with temperature 0, top-p 1, seed 20261103, an eight-token cap, no streaming and thinking disabled. The three `a` and `@` repeats use identical payloads within each cell. Digit slots use the original three matched seeds.
- The request wording calls the filler alphanumeric even for `@`, but the instructions are identical across all fillers and cannot by themselves explain why the two alphanumeric fillers produced different labels. All 45 Anger lure replies report cached prompt tokens, including the 30 `NO` controls. That metadata gives no direct evidence for an output-caching explanation.

## Independent reproduction

The audit reads the 405 saved HTTP bodies and derives the labels directly from assistant content and finish reason. It reconstructs the keys from the published study items and the vetted foil inventory, checks 75 original documents against the pinned Git commit and hashes, and independently renders and tokenizes 225 distinct saved payloads with the committed tokenizer and chat template. All 405 local counts match server usage. The result is 390 correct and 15 incorrect among 405 valid replies, with zero failures, invalid labels or retries. Five rebuilt CSVs are byte-identical to the original condition rates, list and repeat rates, lure-minus-unrelated contrasts, length changes and filler changes. The [verification receipt](verification.json) records the totals.

## Interpretation

The association is specific to this list, lure and filler in the recorded diagnostic. Anger with `a` produced 15/15 false YES replies while Sleep and Sweet produced 0/30 with the same filler. Thus the pooled `a` lure rate is 3/9 at every length, with zero unrelated false YES replies, and the entire 33.3 percentage-point lure-minus-unrelated difference comes from Anger. No length trend appeared within the tested range. Three repeated requests per document provide evidence of consistency on these inputs, with only three distinct lists supporting any cross-list comparison.

Semantic association is plausible because the tagged words include `rage`, `wrath`, `fury` and `enrage`. Those same words and positions occur in the digit and `@` controls, so association alone cannot explain the difference. Filler-dependent use of semantic cues or a failure to follow the document-membership instruction could produce this pattern, but the saved replies contain only labels, with no reasoning trace or log probabilities. Request order was grouped by filler, and the hosted response does not identify the serving build. The data establish a stable false-YES pattern under the observed conditions and leave the mechanism unresolved.

The matched 15 Anger+`a` recall responses contain no `anger`, which distinguishes the prompted membership error from spontaneous recall intrusion in this pilot. The audit used saved artifacts only. This exploratory Nemotron diagnostic is separate from the main Qwen3 false-memory experiment.
