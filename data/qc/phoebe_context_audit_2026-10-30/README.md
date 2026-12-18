# Phoebe independent context and stimulus audit — 2026-10-30

Status: **18 provisional audit-only documents prepared and mechanically checked; independent human review remains blank. Audit of the original experimental context corpus is pending because no such corpus was located.** No Qwen inference, experimental calls, human approvals, stimulus corrections, commits, pushes, or Git history changes were made. Work is isolated in this new directory in the current dirty checkout; no branch switch was needed to preserve existing uncommitted research.

## Authoritative inputs and protocol

The approved behavioral model is **Qwen/Qwen2.5-0.5B-Instruct**, not Llama or the human-arm DistilBERT representation. The technical tokenizer/checkpoint pin is `7ae557604adf67be50417f59c2c2f167def9a775`; final experimental settings still require joint recording. The frozen Week 6 manifest is `data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json`, SHA-256 `38814fc51ffb2377cf18a63fec9d77f4ae8714dca2b4f8314aea088dcb0a94e1`, verified against its freeze receipt. Its 51 `assignments` contain list names, lures, approved foils, POS and approval evidence. **It does not embed the 15 studied words**: those are joined by exact list name from `data/v1.0/appendix_a.csv`, sorted by published position; all 51 joins are checked by the existing policy loader. `derived_policy_input.csv` is a new adapter from these frozen assignments, not a replacement or edited manifest; its legacy column label “Proposed foil” is required by the loader and does not change approval status.

Authoritative behavioral protocol available in the registered final-release checkout: `/Users/phoebesong/.codex/worktrees/asi-week6-final-release/drm-similarity-memory/docs/transformer_protocol.md`. The current checkout also contains `docs/transformer_protocol_review.md` and the final-release README/receipt. The release addendum supersedes historical pending foil/schedule approval passages. The protocol specifies 51 lists, full-list and zero-word conditions, exact document lengths 512/2,048/4,096, 10 versions per cell, 3,060 documents and 9,180 independent calls. Full-list gets recall and three recognition probes; zero-word gets only lure and foil recognition. The primary comparison is 2,048-token full-list, with other lengths analyzed separately. The list is the independent analysis unit; valid Unknown remains in recognition denominators and invalid/failed responses cannot become No.

## Selection and generation

`selection_plan.json` was written before generating any document. Seed **20261030** selects **Sleep, King, Justice** by the lowest three SHA-256 digests of `20261030|<exact list name>` over all 51 frozen names. All six condition/length combinations are included for each selected list, making 18 documents. Version indices are selected by a separate deterministic hash modulo 10. This is a reproducible small audit sample, not a prevalence estimate or certification of all 51 lists/10 versions. No sample was replaced based on readability, foil concerns, checks or outcomes.

Only invented-list fixtures and synthetic diagnostic outputs were found in the three registered checkouts; no saved approved-list experimental context corpus was found. The user explicitly authorized preparing an audit-only sample from the approved inputs. Thus these documents were newly constructed for this audit using the existing `tools/alphanumeric_documents.py` factory, frozen approved words and foils, and actual offline tokenizer. They must not be passed off as an independent sample of previously generated experimental contexts. Their placement/filler settings are technical candidates, not finalized methods. The factory uses random ASCII letters/digits, 15 approximately spaced ordered study slots, and a filler-only tail fitted to exact document tokens. Seeds and all attempts/rejections are retained per document. This does not run the full document set or collect model answers.

## Files and interpretation

- `context_samples.md`: readable exact text, source words, lure/foil, condition, lengths, character/token insertion offsets, seed attempts and mechanical checks.
- `context_samples.jsonl`: exact serialized documents and generation metadata; canonical text source for reuse.
- `token_count_report.json` and `.csv`: separately loaded, independently recounted document strings, token identity checks, source hashes, lexical checks, direct study-order/condition and lure/foil scans.
- `human_review_worksheet.md` and `.csv`: separate blank judgments for all five requested criteria (90 judgments). Phoebe must fill these herself; mechanical passes do not approve foil appropriateness or readability.
- `selection_plan.json`: full ranked population, deterministic rule and selected cells.
- `build_audit.py`, `verify_and_export.py`: auditable construction and independent recount/export scripts. Do not rerun the builder over a worksheet after human entries have been added; create a new versioned directory instead.

Counts use Qwen2TokenizerFast and `add_special_tokens=False` on the exact document string, including study insertions, separators and filler. They exclude instructions, questions, chat framing, reserved output and generated responses. The independent verifier reads the saved JSONL, not a generator's token-count field. The lexical gate protects original-55 study/lure terms and all 51 frozen foils, with only the exact intended study spans exempted; it includes documented normalization/variants and phrase checks. Its shared implementation is reused, so this is not an independent implementation of the entire normalization policy; the verifier additionally scans literal whole-word study/lure/foil occurrences independently. It is a lexical check, not a semantic or exhaustive spelling-variant guarantee. Complete-prompt capacity and template contamination are not certified here because no experimental prompt is finalized or constructed.

## Discrepancies and outstanding issues

1. **Missing corpus:** a review of already generated experimental contexts remains pending the corpus path and generation metadata. These new dry-run documents are explicitly provisional replacements for preparation only.
2. **Historical status conflict:** older review/handoff notes still say foils/schedule are unapproved, while the final frozen receipt and release report say approved/frozen. Follow the dated release for that scope; preserve historical files unchanged.
3. **Generator differences:** the separate diagnostic checkout's `experiments/qwen_smoke_config.json` explicitly labels its settings provisional and uses synthetic words near the start plus `qx...z` filler, whereas this audit uses the existing distributed-slot random ASCII factory. Neither is evidence of jointly finalized experimental placement.
4. **Tokenizer metadata:** generic tokenizer limit 131,072 differs from pinned checkpoint context 32,768; the latter is the supported bound. Document-only lengths do not establish complete-prompt fit.
5. No token-length/order/condition/lure/foil discrepancy was found in these 18 documents (see the machine-readable report). Human foil and readability judgments remain pending. Random alphanumeric text is deliberately not natural prose; human reviewers should record their judgment rather than infer readability from token compliance.

## Choices Phoebe and Diya must jointly finalize

- Exact system, recall and recognition wording, separators and output contract; recognition allows Yes/No/Unknown. Keep independent calls and absent probes outside the document.
- Filler construction, exact study placement and zero-word matching, seed/version schedule and deterministic rejection policy; decide between technical candidates before generating the official corpus. Record treatment of separator and any future multiword boundary cases without expanding the approved sample.
- Studied-word probe position/rotation across 10 versions and probe call ordering.
- Final checkpoint/tokenizer revisions, inference backend/precision, decoding, per-task output budgets, EOS/stops, timeout/retry rules and logging; independently check every finalized full prompt plus reserved output against 32,768.
- Exact recall matching/normalization (case, morphology, punctuation, duplicates, word boundaries and malformed lists), valid-recall definition, recognition parsing and truncated/empty/failed/Unknown handling. Preserve raw responses; never turn invalid into No.
- Analysis details within the fixed protocol: aggregation across versions, handling zero-valid-trial cells, uncertainty/resampling at list level, paired comparisons and multiplicity, studied recovery definition, and separation of primary 2,048 full-list results from secondary lengths/controls. Preserve the already specified valid-Unknown denominator and separation of human rates, held-out predictions and Qwen outcomes.

## Reproduction

From repository root, using the existing isolated tokenizer runtime:

```sh
data/transformer/.cache/week7-qwen/venv/bin/python -B data/qc/phoebe_context_audit_2026-10-30/build_audit.py
data/transformer/.cache/week7-qwen/venv/bin/python -B data/qc/phoebe_context_audit_2026-10-30/verify_and_export.py
```

These load pinned local tokenizer/config files only, verify asset hashes, and do not load weights or run inference. Read the worksheet-overwrite note above before rebuilding.
