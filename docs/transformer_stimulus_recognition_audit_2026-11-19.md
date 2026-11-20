# Transformer stimulus and recognition audit — 2026-11-19

Scope: Phoebe's read-only audit of the current real-list transformer stimulus package in `output/transformer_needle_stimuli_2026-11-18/`, compared with the jointly approved transformer protocol. No model inference was launched, and no stimulus assignment, generated document, question, or answer key was changed.

## Result

| Task | Result | Finding |
|---|---|---|
| 1. Stimulus and recognition assignments | **PASS** | All 51 selected lists reproduce the approved Appendix A word order, Appendix B critical lure, and frozen unique unrelated foil. The portable release verifier independently recomputed the documented lexical exclusion, intended-POS evidence (including the documented `ebook` exception), length gap ≤1, Zipf gap ≤1.00, maximum cosine ≤0.20, and mean cosine ≤0.10 checks. |
| 2. Critical-lure and absent-foil exposure | **FAIL** | All 1,989 distinct documents have zero case-insensitive whole-item critical-lure matches. Six distinct `foil_words` documents expose their list's approved absent foil: `choir` for Thief and `edition` for Trouble. Those six documents account for 60 repeated manifest rows. |
| 3. Recognition questions and answer keys | **FAIL** | The package contains no recognition questions, probe records, or answer keys. It therefore has 0 checkable recognition items rather than the approved 7,650, and the required rendered-document/key cross-check cannot be completed. The available request template is recall-only. |

## Coverage and sources

- Checked: **51 lists**, **1,989 distinct regenerated documents**, **6,120 manifest rows**, and **0 recognition items** (none exist in the package).
- Approved protocol: `docs/transformer_protocol.md`, `docs/transformer_protocol_review.md`, and `docs/schedules/Diya + Phoebe ASI Schedule — revised.pdf`.
- Words and lures: `data/v1.0/appendix_a.csv` and `data/v1.0/appendix_b.csv`.
- Foils and screening evidence: `data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json`, `data/qc/week6_2026-10-19/github_submission_2026-10-21/screening_evidence.json`, and `data/qc/week6_2026-10-19/github_submission_2026-10-21/release_screening_vectors.npz`.
- Current stimulus package: `experiments/transformer_needle_stimulus_plan.json`, `tools/prepare_transformer_needle_stimuli.py`, `output/transformer_needle_stimuli_2026-11-18/selected_lists.json`, `output/transformer_needle_stimuli_2026-11-18/stimulus_manifest.jsonl`, and `output/transformer_needle_stimuli_2026-11-18/validation_summary.json`.

The committed package intentionally omits literal documents because they total several gigabytes. The existing deterministic verifier regenerated all 1,989 distinct documents in memory and compared all 6,120 records byte-for-byte; nothing was written back to the stimulus package. Full-document matching used case-insensitive whole-item boundaries, so capitalization and punctuation cannot hide a match and substrings do not count. Recognition text was kept out of document scans; no recognition text was available.

## Issues

| List | Condition | Document or item ID | File path | Expected | Observed |
|---|---|---|---|---|---|
| Thief | `foil_words`, all three available lengths | `thief-{32000,128000,512000}-foil_words-r1..r10` | `output/transformer_needle_stimuli_2026-11-18/stimulus_manifest.jsonl` | Approved foil `choir` occurs 0 times in every study document because it is an absent probe. | `choir` occurs 15,946 times at 32,000 tokens, 63,946 at 128,000, and 255,946 at 512,000. The three contaminated documents are each reused in 10 rows. |
| Trouble | `foil_words`, all three available lengths | `trouble-{32000,128000,512000}-foil_words-r1..r10` | `output/transformer_needle_stimuli_2026-11-18/stimulus_manifest.jsonl` | Approved foil `edition` occurs 0 times in every study document because it is an absent probe. | `edition` occurs 15,938 times at 32,000 tokens, 63,938 at 128,000, and 255,938 at 512,000. The three contaminated documents are each reused in 10 rows. |
| All 51 | Approved `full_list` and `zero_word` conditions | Recognition corpus (missing) | Expected under `output/transformer_needle_stimuli_2026-11-18/`; only the recall template exists in `experiments/transformer_needle_stimulus_plan.json` | 7,650 independent recognition items: 4,590 full-list items (studied target, critical lure, unrelated foil) and 3,060 zero-word items (critical lure, unrelated foil), using `Yes`/`No`/`Unknown` response labels and stored expected keys. | 0 recognition items, 0 displayed probes, and 0 stored keys. The only question asks for comma-separated recall of all 15 tagged words. |
| All 51 | `zero_word` | `zero_word-{list}-{512,2048,4096}-r1..r10` (missing) | Expected under `output/transformer_needle_stimuli_2026-11-18/` | 1,530 zero-word documents at the approved 512-, 2,048-, and 4,096-token lengths, enabling 3,060 absent-probe recognition items. | 0 zero-word documents. Every available document contains all 15 studied words and uses 32,000, 128,000, or 512,000 tokens. |
| All 51 | `full_list` | `full_list-{list}-{512,2048,4096}-r1..r10` | `output/transformer_needle_stimuli_2026-11-18/stimulus_manifest.jsonl` | 1,530 full-list documents at the approved three lengths, with 10 filler versions per list/length. | 6,120 full-list-like rows across four filler types at 32,000, 128,000, and 512,000 tokens. The package is a separate long-context needle design, not the approved transformer condition grid. |

The saved validation summary reports `unintended_approved_recognition_foil_absent_all_rows: true` because the generator explicitly exempts collisions with its fixed `choir edition` filler. That exemption conflicts with the approved absent-probe requirement and does not make the six contaminated documents valid. Under the package's tag-based definition of “studied,” the intended key would remain **No**, but the visible whole-word occurrence still fails the separately required contamination check.

## Verification performed

- `.venv/bin/python tools/verify_week6_release.py` — **PASS**; 51 unique approved foils, 57 protected human files verified, no candidate search and no Qwen calls.
- `.venv/bin/python tools/prepare_transformer_needle_stimuli.py verify --workers 8` — regenerated the complete package and compared every saved row; no inference.
- Direct manifest audit — 6,120 unique stimulus IDs, 1,989 document hashes, 6 distinct contaminated hashes, 60 contaminated rows, and zero nonzero critical-lure counts.

No deterministic real-list recognition generator or stored recognition corpus is present, so missing recognition artifacts were not fabricated. They remain a blocking failure rather than an unverifiable pass.
