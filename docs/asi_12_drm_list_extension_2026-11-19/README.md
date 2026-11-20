# ASI DRM list extension · November 19, 2026

Phoebe's assigned task for *The Geometry of Memory*. We checked the existing 51 complete-case lists against published Appendix A and Appendix B, traced the human rates to the original norm tables, and verified their approved foil assignments against the October freeze. We propose 12 additional lists spanning all nine BAS and false-recognition categories in the non-pilot pool. The stimulus manifest is ready for experimental approval. Collection permission and exact NVIDIA document preparation remain pending.

## Deliverables

| File | Contents |
| --- | --- |
| [51_list_audit.csv](51_list_audit.csv) | Published values, critical lures, ordered study words, source caveats, and prior NVIDIA status |
| [critical_lure_foil_audit.csv](critical_lure_foil_audit.csv) | Frozen recognition foils, screen rationale, approval and timing evidence |
| [selection_method.md](selection_method.md) | Eligible pool, cutoffs, deterministic selection and interpretation |
| [proposed_12_lists.csv](proposed_12_lists.csv) | Selected lists, exact human values, rationale, and approved alternates |
| [selection_scatterplot.png](selection_scatterplot.png) | Measured BAS and recognition across the pool |
| [extension_manifest.csv](extension_manifest.csv) | Proposed stimuli with 15 separately indexed study words |
| [validation_report.md](validation_report.md) | Published-source checks, historical outcomes, coverage and readiness |
| [research_log_entry.md](research_log_entry.md) | Research notebook entry for this session |
| [published_source_checks.csv](published_source_checks.csv) | Receipt from checking the three original publications |
| [selection_checks.json](selection_checks.json) | Range, center, spread, correlations and category counts |
| [nvidia_experiment_audit.csv](nvidia_experiment_audit.csv) | Archived condition-level outcomes for Sleep, Anger, and Sweet |

## Offline replay

From the repository root, use Python 3.9 or later with Matplotlib 3.9 or later and the archived Git object available. The scripts use the repository copies and the included published-source receipt.

```sh
task_dir=docs/asi_12_drm_list_extension_2026-11-19
python "$task_dir/validate_extension.py"
```

The validator builds both analyses in a temporary directory and checks their results against the saved artifacts. To regenerate the files, run [build_extension.py](build_extension.py) and [audit_nvidia.py](audit_nvidia.py) directly. Both accept an optional `--output` directory.
