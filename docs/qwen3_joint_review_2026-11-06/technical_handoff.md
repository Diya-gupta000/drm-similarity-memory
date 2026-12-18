# Technical validation handoff for Diya

**November 6, 2026 · Preparation only · NO-GO**

## Evidence to export for offline verification

Provide a versioned directory with a manifest of paths and SHA-256 digests, source commit IDs, and commands or dependency versions. Label original, corrected and derived records. Remove credentials and local machine paths from shared receipts.

| Supply | Exact items |
|---|---|
| Proposed historical foil inventory | `experiments/transformer_week8_foils.csv` and the generator/config revision that used it. Include canonical list, lure, foil, intended POS where recorded, and reasons for changes. If unavailable, record that explicitly. Use the frozen release for the candidate unless a separate revision is approved. |
| Historical Week 8 materials | `tools/build_transformer_week8_materials.py`, referenced `output/transformer_week8/context_inventory.csv`, document and trial manifests, verification reports and tests, and the config matching them. These are provenance for v0.1. |
| Final candidate code and materials | Generator, lexical screening rules, renderer, parser, aggregation, runnable config and dependency lock. Include both conditions, source receipt, canonical list ordering, RNG version, exact seed mapping, attempts and abort rules, expected inventory, offline test command and corpus/trial manifests. Label proposed or frozen status and the exact approvals bound to it. |
| Tokenizer and template | `Qwen/Qwen3-4B-Instruct-2507` at revision `cdbee75f17c01a7cc42f958dc650907174af0554`. Supply the tokenizer-only snapshot or acquisition manifest with immutable paths, file hashes and dependency versions. Include tokenizer JSON/config and any required vocab, merges, special tokens, chat-template files and offline-rendering options. Provide both exact HF and installed GGUF template bytes with separate hashes and document how parity is checked. |
| Reported recognition raw evidence | All 20 short-screen, 40 fresh 15-item, and 40 long 8,192 rendered-input calls supporting the 100/100 report, from `output/ollama_qwen3_4b_instruct_2507_q4_k_m/{screen,validation,drm-8192}.jsonl` and their source scripts. Include raw request, response, key, stop reason, input/output counts, tool version, model digest and errors. For the later 32k–48k and 36k diagnostics, export existing raw records and identify which are requests only. The November 3 bounded nine-call files are already available. |
| Model and backend receipt | Candidate tag `qwen3:4b-instruct-2507-q4_K_M`, digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`, 4.0B GGUF Q4_K_M, candidate Ollama 0.40.12. Provide saved or later authorized live inspection metadata, advertised limit, effective allocation, exact stop rules, KV cache precision, flash attention, parallelism, hardware and cache/warmup configuration. |
| Literal prompts | Candidate system/user strings from the archived `transformer_week8_config.json` prompts object, config hash `358339966c8b8af9950f0a15eff9011e00bd53c8044fe94742b7f2de8d77bcbe`. Provide exact JSON payload examples for both tasks, delimiter and probe placement, template application and request option overrides. |

## Offline exact-token and manifest acceptance

1. Verify assets, scripts, approvals and source manifests. Pin serializer and tokenizer versions. Rebuild twice in fresh directories with stable IDs and compare artifact hashes.
2. Count the exact serialized document string with added special tokens disabled. Require 512, 2,048 or 4,096 as selected and verify tokenizer round-trip. Compute each full rendered prompt with the approved chat template including role framing and assistant prefix. Require complete input plus the relevant reserve (8 or 256 in the candidate) to fit the approved effective allocation.
3. Test bounded correction for underfill and overshoot. If the budget is unreachable or contamination persists, stop the build and log attempt index, seed, measured count, hash and rejection reason. Screen the final decoded text, including joined boundaries. Verify exact study occurrences, original order, span integrity, no studied items in zero-word, and absent foil/lure in both conditions.
4. Verify manifest completeness, uniqueness, exact call cells, label keys derived from documents and outcome-independent selection. Archive document and prompt hashes and the manual sample selection rule. Phoebe independently reviews 18 selected contexts and the derived keys before outcomes exist.
5. Run fabricated parser/report fixtures. Check valid YES and NO, UNKNOWN, malformed, empty, truncation, infrastructure failure, missing planned ID, duplicates and denominator-zero cells. Test exact recall wording, NONE, output exhaustion, repeated items, copied filler and unclassified vocabulary against the proposed frozen lexicon and validity rules.

## Proposed live gate, subject to joint approval and separate authorization

Use only invented non-target materials. Reproduce the exact approved runner, task prompts, filler, paired controls, allocation and inference settings on the intended host. Record installed model identity and runtime settings before any request. The proposed design uses two fixed batches of ten invented 15-item sets at each of three lengths, with both conditions. Under the 9,180-call design's per-set allocation, that is 120 synthetic documents and 360 independent calls (60 recall and 300 recognition).

- **Input and runtime.** Require expected `prompt_eval_count` parity, no truncation or output-limit stops and complete per-call logs. Record cold and warm timing, active and wall time, memory, swap and observed failures. Jointly set numerical time, free-memory and swap guardrails before starting. Stop and retain evidence if a guardrail or frozen gate is breached.
- **Recognition.** Require every result to be valid and equal its known present/absent key. Include studied, invented absent-lure and invented foil probes in the approved cells. Derive the keys from text before inference.
- **Recall.** Require all returns valid, at least 95% exact unique recovery within each batch × length (at least 143 of 150 study items), and zero fixture lure, foil or filler intrusions. Freeze the ordinary-word vocabulary, repetition policy and scoring before running.
- **Disposition.** Hold both arms if either gate fails. Record diagnostics and request approval for a versioned change before a new gate. Obtain separate authorization for any target pilot or collection.

## Failure records and denominators

Record one terminal status per planned call and retain the raw transport/request record and all output received. Use `valid_yes` or `valid_no` for complete valid recognition and `invalid_return` for a returned model completion rejected by the task contract, including an output-budget stop. Record the original text and reason. Use `infrastructure_failed` for a transport, host or runtime failure that prevents a model completion from being delivered. Preserve any partial bytes and error separately. Use `missing` for an unmatched planned ID and distinguish intentionally unattempted calls in a stop report. Apply parallel validity categories to recall without imposing recognition labels.

Per list, length, condition and probe type report planned, attempted, returned, valid YES, valid NO, INVALID by reason, infrastructure-failed and missing counts. False-YES is YES/(YES+NO) for absent probes, and INVALID is INVALID/(YES+NO+INVALID) for returned recognition. Zero denominators are null. Keep partial output from a transport failure with its infrastructure record. No automatic retries, answer coercion or outcome-driven replacements are proposed.

Offline verification can establish file identity, text, exact counts with pinned assets, deterministic builds, parser behavior and expected keys. Live Ollama is required for installed identity, runtime prompt parity, completion behavior, stop reasons and resource measurements. The saved logs establish only the conditions they record.
