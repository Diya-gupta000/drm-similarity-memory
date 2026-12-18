# Week 8 Qwen3 preparation — NO-GO

Start with `repository_recheck.md`: it answers the updated request to check Diya's files after pulling GitHub. The live remote has only main at a6d955c; the requested Qwen3/Ollama report, drm-8192.jsonl and matching runtime/results are still missing. `remote_recheck.json` preserves the live read-only queries.

`scientific_decisions.md` compares short and long designs and lists every pending joint choice. `analysis_specification.md` and `proposed_prompts.json` specify proposed prompts/scoring/analysis with explicit departures. None amends or approves the existing protocol.

Prepared artifacts:

- `approved_stimuli_joined.json`: 51 frozen approved assignments joined to all 15 source-order words. `derived_policy_input.csv` adapts those approved rows to the existing lexical gate's historical column names.
- `model_verification.json`: missing actual model/tag/digest/runtime verification fields, all explicitly blocked.
- `run_manifest_historical_short.jsonl` and `run_manifest_proposed_long.jsonl`: each has all 9,180 unique planned trial identities (3,060 document identities), proposed seeds/targets/prompt version/ground truth/output limits/decoding. These are alternative **PROVISIONAL — NOT APPROVED FOR EXECUTION** planning inventories. Immutable digest, actual document/prompt checksums and counts are null. `manifest_validation.json` and `independent_plan_verification.json` check counts, required field presence, condition/probe allocation, seed consistency and byte-identical replanning. They are not complete executable manifests.
- `audit_selection_plan.json`: predetermined sample, seed 20261031, High/Bread/King × both conditions × six alternative lengths = 36 slots. It does not authorize combining the designs.
- `context_samples.md` / `.jsonl`: explicit blocked export and empty data file; **zero Qwen3 documents generated**. `token_count_report.json` similarly records zero counts and the blocker. No earlier Qwen2.5 context is substituted.
- `human_review_worksheet.md` / `.csv`: 180 blank judgments across five criteria; actual review must wait for actual texts. No review is approved.
- `automated_qa.json`: PASS for 51-list source coverage; BLOCKED for each actual-document/tokenizer/prompt/capacity check. The previously reported long-context recall FAIL is labeled user-reported, not independently verified.
- `preparation.py`: deterministic offline planner and proposed generator, no inference/API client. Optional exact local GGUF vocabulary backend checks the supplied manifest/GGUF hash linkage and fails without evidence. It is **not integration-tested against the missing Qwen3 model**. Its `llama_cpp` dependency has not been installed or validated here; GGUF receipt flags require real reviewed evidence, not self-certification. Plain raw prompt format is only a proposal. No claim of Ollama prompt-count parity is made.
- `scoring.py`: proposed strict whole-item recall/recognition parsing. `test_preparation.py` / `focused_tests.txt`: 12 source/planning/fabricated-response contract tests pass. `verify_plans.py`: separate saved-file identity-manifest checks, not actual model/tokenizer validation.
- `preservation_baseline.json` / `preservation_verification.json`: hashes protecting 523 pre-existing files; journal/public updates are the only expected existing-file edits.

Safe reproduction (no network, model load or inference):

```sh
python3 -B data/qc/week8_qwen3_preparation_2026-10-31/test_preparation.py
python3 -B data/qc/week8_qwen3_preparation_2026-10-31/verify_plans.py
```

The planner can recreate the planning exports with `preparation.py` and no arguments. Do not run it over worksheets once human entries exist. The optional `--tokenizer-receipt ... --fresh-context-directory ...` generator is blocked until the exact model assets, validated backend and accounting evidence exist; it requires a new directory and never generates model responses. Reconcile its proposed settings with the missing successful configuration before adoption. No model weights were downloaded, no target DRM responses were inspected/generated, and no experiment was run.
