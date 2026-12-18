# NVIDIA DRM recall order and filler effects

We reanalyzed 315 Lightning recall replies and 810 Lightning recognition replies for Sleep, Anger and Sweet at ten document lengths from 16,000 to 768,000 tokens. This was an offline analysis of archived data. The [evaluation](hypothesis_evaluation.md) gives results, the [confound audit](confound_audit.md) describes what is matched, and the [follow-up protocol](proposed_followup_protocol.md) specifies a 36-call pilot.

- [Source inventory](archive_inventory.csv) and [verified prompt templates](verified_prompts.json)
- [Recall trial scores](order_accuracy_by_trial.csv) and [order summaries](order_accuracy_summary.csv)
- [Filler trial scores](filler_comparison_by_trial.csv) and [filler summaries](filler_comparison_summary.csv)
- [Validation](validation_report.md) and [research log entry](research_log_entry.md)

![Identity and order across document lengths](identity_vs_order.png)

![Recall identity and separate recognition rates by filler](retrieval_by_filler.png)

## Replay

Run from the repository with Python 3 and Matplotlib. Keep assertions enabled. The archive inventory identifies required local files and the historical Git object. Local source archives are required for full replay. Raw assistant text remains in its original archives, identified in the trial tables by source, call or response ID and content hash. Exported comma entries are normalized score diagnostics. Recognition rows use a binary YES indicator whose meaning depends on the probe type.

```sh
python docs/asi_order_filler_hypotheses_2026-11-19/analyze.py
python docs/asi_order_filler_hypotheses_2026-11-19/validate.py
```
