# ASI Phase 3 expanded NVIDIA experiment

**November 22, 2026 · Complete.** All 288 target trials finished and passed technical checks. Use the [completed results and figures](phase3_completion_report.md) and the [Phase 4 handoff](completed_results/phase4_handoff.md). Raw NVIDIA responses remain in the protected results tree.

- [Continuation checkpoint and remaining manifest](remaining_run_status.md)
- [v1.0.1 live gate results](gate_continuation_report_v1.0.1.md)
- [Collector qualification and four-gate command](gate_release_readiness.md)
- [Failed gate investigation](gate_failure_investigation.md) and [final amendment](gate_acceptance_amendment_v1.0.1.md), and [reported agreement](gate_acceptance_adoption_v1.0.1.md) and [offline technical assessment](gate_assessment_v1.0.1.md)
- [Execution and approvals](execution_status.md), [gate report](technical_gate_report.md), [initial batch QC](initial_batch_qc.md), [independent input receipt](recognition_qc_receipt.json)
- [All planned slots](complete_trial_audit.csv), [recognition](recognition_results.csv), [recall](recall_results.csv), [list summaries](list_level_summary.csv), [human–AI](human_ai_comparison.csv), [BAS–AI](bas_ai_comparison.csv), [length and probe contrasts](length_comparison.csv)
- [Statistical analysis](statistical_analysis.md), [independent replay](independent_scoring_replay.md), [main results](main_results_report.md), [interpretation](interpretation_and_limitations.md), [figure index](figures/README.md), [completion report](phase3_completion_report.md), [Phase 4 handoff](phase4_handoff.md)

The original roster CSVs linked above preserve the pre-collection snapshot. Use the completed results for scientific analysis.

## Offline reproduction

From the repository root, set `phase=docs/asi_phase3_expanded_experiment_2026-11-22`. Run `python "$phase/verify_inputs.py" NEW_RECEIPT.json` with the pinned tokenizer environment described in Week 7. Run `python "$phase/replay.py" --unrun NEW_DIRECTORY` for the roster-only bundle, or `python "$phase/replay.py" --raw-run CLOSED_RAW_DIRECTORY NEW_DIRECTORY` for an authorized closed archive under the Week 7 contract. A raw replay writes protected derived tables, a receipt and the existing Week 7 analysis output. Keep raw response bodies, literal recall sequences and unreviewed derivatives in the ignored results location. [Week 7 archive contract](../asi_week7_final_protocol_2026-12-28/README.md)
