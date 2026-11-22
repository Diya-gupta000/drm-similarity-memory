# ASI Week 7 preparation

Prepared November 22, 2026 for the December 28, 2026–January 3, 2027 planning period.

| Work | Deliverables |
| --- | --- |
| Internal ASI abstracts and student fair-writing worksheet | [Full](abstract_250_words.md), [concise](abstract_150_words.md), [Synopsys](abstract_science_fair.md) |
| Evidence and paper section | [Hypotheses](hypotheses_and_expected_outcomes.md), [timeline](exploratory_vs_prospective.md), [human results](human_memory_results.md) |
| Protocol and executable analysis | [Manifest audit](manifest_freeze_audit.md), [scoring](scoring_validation.md), [notebook](analysis_notebook.ipynb), [analysis](analyze.py), [raw archive replay](archive.py), [validation](analysis_validation.md), [gate roster](gate_roster.json) |
| Run release and competition paperwork | [API](api_feasibility_and_costs.md), [mentor packet](mentor_approval_packet.md), [approvals](approval_checklist.md), [fair](science_fair_deadlines_and_forms.md), [readiness](final_readiness_report.md) |

## Reproduce offline

From the repository root, run the commands below. Set the notebook kernel’s working directory to the repository root or the Week 7 directory. The notebook also explains how to use an authorized closed archive.

```sh
week7=docs/asi_week7_final_protocol_2026-12-28
scratch=$(mktemp -d)
python "$week7/validate.py" "$scratch/synthetic-test"
python "$week7/prepare_gates.py" "$scratch/gates"
cmp "$scratch/gates/gate_roster.json" "$week7/gate_roster.json"
```

The analysis and fixture tests use Python 3.9+ standard libraries. The gate builder uses the frozen release’s pinned Jinja2 and tokenizers (3.1.6 and 0.22.2) and the archived Git object. It writes only local files. Full release and gate regeneration also require the historical long-context builder and October foil release present in the originating workspace. The results tables and analysis checker run from the committed frozen ledger.

## Archive contract

The frozen design stays in the [v1.0.0 release](../asi_nvidia_12_list_protocol_v1_2026-11-19/). Use a unique run subdirectory under each local stage in `results/asi_nvidia_12_list_v1/`. The directory-level ignore rules protect local contents. Save gate receipts under `gate_receipts` and attempts, canonical requests, documents, terminal journal and raw provider bodies under `raw_responses`. Use separate `scored_trials`, `analysis_tables`, `figures`, `validation_logs` and `scientific_reports` areas for reviewed outputs. The analyzer writes a fresh output bundle with CSVs, JSON and SVG. Synthetic analysis fixtures and generated outputs belong in a temporary directory outside the scientific tree. Record manifest, config, scorer and script digests alongside derived results.

Export single-run `terminal.jsonl` from the terminal journal. Each line must contain `call_id`, `payload_sha256`, Boolean `attempted` and `integrity_ok`, nullable `finish`, and nullable `text`. The approved collector derives compatibility from transport/HTTP, payload, provider ID, prompt tokens and response schema. Keep the raw completion and attempt IDs linked to that export. An absent receipt scores missing. Use a closed, independently reconciled export for a scientific report. A partial replay is a diagnostic snapshot. Keep the full planned denominator in every run.

For raw replay, run `python "$week7/archive.py" RUN_DIRECTORY TERMINAL_JSONL`. The raw attempt ledger is `attempts.jsonl`. A start row carries `event="start"`, `call_id`, integer `attempt` and a relative `request` filename containing canonical request bytes. A finish row carries `event="finish"`, the same call and attempt number, `http_status` (or `transport` for a connection error or timeout), and `response` plus `response_sha256` when a body is available. Keep the frozen run metadata and full timestamps in the archive. The projector checks frozen first-attempt order, retry identity and budget, exact request bytes, raw-body hashes and provider response compatibility. It refuses an unresolved in-flight attempt. Authorization, timing and pause rules remain the responsibility of the dispatcher and independent review.

To create the local areas on a fresh checkout:

```sh
mkdir -p results/asi_nvidia_12_list_v1/{gate_receipts,raw_responses,scored_trials,analysis_tables,figures,validation_logs,scientific_reports}
```

A future collector must lock the run directory to one dispatcher and durably write an attempt-start record before dispatch. On resume, reconstruct the next slot and cumulative retry count from the saved order and journal. A start without a completion is ambiguous and must pause for reconciliation. Do not blindly resend. Valid, capped and malformed terminal replies stay terminal. Use the frozen retryable HTTP and transport conditions, spacing and budget. Write raw bytes and metadata before terminalizing each slot. Quota exhaustion, integrity failure, or version mismatch pauses collection. Keep authorization headers and credentials out of all archives. Check the final archive and its digest before scoring. The Week 7 analyzer rejects duplicate terminal rows and mismatched payload digests. Live runner qualification remains an explicit release gate.
