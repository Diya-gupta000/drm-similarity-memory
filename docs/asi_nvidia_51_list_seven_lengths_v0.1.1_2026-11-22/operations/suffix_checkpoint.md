# ASI NVIDIA v0.1.1 suffix checkpoint

2026-11-23, America/Los_Angeles

The frozen ledger passed verification. Offline archive replay confirmed the first 27 slots in exact order, with all hashes and scores intact. The protected outstanding manifest contains slots 28–4,284, starts with `trash-32000-s2-unrelated_foil`, and has SHA-256 `d9f695a20e2b23ca91170ca1fa5d1e73c3642ba5fb84c495a71a7a270e9b6533`.

The remaining workload allows 4,257 trials and up to 12 frozen retries. Independent maxima are 4,269 attempts, 1,091,576,195 input tokens, and 299,760 reserved output tokens. Applying the release's illustrative partner rates of $0.07 and $0.20 per million input and output tokens gives $76.47. Actual worst-case charges are unknown because the configured account tariff and hard spending limit were unavailable. Account-owner approval for the full exposure is required before dispatch.

Run from the repository root after recording account-owner approval in the protected authorization file. Its JSON fields are `manifest_sha256`, `initial_journal_sha256`, `maximum_budget` (with `prompt_tokens`, `max_output_tokens`, and `attempts` as above), `account_owner_approved_exposure`, and `minimum_start_spacing_seconds` at or above 2.05. Manifest and initial journal hashes are in the frozen release ledger and initial batch report.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/private/tmp/asi-week7-deps .venv/bin/python \
  docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/operations/resume_experiment.py \
  --authorization results/asi_nvidia_12_list_v1/validation_logs/51-v011-suffix-authorization.json
```

Use the same command after a clean interruption. A start without a finish requires reconciliation with the provider before dispatch. The collector journals the suffix separately, preserves the initial batch, and runs the frozen analysis only when all 4,284 trials are accounted for.

For the requested exploratory similarity analysis, use 512K as the reference length, selected before collecting or inspecting any new outcomes. It is the reference length of the earlier Phase 3 analysis. Treat all other lengths as sensitivity analyses and retain the frozen v0.1.1 analysis definitions.
