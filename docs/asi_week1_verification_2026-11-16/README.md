# ASI Week 1 verification | November 16–22, 2026

The offline scientific checks passed for the available archive. All 315 unique Lightning recall replies were independently rescored and matched the original scores and input-token counts. The existing human and recognition audits remain the authoritative interpretations. Seeded random digits remain the primary AI filler, with all four historical recall fillers represented in the recount.

| Start here | Contents |
| --- | --- |
| [Week 1 completion summary](week1_completion_summary.md) | Six work items, attribution, completion and handoff status |
| [Recall verification](recall_verification.md) | Exact recall results, response diagnostics, token parity and retries |
| [Experiment inventory](experiment_inventory.md) | Original runners, frozen inputs, response records, scoring and figures |
| [Reproducibility report](reproducibility_report.md) | Executed offline procedure and per-experiment status |
| [Remaining issues](remaining_issues.md) | Clean-checkout dependencies, serving limitations and schedule provenance |
| [Execution receipt](evidence/replay_receipt.txt) | Counts and comparison outcomes from this session |

The November 13 [Phoebe audit](../phoebe_asi_results_audit_2026-11-13/README.md) already independently reproduced the human model tables, checked short Lightning and Nano Omni recognition, and verified the combined-filler matched stages from 128K through 768K. The [digits-only analysis](../../results/nvidia_lightning_digits_only/README.md) already matched 90 documents across tasks and produced the primary figures. This package adds an all-filler recall recount tied to the saved model bodies, reproduces the archived NVIDIA tables and figures in scratch, and documents how to find and replay them.

The working tree has no `output/nvidia_length_sweep_2026-11-08/` directory. The pinned Git object contains that directory and its two source pilots. The inventory gives the path, and the reproducibility report shows how to extract it without a checkout.
