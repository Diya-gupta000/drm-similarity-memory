# Week 6 GitHub submission — 2026-10-21

This branch starts at main `8a176cdcbe09f0132077cc68bd0b3b84176ce35a`. The original checkout stays on `codex/human-arm-one-command-reproduction`; its five separate human-arm commits are not included in this Week 6 pull request. Main's protocol, human-model audit, runner and earlier notebook/public entries are preserved, with same-day research contributions combined. No Qwen outcomes or new foil searches were performed.

## Frozen release and verification

The final approved manifest and its freeze receipt are unchanged: manifest SHA-256 `38814fc51ffb2377cf18a63fec9d77f4ae8714dca2b4f8314aea088dcb0a94e1`. All source review packages, separate decisions, schedule PDF and final attestations remain included. The signed plan/protocol versions are copied byte-for-byte under `approved_source_snapshots/`; their hashes still match the release. The active plan incorporates main's newer documentation and points to the final release rather than falsely asserting it was the exact older signed text.

With ordinary repository requirements installed:

```sh
python tools/verify_week6_release.py
python -m pytest -q tests/test_week6_frozen_release.py tests/test_week6_approval_handoff.py tests/test_document_contamination.py tests/test_transformer_document_preparation.py
```

Portable verification uses only a 774-token subset of the existing normalized GloVe cache and existing frequency/POS evidence. The compact vectors and metadata are checksum-recorded; no candidate ranking is performed. It checks all 51 scores, uniqueness, protected-word variants, approved intended POS, original ordered words, human-source hashes, signatures/receipts and signed document snapshots. Human semantic suitability remains the recorded joint judgment; neither GloVe nor dictionary membership proves absence of an indirect association.

`main_human_baseline.json` records 57 protected human source/result hashes directly from the submission's main base. Seven had already changed relative to the older audit checkout: five provenance JSON files, the dissociation reproduction note, and the `prediction_commit` column of item_level.csv. All other item-level scientific columns were compared and are identical. These are pre-existing main changes, not Week 6 edits. No `data/v1.0` or `results` file is changed by this branch. The original checkout's 99 release tests were rerun separately, retaining its original 127-source preservation contract.

## Excluded local artifacts

`excluded_artifacts.json` lists exact paths, sizes and hashes for the 186 MB exhaustive candidate JSON, 49 MB full normalized vector cache, 20 MB screening dump and two temporary spreadsheet inspection dumps. They remain local and are ignored; no resource is deleted. Stanford source embeddings, WordNet, tokenizer assets, virtual environments and model weights are not committed. Smaller reviewed candidate tables and review evidence are retained. The official downloads, pinned revisions, dependencies and checksums remain documented in the earlier acquisition/provenance and tokenizer records.

Full intermediate-stage replay is different from portable final-release verification: it requires the omitted caches, pinned external vocabulary/embedding/WordNet resources, PDF-reading dependencies, original source inputs and matching historical human-arm provenance. Existing acquisition and historical generation scripts are retained, but were not rerun for this submission. Reconstruct or restore caches only deliberately under their documented original rules; never substitute regenerated data into this frozen release. No uncommitted local symlink or cache is needed for portable verification.

Historical tests (`test_week6_*` except the portable final-release and generic approval-gate modules, plus `test_proposed_foils.py`) are collected with explicit `--week6-historical` because they assert intermediate NOT APPROVED states and original-checkout hashes. Their sources/results are preserved; this opt-in does not declare them passing in a clean checkout without those resources. The actual-tokenizer tests additionally require `requirements-qwen-tokenizer.txt` and the pinned assets, and skip clearly if absent. Model responses are never collected by these tests.

Initial submission checks exposed a missing pytest in the PDF runtime and a historical stub-docstring hash mismatch. We used the existing isolated test runtime and retained the exact previously tested preparation stub; the corrected submission tests pass. Earlier failures are retained as diagnostic evidence.

## Review boundary

Included: Week 6 audit history, frozen manifest/approval receipt, schedule and comparison, portable verification, data-only document/contamination preparation, associated tests and research notes. Excluded: earlier five human-runner commits, caches, temporary dumps, frozen human-data/result changes, model weights and outcomes. Week 7 still needs response collection/parser work, final placement/prompts/target rotation/decoding choices, feasibility assessment and approved-input dry runs. No merge into main is authorized by this submission.

## Submission test results

The original release checkout reran all 99 tests (18 approval/receipt, 14 final POS review, 67 invented-list technical). The main-based submission passed 85 selected release/approval/document/tokenizer tests. With all five local-only resource/cache symlinks removed and ordinary pinned NumPy 1.26.4 requirements, 74 selected tests passed and one entire actual-tokenizer module was explicitly skipped because transformers/assets were unavailable; portable final screening still passed with maximum numerical difference 1.94e-16. The cache symlinks were restored locally afterward and remain untracked. Historical intermediate-stage replay is not claimed as executed on the newer main provenance baseline.

Git attributes preserve the original checksum-bound CSV CRLF bytes and final blank lines in three archived approval sheets; scientific artifacts were not whitespace-normalized for submission.
