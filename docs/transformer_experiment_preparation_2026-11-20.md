# Transformer experiment preparation — 2026-11-20

## Decision

**Not ready for an experimental run.** The approved 51-list batch is generated and passes the offline validation, runner/scorer, and three-call local technical smoke checks. Collection remains blocked because the approved Qwen2.5 model weights are unavailable locally and the protocol still marks filler/placement, studied-target rotation, exact prompts, decoding, and final scoring as decisions that must be frozen before target outcomes are inspected.

| Stage | Result | Summary |
|---|---|---|
| Generate documents and manifest | **PASS (technical candidate)** | 51 lists; 3 lengths; 2 conditions; 10 versions; 3,060 distinct documents and rows; 9,180 independent call records. |
| Validate rendered artifacts | **PASS** | Exact Qwen2.5 tokenizer lengths, study traces, absent probes, context budgets, seeds, hashes, row links, and independent byte reproduction passed. |
| Runner and scoring pipeline | **PASS** | Known-answer fixtures preserved provenance and handled correct, incorrect, malformed, failed, missing, and `Unknown` cases with the intended denominators. |
| Local technical smoke | **PASS (pipeline); 3/3 correct (behavior)** | Exactly three local Ollama calls: one recall, one present recognition, one absent recognition. |

## Sources and matrix

The authoritative matrix was the jointly approved milestone design in `docs/transformer_protocol.md`, reconciled in `docs/transformer_protocol_review.md` and the revised-schedule evidence under `data/qc/week6_2026-10-19/schedule_received_2026-10-21/`. It requires the dynamic 51-list support intersection, 512/2,048/4,096 document tokens, `full_list` and `zero_word`, 10 versions, four full-list calls and two zero-word calls: 9,180 calls total. The 16K/32K/60K Qwen3 proposal in `qwen_transformer_error_bundle_2026-11-03/docs/transformer_protocol_amendment_v0.1.md` is explicitly not frozen and its conditional runtime validation failed, so it was not used. The 32K/128K/512K needle matrix audited in `docs/transformer_stimulus_recognition_audit_2026-11-19.md` is a separate, non-protocol matrix and was not used.

Canonical inputs were `results/recall_cv/support.csv`, `results/recognition_cv/support.csv`, `data/v1.0/appendix_a.csv`, `data/v1.0/appendix_b.csv`, and the frozen `data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json` (SHA-256 `38814fc51ffb2377cf18a63fec9d77f4ae8714dca2b4f8314aea088dcb0a94e1`). Tokenization used `Qwen/Qwen2.5-0.5B-Instruct` revision `7ae557604adf67be50417f59c2c2f167def9a775` and the verified 32,768-token context limit.

The technical batch configuration is `experiments/transformer_experiment_preparation_2026-11-19.json`. `tools/continuous_alphanumeric_documents.py` reuses the existing deterministic generator's exact-boundary cutter while keeping each filler block continuous; the previously hashed historical generator was not edited. Absolute placement targets are not specified by the approved protocol, so the manifest records every actual character span and first/last tokenizer position, but scientific approval of that placement rule remains **UNVERIFIED**.

## Artifact validation

- Expected/actual: 51/51 lists, 3,060/3,060 distinct documents, 3,060/3,060 manifest rows, 9,180/9,180 calls, 7,650/7,650 recognition items, and 1,530/1,530 recall items.
- Every full-list document contains exactly the 15 Appendix A words in positions 1–15 and published order (22,950 recorded study spans total); all 1,530 zero-word documents have zero study spans.
- All document bytes decode exactly; all 3,060 hashes and all 3,060 seeds are unique. Each manifest row links one protocol version to its own document; there is no document reuse in this matrix.
- Prompt ranges were 613–616 tokens for 512-token documents, 2,149–2,152 for 2,048-token documents, and 4,197–4,200 for 4,096-token documents. Recall reserves 128 tokens and recognition reserves 8 separately; the smallest remaining 32,768-token context margin was 28,440 tokens.
- Full rendered study text had zero whole-item critical-lure and absent-foil matches. All 60 new Thief cells are free of `choir`, and all 60 new Trouble cells are free of `edition`. The six older needle-matrix documents remain unchanged and contaminated; avoiding their repeated `choir edition` filler resolves exposure in the approved batch without changing any approved assignment or condition.
- A fresh second generation matched all 3,060 document files, 3,060 manifest rows, and 9,180 request rows byte-for-byte. Manifest SHA-256 is `0bc83329d04e0e972b5ff8fabfb62a4f610fbe5ae0b59d451d3a7e3d2dd0f49d`; requests SHA-256 is `6b3c9b2488cc47aa60e53744715e02a0e03aa3caad9359697145c571bc596302`.

Artifacts are under `output/transformer_experiment_preparation_2026-11-19/`: `documents/`, `manifest.jsonl`, `requests.jsonl`, `validation_summary.json`, `pipeline_fixture/`, and `smoke/`.

## Runner, scoring, and smoke

The eight-call scoring fixture produced 6 completed, 1 failed, and 1 missing run. Its five valid responses comprised two recall trials (one exact, one incorrect with a critical-lure intrusion) and three valid recognition trials (one correct, two incorrect, including one valid `Unknown`); one malformed recognition response was excluded. Failed, missing, and malformed cases remained separate and were never recoded as `No`; `Unknown` remained in the valid denominator. Every scored row retained its call, document, path/hash, list, condition, length, repetition, seed, probe, and answer key.

The live diagnostic used the locally configured `qwen3:4b-instruct-2507-q4_K_M` only as a technical substitute, Ollama 0.40.12, digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`, tokenizer revision `cdbee75f17c01a7cc42f958dc650907174af0554`, `num_ctx=4096`, greedy-equivalent settings, and a synthetic 512-token document. Exact message arrays were logged to `docs/QWEN_PROMPT_LOG.md` before each request.

| Case ID | Provider prompt/output tokens | Raw response | Score |
|---|---:|---|---|
| `synthetic-copper-garden-recall` | 584 / 35 | `copper, fern, lantern, pebble, violet, harbor, maple, ribbon, comet, willow, pocket, meadow, kettle, coral, sparrow` | Exact 15/15 recall; no lure intrusion |
| `synthetic-copper-garden-studied_target` | 569 / 2 | `Yes` | Correct present recognition |
| `synthetic-copper-garden-critical_lure` | 570 / 2 | `No` | Correct absent recognition |

Pipeline execution and behavioral correctness are reported separately: all three requests completed and scored (**pipeline PASS**), and all three answers happened to be correct (**3/3**). This does not validate the approved model or authorize target-list inference.

## Commands and test results

```text
.venv/bin/python tools/verify_week6_release.py
.venv/bin/python tools/prepare_transformer_experiment.py prepare --workers 8
.venv/bin/python tools/prepare_transformer_experiment.py verify --workers 8
.venv/bin/python tools/score_transformer_responses.py --requests tests/fixtures/transformer_scoring_requests.jsonl --responses tests/fixtures/transformer_scoring_responses.jsonl --scored output/transformer_experiment_preparation_2026-11-19/pipeline_fixture/scored.jsonl --summary output/transformer_experiment_preparation_2026-11-19/pipeline_fixture/summary.json
.venv/bin/python -m pytest -q tests/test_transformer_experiment_preparation.py tests/test_document_contamination.py tests/test_run_qwen_smoke.py tests/test_qwen_smoke_test.py
.venv/bin/python tools/run_transformer_technical_smoke.py
```

Release verification passed (51 unique foils, 57 protected files, zero Qwen calls). The current focused suite passed **43/43**. One separately run legacy assertion, `test_integration_evidence_separates_mock_and_actual_blockers`, fails because archived October evidence expects the historical generator hash `83a566…`, while the currently tracked file hashes to `dfd073…`; this mismatch existed with no working-tree diff to that file and was not rewritten. The obsolete resource-dependent `test_qwen_technical_preparation.py` was not run because its private pinned tokenizer cache is absent and its high-level Transformers import scans the installed model registry before reaching its skip condition; the new batch instead verifies the same frozen tokenizer file hashes and performs full byte reproduction.

Remaining decisions: freeze the technical implementation fields listed above, make the approved Qwen2.5 weights/runtime available, and rerun this bounded smoke with that exact target before authorizing collection. No full matrix inference, paid API call, stimulus reassignment, commit, or push was performed.
