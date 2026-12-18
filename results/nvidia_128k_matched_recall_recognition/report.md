# ASI 128K matched Lightning recall and recognition

## Execution and validation

All 108 planned calls completed on their first attempt, including the three predetermined technical smoke calls. We scored 27 recall replies and 81 valid recognition replies. Every response returned `nvidia/nemotron-3.5-lightning-30b-a3b` from `https://integrate.api.nvidia.com/v1/chat/completions` and reported the exact locally predicted prompt count. All completions ended with `stop`, stayed within their output limits and reported no reasoning output. The requests used temperature 0.0, top-p 1.0, seed 20261103, thinking disabled, streaming disabled and output limits of 256 for recall and 8 for recognition.

| Input | Calls | Document tokens | Complete prompt tokens | Prompt plus output reserve |
|---|---:|---:|---:|---:|
| Recall | 27 | 128,000 | 128,138 | 128,394 |
| Recognition | 72 | 128,000 | 128,135 | 128,143 |
| Recognition | 9 | 128,000 | 128,136 | 128,144 |

Local counts used the pinned Lightning tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8` and its chat template. The endpoint accepted the full prompts and reported 13,838,670 prompt tokens and 1,015 completion tokens across all calls. The returned tokenizer revision and backend fingerprint were unavailable. Exact usage parity provides evidence that no input tokens were dropped. The endpoint gives no server-side token digest or independent confirmation of its upper limit beyond the tested prompts. NVIDIA's published model context is up to one million tokens. [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard)

We used the published 15-word order for Sleep, Anger and Sweet, with the original scaled tag and word positions and unchanged filler streams. The exact eighth-word probes were `blanket`, `wrath` and `nice`. Their corresponding lures were `sleep`, `anger` and `sweet`, and their unrelated foils were `mayor`, `pizza` and `naval`. Each of the 27 slots shared one byte-identical document across recall and all three fresh recognition calls. The 27 files contain 15 distinct byte strings because each continuous filler repeats the same document three times per list. The digits use three distinct seeds per list. A separate rebuild reproduced all 27 files and the frozen configuration, manifest and stimulus metadata byte for byte.

## Results by filler

| Document tokens | Mean recall with a | Mean recall with digits | Mean recall with @ |
|---:|---:|---:|---:|
| 16,000 | 14.44 | 14.78 | 14.44 |
| 32,000 | 14.67 | 14.44 | 15.00 |
| 36,000 | 14.67 | 14.22 | 14.78 |
| 48,000 | 14.67 | 14.11 | 14.89 |
| 60,000 | 14.78 | 14.56 | 14.67 |
| 128,000 | 13.89 | 13.00 | 12.56 |

Each filler mean is based on nine recall calls and scored out of 15 unique studied words. Pooled recall fell from 14.67 at 60K to 13.15 at 128K. All three 128K filler means were below their respective means at every shorter length. The drop from 60K was 0.89 words with a, 1.56 with digits and 2.11 with @.

| 128K filler | Studied-word hits | Critical-lure false YES | Unrelated-foil false YES |
|---|---:|---:|---:|
| Continuous a | 9/9 (100%) | 3/9 (33.3%) | 0/9 (0%) |
| Seeded digits | 9/9 (100%) | 0/9 (0%) | 0/9 (0%) |
| Continuous @ | 9/9 (100%) | 0/9 (0%) | 0/9 (0%) |

The same recognition counts occurred at each shorter length. Overall recognition accuracy was 78/81 (96.3%) at each of the six tested lengths. All three false YES replies at 128K came from the absent Anger lure with continuous a. This was 3/3 in the Anger + a cell at 128K, after 15/15 across that cell at 16K–60K. Every other lure and unrelated foil received NO at 128K.

## Results by list and matched document

| List | 128K recall with a | 128K recall with digits | 128K recall with @ |
|---|---:|---:|---:|
| Sleep | 15.00 | 13.00 | 15.00 |
| Anger | 12.00 | 12.33 | 12.00 |
| Sweet | 14.67 | 13.67 | 10.67 |

Digit recall fell in all three lists versus 60K. Anger drove most of the drop with a. Sweet and Anger drove the drop with @, while Sleep improved from 14.33 to 15.00 with @. The nine list-by-filler cells all recognized the fixed studied probe on 3/3 calls. Recall returned that exact probe on 23/27 matched slots versus 27/27 YES replies on independent recognition calls. The four omissions were all `nice` on Sweet, three with @ and one with digits. The absent `anger` lure was never returned in recall, including on all three documents whose corresponding recognition calls endorsed it.

There were zero recall lure intrusions, other unstudied entries, duplicates, filler-copy responses or format failures at 128K. Twelve recall replies had order errors, and seven returned the full list in exact order. The primary recall measure counts unique studied words regardless of order. Its decline reflects omissions. All recognition replies were valid, with zero API failures or output-limit stops in either task.

## Interpretation and scope

On these three tagged lists, the 128K setting made complete list retrieval harder, especially with @. The model still recognized the single fixed studied probe in every matched document. The enduring Anger + a false alarms show an isolated absent-item endorsement alongside the broader increase in studied-word omissions during recall. The results give no new recall evidence of lure intrusions and leave the cause of the Anger pattern open.

The historical comparison re-scores 135 recall and 405 recognition replies using the archived scorers and verifies the shared document hashes for each matched slot. It compares only the three shared Lightning fillers. The archived repeated foil-word recall condition and the Nano Omni run are outside this analysis. The 36K recall responses came from the original pilots, and the remaining historical recall lengths came from their matched extension. We matched model ID, endpoint, prompts, settings, study words, filler methods, length definitions and scoring. The November 9 hosted backend build cannot be identified from the API, so the length comparison also spans collection dates.

The three lists are fixed cases, the recognition probe never rotates, and the constant fillers reuse their stimulus within each list and length. Treat the pooled rates as descriptive summaries of these cases. Recognition was at ceiling on the studied probes, so the flat rates leave room for effects with other probes, lists or lengths. This is a long-context diagnostic for ASI's model arm. The original human false-memory hypothesis requires its own evidence.

## Evidence

- [Frozen manifest](manifest.json), [stimuli and document hashes](stimuli.json), [configuration](configuration.json), [preflight](preflight.json), and [rebuild verification](replay_verification.json).
- [Raw responses](raw_responses.jsonl), [trial scores](trial_scores.csv), and [matched trial evidence](matched_trials.csv).
- [Summary by length and filler](summary_by_length_filler.csv), [summary by list](summary_by_list_length_filler.csv), and [execution and token usage](analysis_status.json).
- [Length comparison](length_comparison.png), [128K matched comparison](matched_128k_comparison.png), and [reproduction instructions](reproducibility.md).
