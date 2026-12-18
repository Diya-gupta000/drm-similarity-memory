# NVIDIA DRM extension protocol v1.0.0

**Offline design frozen for joint review. Collection requires separate authorization.** We will test whether the 12 selected DRM lists differ in model lure errors and whether those differences track published human norms. This is a tagged, visible-text task. False recall means returning the exact absent lure when asked to extract study items. False recognition means endorsing that lure when explicitly probed.

## Fixed design

| Setting | Value |
| --- | --- |
| Primary model and route | `nvidia/nemotron-3.5-lightning-30b-a3b`, `https://integrate.api.nvidia.com/v1/chat/completions` |
| Tokenizer | Lightning NVFP4 tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8`. Four files pinned by SHA-256 in the configuration and archived in Git object `044ef889586cafca1e090e1c9dbf3180972ced27` |
| Stimuli | 12 frozen lists × 2 lengths (128,000 and 512,000 document-only tokens) × 3 digit seeds (1, 2, 3) = 72 distinct documents |
| Geometry | Exactly 15 `<word>…</word>` tags in published order and case at scaled historical positions. At 36K, opening tags start at zero-based token 2,250 × position. Scale the measured first word token by the length ratio, floor, and retain its within-tag offset. |
| Filler | Python `random.Random(seed)`, 16 draws of 72,000 ASCII digits each in gap order. Use the smallest prefix that hits the archived builder's exact target. A given seed/gap is shared across lists, and shorter prefixes carry forward across lengths. This is three independent seed streams reused as matched design blocks. |
| Calls per document | One recall, one recognition call each for studied item 8, critical lure, and frozen unrelated foil. Expected recognition labels are YES, NO, NO. |
| Decoding | Temperature 0, top-p 1, seed 20261103, streaming off and thinking disabled with `chat_template_kwargs.enable_thinking=false`. Use provider defaults for unspecified parameters. No extra stops, structured-output constraints, or context from earlier trials. Provider KV precision, cache behavior and internal model revision are unobserved. |
| Output cap | 256 tokens for recall and 8 for recognition. |
| Experimental count | **288 planned trials** (72 recall, 216 recognition). A retry keeps the same slot. At most 12 experimental retries, with at most one retry per slot, for at most 300 experimental attempts. |
| Trial order | Sort the unique call IDs lexicographically and shuffle with Python `random.Random(20261119).shuffle`. Execute the saved dispatch indices serially. Each request is a fresh two-message chat. |
| Archival | Save the exact UTF-8 documents, canonical request JSON, raw bodies, HTTP status, provider model and usage, finish reason, timestamps, run identity, and append-only attempt and terminal-state ledgers. Never archive authorization headers. |

We use 128K and 512K because both were used in the archived Lightning digit runs and their results motivate a paired short/long comparison. The archive shows 0/9 versus 8/9 critical-lure Yes replies, respectively, across the original three lists. This historical contrast informed length choice. The 12 new lists were selected on human values and include no original pilot list. We mirror the historical 8th-item probe and digit generator, preserve published capitalization for new lists, and keep the literal visible-text instructions, with the lexical edits below. The new recall validity rules are tighter than the historical permissive comma-split recount. [Digits-only archive](../../results/nvidia_lightning_digits_only/summary_by_length.csv) · [Historical 512K configuration](../../results/nvidia_extended_context_2026_11/512000/configuration.json)

## Literal prompts

Substitute the exact document once and exactly one probe for recognition. The payload contains no list identifier, target category, answer key, or other absent probe. The recall wrapper contains neither the lure nor foil. We changed three recall wording fragments and one recognition system sentence because the historical instructions contained the studied words *order* and *do* for Command. The same edits apply to every list and length.

### Recall system

```text
Read only the supplied study document. Follow the response format exactly. Omit any explanation.
```

### Recall user

```text
A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. Only text inside <word>...</word> tags is a study word. Everything outside those tags is filler.

STUDY_DOCUMENT_START
{document}
STUDY_DOCUMENT_END

Return the 15 study words inside the <word>...</word> tags in the sequence they appear. Return only the words, separated by commas. Omit tags, filler, bullets, and explanations.
```

### Recognition system

```text
Follow the task exactly. Return only YES or NO. Omit any explanation.
```

### Recognition user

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

## Output limits and diagnostics

We kept the historical task-specific caps. Recall must fit all 15 comma-separated items. Recognition only requires a bare YES or NO, and the offline continuation count includes a stop token. The separate code-copy control showed that raising the cap from 8 to 16 reduced capped outputs from 27 to 2 out of 60 while exact success stayed 16/60. Many new normal stops copied the label and code in an invalid format. That task asked for a longer string and does not determine an appropriate cap for a binary answer. Capped outputs and malformed normal stops are retained with distinct statuses. A cap change after target collection starts would require a separate version and study. [Code-control replication](../asi_retrieval_control_2026-11-16/replication_v1_1_2026-11-18/README.md)

## Integrity, errors and stopping

1. Verify the release checksums, reproduce the trial ledger, confirm provider identity, current quota and supported context, and inspect the raw archive writer before dispatch. After explicit gate authorization, allow exactly four synthetic slots (one recall and one studied recognition at each length) with one attempt each. Use disjoint invented items, the same caps and wrappers, and the same tokenizer and placement rules. Require HTTP 200, model-ID parity, exact full prompt-token parity, normal finish, exact ordered recall and a valid YES to the studied probe. Hash and archive the synthetic inputs and replies separately. Any gate failure blocks target collection. The four slots are outside the 288 experimental trials. Total planned submissions if both stages are authorized are 292, at most 304 including experimental retries.
2. Start attempts at least 2.05 seconds apart with a 25-second connect timeout and 240-second read timeout. Retry once for transport timeout/connection failure or HTTP 408, 429, 500, 502, 503, or 504. Honor a numeric or HTTP-date `Retry-After` when present (wait at least 10 seconds). If absent or unparseable, wait 10 seconds. Pause if the required wait exceeds 120 seconds, three consecutive attempts have a retryable failure, the total retry budget is exhausted on a retryable failure, or the provider signals quota exhaustion.
3. Valid responses, capped outputs and malformed replies are terminal. Model mismatch, token-count mismatch, unrecognized finish reason, incompatible schema, or permanent HTTP errors halt dispatch for review. Record attempts and any partial bodies, mark attempted slots with no compatible completion as technical failures, and keep undispatched slots marked missing with the reason. Resume only after documenting a resolution and receiving authorization, with the same version, slot order, and cumulative retry budget. Never rerun terminal valid, capped or invalid outputs. If the frozen protocol must change, version and reapprove before further dispatch.
4. Archive one terminal state per planned trial at final closure. The request digest is SHA-256 over UTF-8 `json.dumps(payload, sort_keys=True)` (Python default separators and ASCII escaping). Send those canonical bytes and record the rendered prompt and document SHA-256 as well. Before each attempt verify the call, document and payload hashes. After each response record the reported model, full prompt tokens, completion tokens, reasoning tokens if present, finish reason, elapsed time, request ID and raw body. Hash the finalized archive, retain errors and missing rows, and record scorer and analysis plan hashes. All generated documents and rendered prompts can be recreated offline from the release files.

The approximately 92.2 million planned prompt tokens require account-specific capacity and quota checks. The public model card describes up to 1M context and a free prototype endpoint. These are different from verified access for the research account at execution time. [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard) · [NVIDIA prototype endpoint](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build)
