# ASI retrieval-control proposal

Prepared for Phoebe's three Week 1 responsibilities. The literature review, protocol design, and local vocabulary/document audit are complete. The trial matrix is **proposed and requires approval before collection**. No NVIDIA or Qwen inference was run.

| Deliverable | File |
| --- | --- |
| Published findings and their implications for ASI | [Literature review](literature_review.md) |
| Baseline experiment, scoring, and optional future DRM comparison | [Protocol](protocol.md) |
| All 60 proposed calls, in seeded order | [Trial matrix](proposed_trials.csv) |
| 30 exact document specifications, hashes, and measured offsets | [Document manifest](document_manifest.csv) |
| 12 candidate label-code pairs and audit counts | [Candidates](candidates.csv) · [Audit receipt](offline_audit.json) |
| All scanned archive references and verified document hashes | [Archived document audit](archived_documents_audit.csv) |
| Offline generator and validator | [Python script](validate_controls.py) |

## Repository evidence used

- The frozen [Appendix A studied words](../../data/v1.0/appendix_a.csv) and [Appendix B critical items](../../data/v1.0/appendix_b.csv) include all 55 source lists. The [recall support](../../results/recall_cv/support.csv) and [recognition support](../../results/recognition_cv/support.csv) independently name the same 51-list subset. The [human audit](../phoebe_asi_results_audit_2026-11-13/human_analysis_verification.md) points to the Chang workbook reconciliation and documents the differences at five stimulus positions. The [approved unrelated foils](../../data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json) agree with the joined 51-list manifest. All source terms, including excluded lists and recorded alternative word forms, entered the collision screen.
- Diya's short recall archive is in Git object `044ef889586cafca1e090e1c9dbf3180972ced27`. Its `output/nvidia_filler_pilot_2026-11-07` and `output/nvidia_length_sweep_2026-11-08` materials hold exact document bytes, request payloads and SHA-256. The historical numeric generator used seeds 1–3 and drew 72,000 digits for each of 16 gaps before taking the required prefix. The matching [recognition manifest](../../results/nvidia_tagged_recognition/manifest.json) records the published order and fixed eighth studied probe, critical lure, and unrelated foil for Sleep, Anger, and Sweet.
- The [128K configuration](../../results/nvidia_128k_matched_recall_recognition/configuration.json) records the binary recognition prompt and decoding. The original recall prompt in the pinned material payloads asks for the 15 tagged words in order, separated by commas. The historical scorer awards each distinct exact studied entry once. The recognition question asks whether a complete study item appears inside the boundaries and accepts a single YES/NO label. [Week 1 verification](../asi_week1_verification_2026-11-16/README.md) established the 16K–768K record, and the [digits-only analysis](../../results/nvidia_lightning_digits_only/README.md) provides the primary historical comparison.

## Offline validation

The generator screened 24 distinct alphanumeric strings against **26,767 normalized terms or word components**. The receipt lists the source paths and SHA-256 for approved materials, the foil shortlist and screening pool, alternate and proposed foils, and source-word variants. The checks used case folding, NFKC plus case folding, and bidirectional substring matching, which also rules out whole-word and exact collisions. The audit also looked for every accepted string in the actual saved study texts, checking both literal and tag-stripped forms. It hash-verified 675 archive references, comprising 90 short recall materials, 135 long document slots, and 450 short recognition payloads across Lightning and Nano Omni. Those references represent 165 distinct archived documents. There were **zero detected collisions** within that scope. The archived recognition documents share bytes with the recall materials. Body hashes were checked in the recognition payloads as well as in the direct document records.

All 30 new documents passed their exact length and requested opening-record token offset. Each contained exactly its assigned positive label and code among the audited strings. The negative label and withheld code were absent from the entire study document. Only the queried label appears outside the document in either constructed message. The output budget accommodates the expected code and absence label with the pinned tokenizer. The verification is lexical and applies to the recorded inputs. It makes no claim about semantic associations, unarchived materials, or hosted retrieval performance.

## Reproduce locally

From the repository root, use Python 3.12 with `tokenizers==0.22.2` and `Jinja2==3.1.6`. The script reads the pinned Git object and the local Week 1 result inputs. It extracts and checksum-verifies the four archived Lightning tokenizer files into a temporary folder. It writes only to the supplied output directory.

```sh
replay_dir=$(mktemp -d)
python docs/asi_retrieval_control_2026-11-16/validate_controls.py "$replay_dir"
```

Add `--save-documents` to materialize the 30 exact document strings in the output folder. The checked-in-style manifests record sufficient data to regenerate the bytes and provide document, serialized payload and rendered prompt SHA-256 for review. The short Git archive and local dependencies are indexed in the [Week 1 experiment inventory](../asi_week1_verification_2026-11-16/experiment_inventory.md).
