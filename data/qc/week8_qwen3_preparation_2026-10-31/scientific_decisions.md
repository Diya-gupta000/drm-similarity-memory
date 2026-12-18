# Week 8 design comparison — PENDING JOINT APPROVAL

No approved protocol is changed by this proposal. Qwen3 engineering success and long-context recall failure are user-reported; their underlying evidence is missing from the inspected local checkouts and live remote main. An engineering candidate is not a frozen scientific model decision. The earlier protocol and frozen Week 6 manifest remain evidence for the historical design; they do not establish an unrecorded Qwen3 amendment.

| Choice | Historical short design | Proposed long design |
|---|---|---|
| Exact document tokens | 512 / 2,048 / 4,096 | 16,000 / 32,000 / 60,000 |
| Research rationale | Visible-text retrieval under the existing preregistered design | Stronger distractor/context-length stress; a changed task requiring an explicit rationale |
| Human–AI comparison | Historical primary: 2,048 full-list; still AI visible-text retrieval, not human memory | No approved primary length; cannot treat as the historical primary by default |
| Recall feasibility | Available older Qwen2.5 smoke report has formatting/output-budget failures; exact Qwen3 feasibility unknown | User reports failure at all three lengths; NO-GO for recall-inclusive collection until an independently specified synthetic gate passes |
| Recognition feasibility | Qwen3 matching-input evidence unavailable | User reports 100/100 diagnostic labels; missing raw records/config means neither length-specific success nor control coverage is verified |
| Runtime / RAM | Must measure exact Qwen3 digest, hardware, num_ctx, cache/parallelism and prompts | Greater input workload; actual per-length time and RAM unknown. Do not extrapolate an unsupported numerical RAM or wall-time estimate |
| Statistical comparability | Preserves planned lengths and primary comparison after explicit model amendment | Changes model and task difficulty simultaneously; do not pool lengths or call a tokenizer change a token-for-token replicated stimulus |
| Documents | 51 × 2 × 3 × 10 = 3,060 | Same: 3,060 |
| Calls with recall | 1,530 recall + 7,650 recognition = 9,180 | Same: 9,180 |
| Recognition-only amendment | 7,650 calls; scientific outcomes and hypothesis scope change | Same: 7,650; recognition-only requires joint scientific amendment |
| Sum of document tokens, once per document | 6,789,120 | 110,160,000 |
| Repeated document tokens across all planned calls | 20,367,360 | 330,480,000 |
| Limits | Earlier smoke evidence is synthetic; final Qwen3 corpus, complete prompts and human review absent | About 16.23× aggregate document-token workload; exact scaling of latency/RAM unknown; output reserve and runtime context may invalidate apparent capacity |

The token sums exclude prompt overhead and outputs and do not predict measured runtime. Ten versions are repeated measurements within each list; the independent sample size remains 51 lists. Combining both three-length proposals would produce 6,120 documents and 18,360 calls, a separate six-length amendment, not the existing 9,180-call design.

## Explicit decisions for Phoebe and Diya

Every item below is **PENDING JOINT APPROVAL**; no names or approvals are prefilled.

1. Approve the scientific model amendment to the exact Qwen3 Ollama tag **and digest**, using preserved model-selection and independent-rerun evidence. The supplied tag is `qwen3:4b-instruct-2507-q4_K_M`; its digest is not yet available here. Approve measured hardware/precision/runtime configuration and tokenizer identity, not a mutable tag alone.
2. Choose short lengths, long lengths, or a separately justified alternative; specify one primary full-list length and label all secondary tests. Do not adopt 8,192 because an unavailable file is named `drm-8192.jsonl`.
3. Retain recall only after a predetermined synthetic recall gate passes at every retained length. Proposed gate: two independent fixed seed batches, each with 10 invented 15-word lists × each retained length, with 100% completed/untruncated valid JSON responses, at least 95% aggregate studied recovery and no fixture-lure/foil/filler intrusions; review and freeze thresholds before running it. These thresholds are proposals, not claims of prior frozen gates. Compare them with the missing capability-gate record before adoption. Recognition-only is a substantive amendment, not an automatic fallback.
4. Choose YES/NO/UNKNOWN or YES/NO. Historical ternary policy keeps valid UNKNOWN in false-YES denominators; binary invalidates UNKNOWN rather than recoding it. Freeze case/whitespace normalization, strict bare-label contract and invalid/output-limited handling.
5. Approve exact system/recall/recognition prompts and transport/template version. The new offline proposal uses JSON-array recall and an explicitly proposed plain raw prompt format, whereas existing smoke tests use comma-separated recall and a Hugging Face chat template. Neither proposal is claimed to match the missing Ollama successful configuration; reconcile before adoption.
6. Approve seeded random ASCII filler, distributed 15-slot placement, zero-word matching, root seed 20261031, per-document seed derivation, deterministic rejection policy and absence of post-outcome stimulus selection. These are technical candidates, not final contexts. The previous near-start smoke placement is materially different.
7. Approve studied-target rotation. Proposal: hash-derived list-specific offset, then positions `(offset + version) mod 15` over versions 0–9 (10 distinct source positions). Same target across lengths for a given list/version. Preserve independent calls and prespecify call order.
8. Approve whole-item multiword normalization: NFKC/casefold/whitespace and Unicode dash normalization, no stemming or synonym mapping; hyphenated, spaced and joined forms remain different unless explicitly enumerated. Current joined sample has 15 source items per list; verify phrase handling without adding excluded original lists or replacing source forms. Contamination uses the existing more conservative phrase/variant policy, intentionally separate from response scoring.
9. Approve actual decoding, per-task output limits, stop/EOS, invalid/timeout/retry policy and logging. New manifest values (temperature 0, top_p 1, repeat penalty 1, seed 20261031; recall 256/recognition 8 output tokens) are proposals, not verified Qwen3 settings. All complete prompts plus output reservation must fit the measured configured context without truncation.
10. Approve recall validity and ordinary-word lexicon before classifying other intrusions. Proposed parser invalidates mixed alphanumeric/copy artifacts, duplicates, unclassified items, malformed responses and output-limited calls; scientific intrusion scores are null on invalid trials. Empty JSON array is valid zero recovery; a valid incomplete array has reduced recovery. This differs from earlier comma-format diagnostics.
11. Approve the analysis definitions, clustered list-level uncertainty, primary correlation family, multiplicity plan and all-missing-list handling in `analysis_specification.md`. Do not select these by agreement with held-out human outcomes.
12. Obtain the actual corpus and Phoebe's independent review, freeze all final document/prompt hashes and the run manifest, and separately authorize a pilot. Neither blank worksheets nor automated checks supply approval.
