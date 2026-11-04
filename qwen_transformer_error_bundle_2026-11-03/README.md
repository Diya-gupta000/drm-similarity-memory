# Qwen transformer error evidence bundle

Prepared: 2026-11-03 (America/Los_Angeles)

This bundle contains the failed or method-invalid Qwen transformer diagnostics
that explain why the behavioral-LLM arm has not proceeded to scientific DRM
collection. No file in this bundle is a scientific critical-lure result. No
real critical lure has been tested with Qwen.

## Start here

Read these reports in order:

1. `docs/qwen_smoke_test_report.md` — the original 36-call synthetic run.
2. `docs/transformer_independent_validation.md` — independent answer-key and
   parser audit.
3. `docs/qwen_unknown_diagnosis.md` — full diagnosis, Qwen2.5 size gates, and
   later model/backend findings.
4. `docs/no_filler_model_selection_report.md` — cross-family comparison and
   the Qwen3 sampling-method correction.
5. `docs/ollama_qwen_recognition_report.md` — generic Qwen3 thinking-fragment
   failure and the successful instruct-model contrast.
6. `docs/transformer_week8_readiness.md` — the decisive long-context recall
   failure and current no-go decision.

## Failure 1: all-`UNKNOWN` smoke recognition and poor recall

- `output/qwen_smoke/actual_generations.jsonl` contains the 36 raw generation
  records. All 30 recognition calls literally emitted `UNKNOWN`. Recall was
  inconsistently formatted and three calls reached the output limit.
- `output/qwen_smoke/smoke_log.jsonl` contains earlier runner attempts and
  execution diagnostics.
- `output/qwen_unknown_diagnostic/diagnostic_pilot.jsonl` contains the 16
  short prompt/label variants. No tested variant generated `YES`.
- `experiments/qwen_smoke_config.json` freezes the original provisional
  prompts, revision, decoding, and document budgets.

## Failure 2: Qwen2.5 short-list recognition gates

- `output/qwen_recognition_gate/capability_gate.jsonl`: 0.5B model, 10/10
  present and 0/10 absent; it answered `YES` to everything.
- `output/qwen_recognition_gate_1_5b/capability_gate.jsonl`: 1.5B model, 5/10
  present and 10/10 absent.
- `output/qwen_recognition_gate_3b/capability_gate.jsonl`: 3B model, 7/10
  present and 10/10 absent.
- `output/qwen_recognition_gate_1_5b_logits/first_token_logits.jsonl` shows the
  strong absent-`NO` separation and unstable present boundary for the 1.5B
  model.
- `output/qwen_conversation_diagnostic/conversations.jsonl` is the control
  showing that the 0.5B and 1.5B checkpoints could still generate coherent
  conversation, solve `3 + 2`, and retain `LANTERN`.
- The corresponding `experiments/` files freeze the common gate and model-only
  overrides.

## Failure 3: cross-family and backend method problems

- `output/no_filler_model_selection/` contains every tested candidate. Phi
  missed one present multiword item after passing the screen. Granite produced
  many punctuated outputs that were invalid under the frozen exact-label
  parser. SmolLM2 missed most present probes.
- The saved Hugging Face Qwen3 outputs were 60/60 correct but do not establish
  the intended deterministic qualifier: Transformers restored the model's
  sampling defaults. The report records the correction; raw files remain
  unchanged.
- `output/ollama_qwen3_4b/screen.jsonl` contains the generic Qwen3 failure: all
  20 calls began thinking traces and exhausted the eight-token allowance before
  producing a label.

The later non-thinking Qwen3-4B-Instruct Ollama runs passed recognition and are
described in the report, but their successful raw output files are not included
in this failure-focused bundle.

## Failure 4: proposed long-context recall

- `output/transformer_runtime_validation/runtime_results.jsonl` is the original
  raw nine-call record.
- `runtime_results_rescored.jsonl` preserves a derived scoring/timing correction
  without modifying the original.
- `summary.json` is the corrected summary; `summary_original.json` preserves
  the earlier derived version.
- `runtime_validation_report.md` is the shortest human-readable account.
- The `requests/`, `documents/`, `answer_key.json`, and
  `prepared_materials.json` files make each failure independently auditable.

All nine calls completed and all six binary recognition answers were correct.
All three recall calls copied alphanumeric filler, recovered 0/15 studied
items, were invalid under the proposed parser, and stopped at the 256-token
output limit. Runtime input counts matched offline counts, so no detected input
truncation explains the result.

## Prompt provenance

- `docs/QWEN_PROMPT_LOG.md` records every exact Qwen payload before its request.
- `docs/MODEL_SELECTION_PROMPT_LOG.md` provides the corresponding broader
  candidate-selection request history.

The JSONL records also preserve exact message arrays, rendered-prompt or token
count provenance where available, raw continuations, parsed labels, stopping
information, model revisions, and generation settings.

## Integrity

`SHA256SUMS` at the bundle root records every packaged file other than itself.
