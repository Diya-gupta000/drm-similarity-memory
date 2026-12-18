# Diya’s Qwen3 technical validation checklist

**November 7, 2026 · NO-GO · Evidence export and validation plan**

## Export small files for offline review

- [ ] **Identity and configuration.** Saved Ollama version, exact tag/digest, GGUF template bytes, stop rules, advertised and effective context, KV precision, flash attention, parallelism and cache settings. Include source commit IDs and the literal prompt payloads.
- [ ] **Tokenizer only.** The pinned Qwen3 tokenizer files and dependency versions, or immutable acquisition paths with file hashes. Include tokenizer JSON/config, required vocabulary, merges and special-token assets, HF chat template and offline rendering options.
- [ ] **Candidate build package.** Versioned generator, screener, renderer, runner/parser, aggregation code, dependency lock and configuration. Include bounded exact-fit and contamination attempt logs, corpus and trial manifests with IDs, lengths, spans, seed/attempt, keys and document/payload hashes, plus a way to access the exact text for recount. Provide the read-only build and verification commands.
- [ ] **Historical evidence, if available.** Export `experiments/transformer_week8_foils.csv` with the version that used it, and the raw request/response logs supporting the 20-call screen, 40 fresh trials and 40 long 8,192 rendered-input parity cases. The reported successful files are `screen.jsonl`, `validation.jsonl` and `drm-8192.jsonl` under `output/ollama_qwen3_4b_instruct_2507_q4_k_m/`. Keep any target-outcome records out of this review. Missing historical files can stay documented if the frozen inventory and new synthetic gate supply the evidence for this candidate.

The export needs no model weights. Supply a file manifest and retain versioned originals. Keep credentials and private machine paths out of shared receipts.

### Verify SHA-256 integrity

From the root of the export directory, run the first command to create the manifest. From the root of the received directory, run the second command to verify it. Require every listed file to pass, and compare the received file inventory to the sender’s export so unexpected files are visible. Share the manifest digest separately with the version or source commit.

```sh
LC_ALL=C find . -type f ! -path './SHA256SUMS' -exec shasum -a 256 {} + | LC_ALL=C sort > SHA256SUMS
shasum -a 256 -c SHA256SUMS
shasum -a 256 SHA256SUMS
```

## Pass offline before requesting live authorization

- [ ] Verify the frozen source hash and rebuild in two scratch directories. Require identical hashes, 3,060 unique documents, 9,180 distinct calls and the approved cell counts.
- [ ] Recount every final document using the pinned Qwen3 tokenizer with no added special tokens. Require exact 512/2,048/4,096 counts, text round-trip and complete rendered input plus 8/256 reserved tokens within the proposed allocation. Test both underfill and overshoot. Save failures and reject any off-target text.
- [ ] Screen every final document including joins. Verify the 15 exact studied spans in published order in full-list, none in zero-word, and absent lures and foils in both. Derive all five recognition keys from actual document text. Phoebe independently reviews 18 preselected contexts and their keys before any outcomes exist.
- [ ] Test raw-output preservation and separate reporting for valid YES/NO, INVALID returned text including UNKNOWN, output-limit stops, infrastructure failures with any partial output, and missing planned calls. Verify false-YES and INVALID denominators, zero-denominator nulls, and the recall parser and lexicon on fabricated outputs.

## On Diya’s intended Ollama host, after separate authorization

- [ ] Verify the installed digest and exact template and record effective context, KV/flash attention, cache, parallelism and host settings. Confirm runtime input-count parity and log stop reasons, cold/warm and wall times, memory and swap. Agree on numerical time and resource guardrails before starting.
- [ ] Run the frozen **invented-only** feasibility gate once authorized. Proposed design is two batches of ten invented lists at each length, with both conditions and the candidate call allocation. That gives 120 documents and 360 fresh calls, including 60 recall and 300 recognition. Require all calls to complete, prompt parity, and no truncation or output-limit stops. Require all recognition returns to be valid and correct. Require all recall returns to be valid, at least 143 of 150 unique studied items recovered in each batch × length, and zero invented lure, foil or filler intrusions.
- [ ] Export per-call requests, keys, outputs and statuses plus the run summary and telemetry. If either arm fails, keep the study NO-GO and review any proposed change before retesting. A successful synthetic gate qualifies only the tested configuration. Target work needs separate authorization.

[Protocol candidate](protocol.md) · [Approval worksheet](approval_worksheet.md) · [November 6 technical handoff](../qwen3_joint_review_2026-11-06/technical_handoff.md)
