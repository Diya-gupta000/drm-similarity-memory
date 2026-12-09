# Offline validation

The original generator ran with Python 3.12.14, tokenizers 0.22.2, and Jinja2 3.1.6. It built 30 documents in a temporary directory and reproduced all five derived files byte for byte. A separate automated comparison read the materialized documents, reconstructed the 60 request objects, and checked their hashes and counts against the frozen tables. The check script and receipt are included so our team can repeat and inspect the comparison.

| Check | Status | Evidence |
| --- | --- | --- |
| Rebuild all 30 documents | PASS | Original deterministic generator with `--save-documents`. |
| Exact document lengths | PASS | Re-encoded every document with the archived tokenizer. Fifteen at each length. |
| Document SHA-256 | PASS | Rehashed all 30 byte strings. |
| Token positions | PASS | Rechecked zero-based opening offset, character offset, label and code offsets, and opening position in both rendered prompts per document. |
| Positive label occurs exactly once | PASS | Checked the complete digit/record layout and literal count. |
| Positive code belongs to the correct label | PASS | Matched the one record to the manifest and recomputed the present answer from its code. |
| Absent label | PASS | Absent in every study document, present at the query location for its absent call. |
| Withheld code | PASS | Absent from documents and messages. |
| Vocabulary and archive collisions | PASS | Zero detected in the configured audit. Checks covered 825 studied entries and 55 critical lures, the same 51 included lists across human tasks, approved foils and additional recorded vocabulary, and 675 hash-checked archive references covering 165 unique documents. The vocabulary audit covered 26,767 normalized terms or components. |
| Unicode and boundary-spanning candidates | PASS | Reproduced case-folding and NFKC-plus-case-folding screens, bidirectional vocabulary substrings, and unanchored checks of full archived document strings with and without word tags. Rechecked new records with and without record tags, and scanned full constructed message text for unexpected candidate strings. Scope covers literal and specified normalized forms, including matches across removed tags. Arbitrary removal of whitespace and punctuation and semantic similarity are outside this check. |
| Regenerate 60 exact prompts | PASS | Built one standalone system/user pair per slot with the original template; exact seeded permutation also reproduced. |
| Payload and rendered prompt hashes | PASS | Explicit comparison of all 60 canonical payload hashes and 60 rendered prompt hashes. |
| Expected answers | PASS | Checked exact record code or `NOT FOUND` against all matrix rows. |
| Full prompt lengths and local budget | PASS | 30 each at 128,101 and 512,101 input tokens. Largest total with reserve is 512,109 tokens. |
| Hosted parity, no truncation, deployed settings and capacity | UNVERIFIABLE | Requires account checks and separately authorized technical probes. |

## Replay procedure

Run from the repository root with Python 3.12, the two pinned libraries, the source Git object, and the archived result inputs available. Use an empty scratch directory and a separate receipt path when comparing the replay.

```sh
review=docs/asi_retrieval_control_2026-11-16/final_review_2026-11-18
replay=$(mktemp -d)
python docs/asi_retrieval_control_2026-11-16/validate_controls.py "$replay" --save-documents
python "$review/verify_replay.py" "$replay" "$replay/final_receipt.json"
```

[Replay checker](verify_replay.py) · [Per-document, per-call and token-count receipt](validation_receipt.json) · [Original collision receipt](../offline_audit.json) · [Archived document audit](../archived_documents_audit.csv)
