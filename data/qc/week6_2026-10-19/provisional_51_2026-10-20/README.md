# Complete proposed 51-foil manifest and approval checklist

Status: **READY FOR JOINT SCIENTIFIC REVIEW — NOT APPROVED, NOT FROZEN.**
The current user request provisionally selects Long–app, Man–cent and Slow–hall.
`foil_manifest_51.csv` contains all 51 assignments and screening statistics,
exact published study words/lures, lexical flags, rationale, source, policy status,
and blank final human approval/explanation fields. All rows and both scientific
policy decisions remain PROPOSED. The earlier 49-filled ±0.80 manifest and the
±1.00 comparison are preserved unchanged; this is a separately versioned artifact.

Every foil is globally unique and absent from **all original studied words and
critical lures**, a stronger check than absence only from its own list. Documented
normalized/plural/irregular variants and both explicit exclusions also pass.
All 51 have absolute length gap ≤1, absolute Zipf gap ≤1.00, maximum GloVe
cosine ≤0.20 and mean cosine ≤0.10 across all 15 words plus lure; observed maximum
Zipf gap is 0.99. Negative cosines remain unchanged. Numerical screening and
ordinary lexical judgments do not establish every sense's unrelatedness.

## Concise joint approval checklist

- [ ] Approve or revise **uniform ±1.00 Zipf**, explicitly recording its
  feasibility-driven exploratory origin and the tenfold permitted frequency
  difference (rather than 6.31-fold under ±0.80); retain ±1 letter, max ≤0.20,
  mean ≤0.10 and seed 20261019. No per-list exception was applied.
- [ ] Approve both existing lexical exclusions, global original-55-list studied/
  lure/phrase-component exclusions, documented conservative variants, names/
  conversational-form treatment and ordinary plural/base-verb/activity-noun policy.
  The finite exclusions are not a complete dictionary or an empirical semantic norm.
- [ ] Approve or revise allowance of **conventional lexicalized shortenings**;
  personally review **Long–app**, **Wish–blog** and **Stove–ebook/e-book**.
  This does not automatically admit arbitrary acronyms or conversational shorthand.
- [ ] Personally review **Man–cent**, **Slow–hall** and **High–funny**, plus all
  flagged indirect relations and grammatical/sense ambiguity in the manifest.
  Other targeted flags include Cold–text, Cottage–betting, Doctor–finish,
  Foot–drug, Justice–species, Health–artists, Bitter–meters and Window–skills.
- [ ] Record an explicit decision for **every one of the 51 CSV rows** in
  `Final human approval` and explanations as needed; approve preservation of the
  other 48 reviewed assignments, the cent→hall reassignment for Slow, deterministic
  selection and pinned wordfreq 3.1.1/GloVe 6B 300d provenance. Desk ACCEPT and
  this provisional user selection are not final approval.
- [ ] Review the proposed contamination-matching scope below, including conservative
  plural variants, ebook/e-book aliases, punctuation-separated phrase matching and
  exact intentional insertion spans. Before model calls, integrate the gate after
  final tokenization/truncation and test actual documents/templates.
- [ ] Once decisions are recorded, regenerate any changed candidates under a
  separately documented rule, rerun QC and record a **new approved artifact/hash**
  before freezing. Do not relabel this unapproved CSV as frozen automatically.

## Protocol reconciliation

The research plan and transformer protocol review now agree with the user's
explicit design: 51 matched lists, 15-word full-list and zero-word conditions,
512/2,048/4,096 document tokens and 10 fillers per cell. There are 1,530 documents
per condition; full-list gets 1 recall + 3 recognition calls (6,120 total), and
zero-word gets 2 recognition calls (3,060 total), for **9,180 calls**. The previous
recall-allocation ambiguity was resolved by the user's explicit requirements.
`models/SPEC.md` remains the human-model contract and agrees on 51 lists/15 traces;
it is not an implemented Qwen specification. The separate latest revised ASI
schedule remains unavailable, so independent schedule agreement cannot be certified.
No older schedule is treated as authoritative.

Still settle target rotation, document-token accounting/tokenizer, filler source/
placement/seeds and model revision/decoding. No experimental documents or responses
have been generated, and the Qwen runner remains a placeholder. The proposal can
be jointly reviewed now, but Week 6/pilot readiness is incomplete pending decisions
and actual document validation.

## Reproducible document-contamination gate

`tools/document_contamination.py` is standard-library-only. It loads the frozen
appendices and the provisional manifest, validates source mappings, protects all
original 55 lists' study words/lures and all 51 foil words globally, and records
input hashes. Conservative plural/irregular variants and known ebook/e-book/
e-books aliases are explicitly included as proposed validation guards.

The gate normalizes Unicode NFKC and case, removes Unicode format characters,
matches whole alphanumeric tokens (not arbitrary substrings), and scans protected
phrases across whitespace, punctuation and assembly boundaries. Apostrophes,
hyphens and underscores are separators, so app's, e-book and e_book cannot hide
those words. Punctuation-separated phrase matching is conservative and may reject
an otherwise accidental sentence boundary. This is not semantic detection or a
complete model of derivations, arbitrary spelling variants or Unicode homoglyphs.

Only **15 exact published-order study insertion spans**, with raw Python character
offsets, are exempt in a full-list document. A word that is also another list's
lure may legitimately occur at its intentional study span; all extra occurrences
are rejected. Zero-word documents allow no spans. Missing/reordered/overlapping/
truncated/merged study words, boundary-spanning protected phrases and any unintended
global protected occurrence fail. This scans the **whole final document**, including
any document headers/footers supplied by the caller. Recognition questions containing
intentional probes belong outside the document, not in an exemption list.

An input JSONL record has this shape (example is a synthetic zero-word fixture,
not an experimental filler):

```json
{"list":"Anger","condition":"zero_word","document":"zqxv ; zqxv","study_spans":[]}
```

For full-list records, `study_spans` must contain 15 objects like
`{"position":1,"start":7,"end":10}`, with offsets from a trusted assembly trace,
not inferred by searching for the first matching word. `assemble(parts)` derives
spans from explicitly marked study pieces and filler pieces. It adds no separators,
so the caller must supply them and validate assembled boundaries. Validate after
the final tokenizer decode/truncation step; if that changes text/offsets, rebuild
the trusted span trace and revalidate. Never carry a draft validation certificate
over to a modified final document.

From the repository root:

```sh
.venv/bin/python -B -m tools.document_contamination \
  --manifest data/qc/week6_2026-10-19/provisional_51_2026-10-20/foil_manifest_51.csv \
  --documents path/to/final_decoded_documents.jsonl \
  --report path/to/document_contamination_report.json
```

Exit status is 0 only if at least one supplied record passes and **all** supplied
records pass; otherwise it is 1. Malformed records and empty input fail. This CLI
does not generate text, invoke Qwen or claim that all 3,060 design cells are present.
Its report hashes the exact documents, manifest/source files and validator code.

`select_clean_document(factory, ...)` is a future integration gate: the callback
must return final decoded text/spans after checking the token budget. The gate
derives retry seeds from root seed, list, condition, target length, filler version
and attempt, logs each rejection, and returns only a passing document. Exhaustion
raises `ContaminationError` and returns no rejected document. It is not yet wired
into a Qwen runner; do not claim automatic protection for a pipeline that bypasses
it. Token budgets, tokenizer/model revision, chat templates, corpus completeness
and actual generated documents require separate integration validation.

## Evidence

`validation_summary.json` records 51/51 structural and numeric results and input
hashes. `reproducibility.json` compares the new typed manifest, authored CSV,
summary and synthetic validator report byte-for-byte. `synthetic_contamination_checks.json`
contains **102 clean synthetic checks** (all 51 full-list and zero-word fixtures)
and **51 intentional contamination rejections**. They are tests of the validator,
**not actual Qwen-document contamination certification**. The focused tests also
exercise adversarial variants, phrases crossing insertions, truncation, wrong
spans, empty/malformed JSONL, global leakage and deterministic retry exhaustion.
All **62 focused tests passed**, and the four new artifacts reproduced exactly.
See `focused_tests.txt` and `file_manifest.json` for commands, results and exact files.
