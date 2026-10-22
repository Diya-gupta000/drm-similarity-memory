# Revised transformer protocol: input review, updated 2026-10-20

## Current reconciliation status — 2026-10-21

The user has now supplied [the revised October 2026 ASI schedule](schedules/Diya%20%2B%20Phoebe%20ASI%20Schedule%20%E2%80%94%20revised.pdf). Its core document design and 9,180-call workload agree with this plan/protocol. See `data/qc/week6_2026-10-19/schedule_received_2026-10-21/discrepancy_report.md` for page references and remaining ambiguities. Separate Phoebe and Diya schedule-verification attestations remain unsigned; final release is not yet verified or frozen.

The current scientific decision record approves all 51 foils, including Long–okay, Man–cent, Slow–bare, Window–salary, King–fuel and Music–trust, with the uniform ±1.00 Zipf limit, strict intended-POS matching and documented lexical clarification. Approved intended targets are 39 nouns, 11 adjectives and one verb, including Wish as verb. The authoritative original scientific receipt remains `data/qc/week6_2026-10-19/joint_approval_2026-10-21/scientifically_approved_51_NOT_FROZEN.json`; the current schedule-attached record is `data/qc/week6_2026-10-19/schedule_received_2026-10-21/approval_records.json`. Historical “missing schedule,” unapproved-policy, earlier assignment and POS-status passages below are superseded by this addendum, not new scientific decisions. Final implementation settings and actual-list dry runs remain separate Week 7 prerequisites. No Qwen outcomes have been collected.

## Preserved earlier review history

Status: the current user request explicitly confirms the document design and
per-condition call allocation below. Foil selections and the proposed frequency
policy remain unapproved; implementation details below remain unsettled.
The separately titled October 2026 revised ASI
schedule and earlier October 13 instructions were not supplied or found in this
checkout. This record does not claim to reproduce either missing document.
The revised requirements take precedence over conflicting October 13 instructions
when those documents are available for comparison.

The original source contains 55 lists. The current five-space matched subset
contains 51 complete lists, each with all 15 studied entries in published order.
A studied target occurs in the full-list document; the critical lure is the
published, associated but absent item; an unrelated foil is a newly selected,
absent comparison word. These roles must stay distinct.

The requested generative model is Qwen2.5-0.5B-Instruct, separate from bare
DistilBERT embeddings used for similarity in the human arm. Qwen recall and
recognition responses are model behavior; published human false recall and
recognition are separate outcomes. No Qwen runner is implemented or run here.

Requested document design: full-list and zero-word control, lengths 512, 2,048,
and 4,096 tokens, with 10 independently seeded filler versions per list × length
× condition. There are no 10-word or 5-word conditions. Each full-list document
has three recognition probes: studied target, absent critical lure, absent foil.
Each zero-word document has two: absent critical lure and absent foil. Each list
needs one unique, reviewed unrelated foil; none is approved yet.

Pre-outcome selection refinement proposed 2026-10-21: match foils strictly to a
documented intended lure POS rather than requiring every foil to be a noun.
The source has no syntactic gold labels: contextual review finds 34 noun-dominant,
10 adjective-dominant and seven ambiguous lures, with working targets of 40 nouns
and 11 adjectives pending joint interpretation. The numerical thresholds and
all 55-list exclusions are unchanged. The POS package has 51 numerical review
candidates, but Long–okay is a conditional lexical-policy question and is omitted
from the 50-row strict-policy manifest. All decisions/assignments remain
PROPOSED, NOT APPROVED; see
`data/qc/week6_2026-10-19/pos_matching_2026-10-21/pos_matching_review.md`.

Further desk refinement on 2026-10-21 explicitly proposes Wish as a verb rather
than its preceding working noun interpretation; blog has a common verb use.
The new unapproved working targets are therefore 39 nouns, 11 adjectives and
one verb across 51 source rows. The final strict-policy proposal assigns 50
unique words, withholds Long–okay, replaces Music–labor with Music–trust and
retains independently reviewed Window–salary/King–fuel. A uniform
common-content-POS lexical clarification could permit consideration of okay,
but is not adopted. No numerical criterion or experimental call design changes;
see `data/qc/week6_2026-10-19/final_pos_review_2026-10-21/final_scientific_decisions.md`.

The current user request confirms separate calls: each full-list document has
one recall call plus three recognition calls, and each zero-word document has
two recognition calls and no recall call. There are 51 × 3 × 10 = 1,530 documents
per condition, hence 3,060 documents in total. Full-list calls are 1,530 × 4 =
6,120, and zero-word calls are 1,530 × 2 = 3,060, for **9,180 planned calls**
(1,530 recall + 7,650 recognition). This resolves the earlier recall-allocation
ambiguity using the user's explicit requirements, without assuming access to a
missing schedule or treating that schedule as independently verified.

Still specify the studied-target position/rotation, tokenizer and whether token
length includes instructions, study words and chat framing, filler source,
placement rule, model revision, decoding settings and per-version seed derivation.

Proposed document validation (lexical gate in `tools/document_contamination.py`,
now required by the data-only transformer preparation entry point):
reject filler containing any original studied entry, any original critical lure,
or any approved foil after case/Unicode/whitespace normalization and word-boundary
matching. Apply phrase matching for the excluded original multiword entries too.
Validate the final assembled document after tokenization/truncation: exactly the
15 intended entries in relative published order for full-list, none for zero-word,
and no lure or foil in either condition. Count occurrences against filler and
inserted-study spans separately so permitted studied occurrences are explicit.
Check templates and boundary-spanning phrases as well as filler. Recognition
probe words belong in the question, not the document. Reject and deterministically
regenerate a failed filler version, logging its seed and rejection; do not inspect
Qwen outcomes to select filler or foils. Approval and implementation of these
checks are required before any pilot can certify absence of contamination.

The standalone gate now checks final supplied text with exact intentional-study
spans, NFKC/case/format-character normalization, token boundaries, cross-boundary
phrases, documented conservative variants, and ebook/e-book spelling aliases.
It protects all original 55 lists' studied words/lures and all 51 provisional foils;
only the current list's 15 exact published-order insertion spans are exempted.
Its CLI rejects contamination/malformed or empty input, and its integration helper
derives deterministic retry seeds and returns no document if all attempts fail.
The transformer module now delegates document preparation to
`tools/prepare_transformer_documents.py`: the lexical gate is mandatory before a
record returns, document token length and exact decode must pass, and every
complete chat prompt must preserve the document and fit its supplied context
limit plus explicit output reservation. Four/two per-condition calls are checked.
There is no silent truncation and retries are deterministic with error logs.
The latest technical request specifies random alphanumeric filler. A seeded
letters/digits factory now supplies the existing API; actual tokenizer assets are
available in a separate ignored cache/runtime at immutable revision
7ae557604adf67be50417f59c2c2f167def9a775. The 24-document invented-list dry run
uses the actual Qwen2TokenizerFast at exact 512/2,048/4,096 document tokens, passes
ordered insertions and contamination checks, and reproduces exactly. All 72
prepared chat prompts fit the verified checkpoint context of 32,768 tokens with
8,192 tokens reserved as a capacity stress test; the tokenizer's generic metadata
of 131,072 is not used as the model context limit. No model weights or responses
are involved. Actual experimental prompt/placement/target/revision/decoding choices
still need review; response collection remains unimplemented. Invented-list tests
are not scientific approval or certification of final approved-input documents.

See [the dated audit](../data/qc/week6_2026-10-19/report.md) for evidence,
proposed foil selection, missing-source limitations and approval decisions.

Latest Week 6 input update (2026-10-20): official wordfreq 3.1.1 and GloVe 6B
300d resources were acquired and verified in the earlier audit. Subsequent
independent review and explicit desk adjudication now give 49 unique proposed
assignments under the proposed uniform ±0.80 Zipf rule, with Long and Man blank.
All 16 disagreements and 12 independent uncertainties have recommendations,
not final approval. The current ±0.80 manifest remains PROPOSED or UNRESOLVED.
The current user request now confirms the call allocation and 9,180 total above;
the earlier workload ambiguity is resolved. The separately revised schedule file
is still unavailable, so agreement with that document cannot be independently
certified. The new policy comparison proposes Long–app, Man–cent and Slow–hall
under uniform ±1.00, subject to explicit lexicalized-shortening and frequency-policy
approval; it rejects Long–click for the established long-click phrase. This is a
separate comparison, not an adoption or edit of the ±0.80 manifest.
Latest provisional assignment update: the user's current request specifies
Long–app, Man–cent and Slow–hall for a complete 51-row proposed manifest in
`data/qc/week6_2026-10-19/provisional_51_2026-10-20/foil_manifest_51.csv`.
Uniform ±1.00 and conventional lexicalized shortenings remain **PROPOSED,
NOT APPROVED**, as does every assignment. The historical ±0.80 manifest and
policy comparison remain unchanged. See the audit and new provisional approval
checklist for evidence and remaining decisions.

The latest two-reviewer scientific approval sheet and integration report are in
`data/qc/week6_2026-10-19/approval_and_integration_2026-10-20/`. All nine scientific
decision items and 51 foil assignments have separate blank Phoebe/Diya checkbox
and notes fields. No scientific decision was approved in preparing that sheet.
