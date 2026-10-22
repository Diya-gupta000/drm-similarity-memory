# Joint scientific approval recorded — 2026-10-21

**51 foil assignments scientifically approved by reported joint human decision. Final gated export BLOCKED; NOT FROZEN.** The authority is the user's explicit current instruction reporting Phoebe and Diya's joint approval, not inferred ACCEPT recommendations or authenticated signatures. The original blank handoff, prior recommendations and reviewer history remain unchanged. This package is the current scientific-decision record; earlier “pending” statements are historical.

## Approved decisions

All 51 existing reviewed assignments are approved, with the previously conditional **Long–okay** explicitly selected. Window–salary, King–fuel and Music–trust are included. Separate Phoebe and Diya records contain 102 assignment approvals and 34 policy/interpretation approvals, with 137 timestamped history events including Long's selection. Original concerns remain attached; approval does not claim GloVe proves semantic independence.

The uniform policy permits ordinary dictionary content-POS meanings despite additional conversational use, including the ordinary adjective sense of okay. Conversational-only, name-only, literal excluded and rare-sense rescue words remain excluded. Strict intended-POS matching, ordinary base/singular/mass forms and conventional dictionary shortenings such as blog/ebook are retained, including the documented coarse-POS and whole-word-frequency limitations. The unchanged approved numerical limits are length gap ≤1, absolute wordfreq 3.1.1 Zipf gap ≤1.00, GloVe 6B 300d maximum cosine ≤0.20 and mean cosine ≤0.10 over the lure and 15 studied words; all 55-list source-word/lure variants and lexical exclusions remain in effect.

The seven approved interpretations are **Command noun/order; Sleep noun/state; Smell noun/odor; Smoke noun/substance; Whistle noun/signal; Wish verb/desire; Swift adjective/speed**. Earlier ambiguity and proper-name cues remain documented. This approval explicitly resolves the prior Wish noun→verb proposal and Long's lexical issue without new candidate generation or threshold changes.

## Verification and blocker

All 51 selections pass the existing source, uniqueness, POS, exclusion and numerical validator. Long–okay: length gap 0; Zipf gap 0.75; maximum cosine 0.1682138219; mean cosine 0.0430204474. `scientifically_approved_51_NOT_FROZEN.json` is the complete scientific-decision receipt with studied words, scores, concerns and both reviewers' approvals. **It is not the final gated approved/frozen export.**

The separate revised ASI schedule is still absent. No schedule approval was inferred from the foil approval. The three remaining gate issues are the missing schedule/comparison evidence and pending Phoebe/Diya `schedule_verified` attestations. The final export command was attempted and correctly refused; no `approved_foil_manifest.json` exists. Do not bypass that requirement or claim inputs are frozen.

Tests: **99 passed** (14 approval gate, 14 existing final POS review, 67 invented-list technical, four joint-approval receipt tests). The initial POS test invocation in the isolated tokenizer environment failed to import pdfplumber; rerunning in the existing bundled document environment passed all 14, with the initial error preserved. Two complete current validations match exactly, and prior reproducibility checks passed for six handoff files, 14 final-review artifacts, two tokenizer artifacts and 127 protected source files. No foil search, Qwen responses, frozen human-data/result edits or Git history changes occurred.

## Next step

Week 6 foil selection and joint scientific approvals are complete; final manifest release/freeze is blocked by schedule verification. Invented-list Week 7 technical preparation can continue using the existing pinned tokenizer handoff. Actual DRM outcomes still require the schedule, final experimental settings, runner/parser and approved-input dry run.

Use the existing recording guide with **this package's `approval_records.json`**, not the archived blank default. Once the actual authoritative revised schedule is supplied and compared, attach it and record each reviewer's explicit schedule decision; do not invent those attestations. Future readonly validation:

```sh
data/transformer/.cache/week7-qwen/venv/bin/python -B tools/week6_approval.py --records data/qc/week6_2026-10-19/joint_approval_2026-10-21/approval_records.json validate
```

Only after those checks pass, the same command with `--emit-approved data/qc/week6_2026-10-19/joint_approval_2026-10-21/approved_foil_manifest.json` can create the final gated export. The receipt and earlier records must be preserved when subsequent decisions are recorded.
