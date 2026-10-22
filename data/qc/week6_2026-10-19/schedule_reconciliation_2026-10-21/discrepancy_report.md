# Revised ASI schedule reconciliation — 2026-10-21

**BLOCKED: the separate revised schedule is missing. Scientific foil approvals are unchanged; final export/freeze is not authorized by this comparison.**

## Required source

Add the actual authoritative revised document at **`docs/schedules/Diya + Phoebe ASI Schedule — revised.pdf`** (create `docs/schedules/` if needed). Export the real document to PDF, retaining its title, revision date/version and all pages; a verbatim Markdown or DOCX original in the same folder is also acceptable if that is the available source format. Do not substitute this checklist, a reconstructed schedule, or the research plan. No schedule placeholder has been created. Repository filename search included hidden/ignored non-cache files, and text searches inspected the research documentation and current approval summary; no separate schedule was found. See `search_evidence.json`.

## Comparison available now

Sources: `docs/project_plan.md`, “Revised transformer input review”; `docs/transformer_protocol_review.md`, document design and call-allocation paragraphs. The schedule column is intentionally unverified, not PASS.

| Required design | Research plan | Protocol | Revised schedule |
|---|---|---|---|
| 51 matched DRM lists | Agrees | Agrees | Unavailable |
| 15 studied words in published order, full-list | 15 words; order detailed in protocol | Agrees, published order | Unavailable |
| Full-list and zero-word controls | Agrees | Agrees | Unavailable |
| 512 / 2,048 / 4,096 Qwen document tokens | Lengths agree; actual-tokenizer evidence identified | Lengths and actual Qwen tokenizer identified | Unavailable |
| 10 filler versions per list × condition × length | Agrees | Agrees | Unavailable |
| Full-list: 1 free recall + 3 recognition calls | Agrees | Agrees | Unavailable |
| Zero-word: 2 recognition calls, no recall | Agrees | Agrees | Unavailable |
| Critical lure and unrelated foil probes | Both included | Both included; absent from documents | Unavailable |
| 9,180 planned calls | Agrees | Agrees | Unavailable |

Arithmetic: 51 × 3 lengths × 10 versions = 1,530 documents per condition; 3,060 documents total. Full-list 1,530 × 4 = 6,120 calls; zero-word 1,530 × 2 = 3,060 calls; total **9,180** (1,530 recall, 7,650 recognition). Three full-list recognition targets are studied word, critical lure and unrelated foil. Recognition targets belong in questions; lures/foils must not contaminate document text.

## Genuine discrepancies and superseded text

No conflict was found between the plan and protocol on the requested call design. **No claim about conflicts or agreement with the missing schedule is possible.** October 13 instructions are also unavailable, so their actual contents cannot be classified as conflicting or superseded from evidence here.

The plan still calls Long–app / Man–cent / Slow–hall the latest provisional set and says frequency/shortening policies await approval. Those historical assignments/status statements are superseded by the explicit joint scientific approval record: Long–okay / Man–cent / Slow–bare, with all 51 assignments and selection policies approved. The protocol retains earlier 49/50-proposal stages, “none approved,” Long unresolved and earlier 40-noun/11-adjective targets; the approved interpretation is **39 nouns, 11 adjectives and one verb**, including Wish as verb. The approval/integration sheet from October 20 remains historical, not the current approval record. The authoritative current foil record is `joint_approval_2026-10-21/approval_records.json`, with the complete scientific receipt in `scientifically_approved_51_NOT_FROZEN.json`. We have not rewritten the historical evidence or changed approved decisions.

Remaining ambiguities outside schedule reconciliation: final placement, prompt wording, studied-target rotation and decoding settings still need the technical/protocol work described in the Week 7 handoff. Their existence does not reopen foil approval. Document-token lengths are distinct from complete-prompt capacity; actual-tokenizer tests on invented lists do not certify final actual-list stimuli.

## Attestation and release

Separate unsigned Phoebe and Diya forms are provided here. Neither is completed, signed, copied or inferred from joint foil approval. Once the actual schedule is available, compare every row above, document any conflicts and obtain explicit decisions from both reviewers. Attach the actual source using the existing `attach-schedule` command with an authoritative version and comparison note, against **`joint_approval_2026-10-21/approval_records.json`** using `--records` before the subcommand. Record each reviewer's `schedule_verified` decision separately with their actual authority rationale. Blank/reject/defer blocks release; a filled Markdown form alone is not machine-recorded approval.

Run the existing `validate` command on those records, then only if ready run its explicit `--emit-approved .../approved_foil_manifest.json` option. No final export is executed here because the required source and attestations are absent. The current gate is rechecked read-only and its three blockers retained in `release_readiness.json`. Final manifest remains **NOT FROZEN**.
