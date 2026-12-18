# Proposed ASI NVIDIA 51-list experiment

**Candidate `asi-nvidia-drm-51-seven-lengths-v0.1.0` · November 22, 2026 · Offline only**

The candidate includes **16K, 32K, 64K, 128K, 256K, 512K and 768K** document tokens. For 51 lists and three seeded digit streams it contains **1,071 documents and 4,284 target requests**. Each length has 153 documents, 153 free-response recall calls and 459 recognition calls. The completed Phase 3 release and results remain historical evidence.

| Deliverable | Source |
| --- | --- |
| Stimuli and plan | [51 lists](stimuli.csv), [configuration](configuration.json), [protocol and execution plan](protocol.md) |
| Frozen candidate identities | [Documents](document_manifest.csv), [all trials](trial_manifest.csv), [remaining trials](remaining_trials.csv) |
| Reuse and integrity | [288-trial Phase 3 audit](phase3_reuse_audit.csv), [wrapper audit](wrapper_audit.csv), [build receipt](build_receipt.json), [SHA-256 ledger](SHA256SUMS) |
| Feasibility | [Cost and quota report](feasibility.md), [exact budget by length](budget_by_length.csv) |
| Scoring and visualization | [Analysis notebook](analysis_notebook.ipynb), [analysis program](analyze.py), [software validation](validate.py) |

## Offline reproduction

Run from the repository root with the pinned Jinja2 and tokenizer used for Phase 3. The build requires the four pinned tokenizer files and both original protected Phase 3 archives. It rebuilds the candidate manifests and the exact reuse audit. The scorer uses the unchanged parent response definitions. The visualization test uses invented replies in a temporary directory.

```sh
design=docs/asi_nvidia_51_list_seven_lengths_2026-11-22
python "$design/build.py" PATH_TO_PINNED_TOKENIZER
python "$design/validate.py"
python "$design/materialize.py" flag-768000-s1-recall NEW_LOCAL_PAYLOAD_FILE
```

For future archive analysis, supply a reconciled JSONL terminal export containing the exact candidate call ID and payload digest, boolean `attempted` and `integrity_ok`, and the response `finish` and `text`. Set `ASI_51_TERMINAL_RECEIPTS` and `ASI_51_ANALYSIS_OUTPUT` before running the notebook. Full archive projection must qualify against this candidate’s 4,284-slot roster before dispatch.
