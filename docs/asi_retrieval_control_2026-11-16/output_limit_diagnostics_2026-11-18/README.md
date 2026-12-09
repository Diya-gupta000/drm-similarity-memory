# ASI output-limit audit

We diagnosed the eight-token baseline using its raw archive. No new calls were sent. We reproduced the frozen scores and prepared an unsent 16-token replication proposal.

- [Diagnostic report](diagnostic_report.md) and [scoring replay](scoring_replay.md)
- [All 27 capped responses](output_limit_trials.csv), [exclusions by condition and seed](exclusion_by_condition.csv), and [17 wrong-code and false-alarm replies](wrong_code_audit.csv)
- [Follow-up proposal](followup_protocol_proposal.md) and [proposed payload hashes](proposed_16_token_hashes.csv)
- [Machine-readable receipt](audit_receipt.json) and [original Week 3 report](../collection_results_2026-11-18/baseline_run/week3_report.md)

## Reproduce offline

Use Python 3.12, tokenizers 0.22.2 and Jinja2 3.1.6, plus the pinned historical tokenizer Git object. From the repository root, run the script against the owner-only archive in a new output directory.

```sh
python -B docs/asi_retrieval_control_2026-11-16/output_limit_diagnostics_2026-11-18/audit_archive.py \
  .week13-derived/asi-retrieval-control-2026-11-18/collection.sqlite3 \
  "$NEW_AUDIT_DIR"
```

At the start of the audit, branch `codex/human-arm-one-command-reproduction` was at `74ff38fe57148967dae1b4be80d8f4e2faa903a0`. Git reported seven modified tracked files and 2,549 untracked files including the prior ASI artifacts. The tracked changes were `.gitignore`, `AGENTS.md`, `README.md`, `docs/project_plan.md`, `docs/public_updates.json`, `docs/research_log.md` and `experiments/transformer_comparison.py`. The SQLite archive SHA-256 is `1669ebd6da2f652f3bb5158cca9d23118deff21d3f4b906118c4e4d7686e51b5`. We used AI assistance for software and reporting. All observations come from previously archived replies or explicit local tokenizer checks.
