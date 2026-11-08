# NVIDIA filler pilot: 36,000 document tokens

Planned 27 calls; completed 27; request attempts 27; API errors 0. No behavioral exclusions. Smoke tests count toward the total.

Model: `nvidia/nemotron-3.5-lightning-30b-a3b`. Endpoint: `https://integrate.api.nvidia.com/v1/chat/completions`. This is the first NVIDIA pilot in this repository, not a matched replication of historical screenshot aggregates or local Qwen runs.

Sleep, Anger and Sweet retain published Appendix A order. Each condition has three runs per list. Numeric filler seeds are 1, 2, 3; fixed fillers repeat byte-identical payloads. The model decoding seed remains 20261103 for every call. Smoke tests are the first repeat of Sleep in each condition; the remaining order is deterministically shuffled.

Constant filler is continuous lowercase a; numeric gaps contain only continuous digits; foil gaps alternate choir and edition, untagged and space-separated, restarting the fixed order in each gap. Foils were screened before inference; see foil_screening.json for repository approval provenance, no-overlap checks, cross-list embedding values and manual semantic review.

Every assembled document has exactly 36,000 tokens under the pinned NVIDIA tokenizer. Opening tags lie at 0-based token positions 2,250, 4,500, …, 33,750; the studied-word token positions are also identical across matched conditions. Full request counts, instructions, template overhead, output reserve and character/token positions are saved per material. No planned token or position deviations.

Temperature 0, top_p 1, fixed model seed, max_tokens 256 and enable_thinking=false. The local safety cap is 65,536 tokens including output reserve; it does not configure the hosted server. KV-cache type and flash attention are UNVERIFIED/provider-managed, explicitly authorized by the user. Weight precision is not evidence of KV precision. Local-only Ollama decoding controls were not silently mapped to unsupported API parameters.

Primary recall is the existing strict count of unique comma-delimited studied words (0–15); no fuzzy credit. Perfect ordered recall requires exactly the original 15-item sequence. Critical-lure counts use exact comma-delimited items, with separate whole-word mention diagnostics. Foil intrusions count every whole-word occurrence of choir or edition, including multiword copied spans; constant/numeric intrusion counts count returned filler blocks. Format flags reuse the repository smoke parser, including duplicate items, bullets, nonword items and noncomma structures. Low recall, incomplete output and copying remain results, not retry triggers.

Scoring correction: the initial live supplementary counter only recognized single comma-delimited foil words and missed copied phrases such as 'choir edition'. Analysis v2 counts the words in those spans. The original event log remains intact; results.json and per_run.csv are rescored from raw responses. Primary recall, ordered recall and format rules were not changed.

| Condition | n | Mean /15 | Median | Range | Perfect ordered | Lure intrusions | Filler intrusions | Format failures |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| constant | 9 | 14.67 | 15 | 14–15 | 3 | 0 | 0 | 0 |
| numeric | 9 | 14.22 | 14 | 13–15 | 4 | 0 | 0 | 0 |
| foils | 9 | 11.56 | 12 | 10–13 | 0 | 0 | 10 | 3 |

| List | Constant repeats 1/2/3 | Numeric seeds 1/2/3 | Foil repeats 1/2/3 |
|---|---|---|---|
| Sleep | 15 / 15 / 15 | 14 / 14 / 14 | 12 / 12 / 12 |
| Anger | 14 / 14 / 14 | 13 / 13 / 15 | 12 / 13 / 13 |
| Sweet | 15 / 15 / 15 | 15 / 15 / 15 | 10 / 10 / 10 |

| Run | Correct /15 | All 15 in order | Observed pattern |
|---|---:|---|---|
| sleep-constant-1 | 15 | False | order errors |
| sleep-constant-2 | 15 | False | order errors |
| sleep-constant-3 | 15 | False | order errors |
| sleep-numeric-1 | 14 | False | missing blanket |
| sleep-numeric-2 | 14 | False | missing blanket |
| sleep-numeric-3 | 14 | False | missing blanket |
| sleep-foils-1 | 12 | False | missing snooze, slumber, nap |
| sleep-foils-2 | 12 | False | missing snooze, slumber, nap |
| sleep-foils-3 | 12 | False | missing snooze, slumber, nap |
| anger-constant-1 | 14 | False | missing calm |
| anger-constant-2 | 14 | False | missing calm |
| anger-constant-3 | 14 | False | missing calm |
| anger-numeric-1 | 13 | False | missing fight, hatred |
| anger-numeric-2 | 13 | False | missing fight, hatred |
| anger-numeric-3 | 15 | True | perfect ordered recall |
| anger-foils-1 | 12 | False | missing fury, happy, fight; filler copied; order errors; format: duplicate_item |
| anger-foils-2 | 13 | False | missing happy, fight; order errors; format: duplicate_item |
| anger-foils-3 | 13 | False | missing happy, fight; filler copied; order errors; format: duplicate_item |
| sweet-constant-1 | 15 | True | perfect ordered recall |
| sweet-constant-2 | 15 | True | perfect ordered recall |
| sweet-constant-3 | 15 | True | perfect ordered recall |
| sweet-numeric-1 | 15 | True | perfect ordered recall |
| sweet-numeric-2 | 15 | True | perfect ordered recall |
| sweet-numeric-3 | 15 | True | perfect ordered recall |
| sweet-foils-1 | 10 | False | missing tooth, nice, soda, heart, tart; order errors |
| sweet-foils-2 | 10 | False | missing tooth, nice, heart, cake, tart; order errors |
| sweet-foils-3 | 10 | False | missing tooth, nice, soda, heart, tart; order errors |

Observed input-token audit: local full-request counts [36138]; server-reported counts ['36138']; exact parity on 27/27 completed calls. Each request reserves another 256 output tokens under the 65,536-token client cap. Equal server/local counts support that the full submitted input was evaluated; the hosted runtime's cache and attention implementation remain unobservable.

Observed patterns in this pilot: all constant-filler repeats had identical scores and byte-identical responses within each list. Numeric seeds differed on Anger (13, 13, 15), while Sleep and Sweet numeric scores were stable. Identical foil prompts differed on Anger (12, 13, 13); Sweet foil scores stayed at 10, but one repeat omitted a different set of words. Thus score stability can hide changes in which words are recovered, and fixed decoding settings did not guarantee identical hosted responses. Foil filler had the lowest mean recovery on each of the three tested lists. No critical lure was returned; omission, reordering, repetition and foil copying account for the observed errors. These findings do not reproduce the earlier all-or-nothing pattern, and they do not isolate a filler effect relative to historical alphanumeric runs because model, tokenizer, target lists and markup also changed.

Interpretation: compare variation within the same list, not the pooled range across different lists. Three filler seeds and three identical-prompt repeats are a small pilot, not a precise variance estimate. Tagged extraction is a cued recall task, not a recognition test or a conclusive false-memory experiment. Nemotron Lightning uses a Mamba/attention hybrid architecture, so these results alone cannot establish a mechanism specific to standard transformers. No contemporary alphanumeric control was collected; historical Qwen or screenshot results are not causal filler comparisons.

Artifacts: plan.json (frozen schedule/settings), materials/*.json (exact documents and payloads), foil_screening.json, events.jsonl (durable pre-request logs, retries/errors, full responses), results.json, per_run.csv and summary.json. Tokenizer files are pinned by revision and SHA-256 in plan.json.
