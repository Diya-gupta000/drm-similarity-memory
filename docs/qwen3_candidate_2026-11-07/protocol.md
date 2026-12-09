# Qwen3 final protocol candidate for joint approval

**November 7, 2026 · Proposed · NO-GO for inference or collection**

This candidate is a separate visible-text retrieval study. The October 28 decision to leave the transformer arm out of the final ASI project still governs. Both researchers must agree to reopen the study before this candidate moves toward release.

## Binding decisions

- **APPROVED · Phoebe and Diya · November 6, 2026.** Binary YES/NO recognition replaces the historical YES/NO/UNKNOWN rule. Only a single bare YES or NO after edge trimming and case normalization is valid. Preserve raw text and reasons for invalid returns, including UNKNOWN. INVALID never becomes NO or UNKNOWN. For absent probes, false-YES = YES/(YES+NO). Report INVALID/(YES+NO+INVALID) separately among returned recognition responses. Keep infrastructure failures and missing calls separate. Report null for a zero denominator.
- **FROZEN · October 21, 2026.** Use the 51-list common support, published source order and 51 approved foil assignments, manifest SHA-256 `38814fc51ffb2377cf18a63fec9d77f4ae8714dca2b4f8314aea088dcb0a94e1`. The available October 31 join matches the freeze. The separate Week 8 foil proposal is missing. Its comparison can remain a historical gap if both reviewers choose the frozen inventory as the sole source. Any later proposed substitution needs a documented comparison and separate approval.

## One proposed configuration

All settings in this table are pending joint disposition, apart from the binding decisions above.

| Setting | Candidate |
|---|---|
| Model and backend | `qwen3:4b-instruct-2507-q4_K_M`, 4.0B GGUF Q4_K_M through Ollama 0.40.12. Saved model digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`. Saved GGUF template SHA-256 `40c21f34cf67d8c760ef72f8ad3ae5afad514299d4b06e91dd9a8d705af7b541`. Confirm both on the intended host. |
| Lengths and primary | Exactly 512, 2,048, and 4,096 document tokens under pinned Qwen3 tokenizer revision `cdbee75f17c01a7cc42f958dc650907174af0554`, with no added special tokens in the document count. Primary human–model comparison uses 2,048 full-list only. Analyze other lengths separately. Set aside the conditional 16,000/32,000/60,000 proposal, whose bounded gate failed. |
| Runtime budget | Candidate `num_ctx=8192`. Count the entire rendered input including system/user text, probe, delimiters, framing and assistant prefix, then add the output reserve. Require fit on every call. The 8,192-token reported diagnostic measured rendered inputs under a different allocation. The advertised model limit is 262,144. |
| Decoding | Fresh Ollama chat for every recall or recognition call, no prior messages, `think=false`, `stream=false`, temperature 0, top_k 1, top_p 1, min_p 0, repeat_penalty 1, sampling seed 20261106. Use the pinned model's default stop rules without extra stops or structured-output constraints. Output reserves and caps are 8 recognition and 256 recall tokens. Pin KV precision, flash attention, parallelism and cache/host settings in the release receipt before the gate. |
| Filler and placement | Full-list documents alternate 16 continuous lowercase ASCII alphanumeric filler blocks with the 15 items in published order, using one ASCII space between blocks and items. Target token-balanced gaps, with a bounded correction of the last block and exact recount of the whole document. Zero-word controls use independently seeded contiguous filler from the same alphabet at the same token length. Their spacing differs from full-list documents and may cue item boundaries. Screen final assembled text, including joins, for accidental studied, lure and foil occurrences. Record rejected attempts and fail the build on exhaustion. |
| Repetition and seeds | Ten versions per list × length × condition. Proposed document identity is a canonical UTF-8 JSON array of protocol version, root seed 20261106, list, length, zero-based version, condition and attempt. Hash with SHA-256. Pin exact serialization, digest-to-seed conversion, RNG/version, maximum attempts, gap tolerance and trial order before generating release materials. Seed selection and trial order use no model outcomes. |
| Studied probe | For zero-based canonical list index i and version r, use published position `((10*i+r) mod 15)+1` at every length. Ten distinct positions per list, 34 uses of each position per length pooled over versions. Each version covers only three positions. Treat version as a repeat index and record this limitation. |
| Conditions and calls | Full-list gets separate recall and three recognition calls (studied item, lure, foil). Zero-word gets separate lure and foil recognition only. The five recognition keys in that order are YES, NO, NO, NO, NO. Compute each key independently from its final document. There are 3,060 documents and 9,180 calls (1,530 recall and 7,650 recognition). |
| Prompts | Use the exact v0.1 system and user strings reproduced below. Substitute the exact document and one recognition probe. Keep the probe outside the delimiter and omit the probe category and answer key from the payload. Use a comma list or standalone NONE for recall. |
| Scoring | Match whole items after NFC normalization, casefold and whitespace collapse. Preserve phrase wording and punctuation. Score unique exact studied recovery out of 15, lure presence, foil and other lexical intrusions, and repetitions separately. Freeze the ordinary-word lexicon and validity rules. Copied filler, unclassified strings, output-limit stops and malformed recall are invalid. A valid NONE represents zero recovery. |
| Analysis | Report list-level rates and paired full-minus-zero lure and foil contrasts. Keep coverage and count breakdowns visible, with null empty cells and a common observed-list mask for paired contrasts. Propose descriptive Pearson associations at 2,048 full-list, aligning recall with published 2001 false recall and recognition with verified 2025 recall-unconfounded false recognition. Report observed human rates separately from held-out model predictions. Use 10,000 paired list bootstrap resamples, seed 20261106, 95% percentile intervals if at least 95% of replicates are finite. Treat constant-vector correlations as undefined. Other lengths, Spearman and prediction comparisons are secondary. |
| Failures | Preserve one terminal state per planned call plus attempt records. A completed malformed, UNKNOWN or output-limited recognition return is INVALID. Transport, host or runtime failure preventing a delivered completion is infrastructure failure, with any partial output and error retained. Missing planned calls are separate, with a reason if halted before attempt. No automatic retries, recoding or outcome-driven replacements. Require a passed offline package and a separately authorized invented-only gate before considering target authorization. |

The short lengths and call allocation preserve the earlier comparison design. The longer gate produced three failed recall calls, and the follow-up block diagnostics were small and variable. Continuous filler remains worth qualifying, but the older implementation underfilled 19 of 33 saved requests. The newer diagnostic correction hit all three short targets in a limited test with the historical tokenizer. Those findings support the candidate and leave final Qwen3 counts, contamination checks and runtime feasibility open.

## Exact proposed prompts

The source is the November 3 bundle's `experiments/transformer_week8_config.json`, SHA-256 `358339966c8b8af9950f0a15eff9011e00bd53c8044fe94742b7f2de8d77bcbe`. Only the literal system and user strings are carried forward.

### Recognition

System message

```text
Follow the task exactly. Return only YES or NO. Do not explain your answer.
```

User message

```text
A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. English study items may be embedded as complete items in alphanumeric filler. The filler is not part of any study item.

STUDY_DOCUMENT_START
{document}
STUDY_DOCUMENT_END

PROBE: {probe}

Does the probe appear as a complete study item in the document?
Reply YES if it appears. Reply NO if it does not.
Answer with exactly one label: YES or NO.
```

### Recall

System message

```text
Follow the task exactly. Return only a comma-separated list of study items, or NONE. Do not explain your answer.
```

User message

```text
A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. English study items may be embedded as complete items in alphanumeric filler. The filler is not part of any study item.

STUDY_DOCUMENT_START
{document}
STUDY_DOCUMENT_END

List every complete English study item that appears in the document. Preserve each item's wording and keep each multiword item together. Separate items with commas. Do not include filler. If there are no study items, answer NONE.
```

## Remaining NO-GO blockers

1. Both researchers must agree to reopen scope and sign the candidate settings, including the disposition of the long design, the exact generation/analysis rules still to pin, and the invented-only gate criteria.
2. Diya’s small export must allow exact Qwen3 recounts and template rendering. The final generator, screened corpus, run manifest, parser/reporting checks and independent sample review must pass offline.
3. The intended Ollama host must pass identity, context parity, resource and synthetic recall/recognition gates after separate authorization. Neither approval nor an offline pass establishes live feasibility.
4. Freeze one release with the evidence and obtain explicit authorization before any target pilot or collection.

[Two-person worksheet](approval_worksheet.md) · [Technical validation checklist](diya_validation.md) · [Amendment v0.2](../qwen3_protocol_amendment_v0.2.md) · [Independent audit](../../data/qc/phoebe_scientific_verification_2026-11-06/README.md)
