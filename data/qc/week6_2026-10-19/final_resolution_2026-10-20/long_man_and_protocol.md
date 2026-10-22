# Long/Man and protocol decisions — 2026-10-20

All changes below are sensitivity proposals, NOT APPROVED and NOT ADOPTED.
The actual proposed-final manifest retains ±0.80 and leaves Long and Man blank.

## Exhaustion and global reassignment

The pinned 25,941-token base pool becomes 25,926 after the existing sensitivity
lexical exclusions. No original foil is reserved in this numerical search.

| Filter | Long | Man |
|---|---:|---:|
| Pass ±1 letter | 6,831 | 3,654 |
| Also pass ±0.80 Zipf | 419 | 247 |
| GloVe coverage | 419 | 247 |
| Fail max only | 4 | 7 |
| Fail mean only | 0 | 1 |
| Fail both semantic rules | 413 | 238 |
| Pass both semantic rules | 2 | 1 |
| Numerical survivors | hey, okay | okay |
| Acceptable after conversational-form review | 0 | 0 |

Thus neither a collision nor prior reservations causes the shortage. With both
lexical option sets empty, even unrestricted reassignment cannot produce a full
matching. Retaining hey/okay would be a substantive lexical-policy change,
which we do not recommend. All candidate comparisons, not just selected words,
are retained in `numerical_candidates_all51.json`; the counts and full 16-vector
scores are separate machine-readable evidence.

We reused the earlier exhaustive vocabulary evidence rather than rerunning it:
the full 321,180-entry wordfreq list added zero eligible vocabulary tokens beyond
the top-50,000 pool under its filters, and the GloVe-first search added none.
That earlier conclusion concerns vocabulary coverage, not an exhaustive human
judgment of every possible association.

## Alternative resources and lexical policies

The official [CMUdict documentation](https://github.com/cmusphinx/cmudict)
documents a public US English pronunciation dictionary. Its inventory could
support spelling/pronunciation review, but adding dictionary entries while
retaining the same wordfreq frequency estimates cannot create a token absent
from the complete qualifying wordfreq pool. This is a set/filter argument;
we did not download or empirically re-screen CMUdict in this session.

The official [wordfreq documentation](https://github.com/rspeer/wordfreq/blob/master/README.md)
describes its multi-source frequency estimates and SUBTLEX-derived data. A
separately pinned SUBTLEX frequency source could be investigated as a new
frequency estimator, but it would change the meaning of the frequency match.
It requires a selected corpus/version, licensed download, checksum, a documented
Zipf conversion, re-scoring all 51 lures and candidates, and approval before
selection. We have not acquired or validated that alternative frequency table.
No evidence currently shows that it would resolve these two lists.

Allowing ordinary plural nouns, base verbs, lexicalized activity nouns or ebook
does not rescue Long/Man: the current numerical survivors are still only
conversational forms. Removing profanity/name exclusions or admitting hey/okay
is not recommended. An isolated ±2-letter sensitivity with frequency held at
±0.80 adds no numerical survivor for either list, so that change offers no benefit.

## Smallest tested useful modification

We searched unchanged semantic thresholds and length ±1 through Zipf gaps 1.50.
The documented ordinary-content shortlist first supports a complete unique
assignment at ±0.99. Below that boundary Man has no shortlisted ordinary content
word (wow is conversational; explicit exclusions still apply). Prefer a rounded
**uniform ±1.00 Zipf rule**, if Diya and Phoebe approve widening frequency
matching, rather than an exact data-tuned ±0.99 cutoff or hidden per-list exceptions.
This is the smallest useful frequency change demonstrated here; it is not proof
that a different frequency corpus or an untested scientific policy cannot do better.

| List | Sensitivity proposal | Letter gap | Zipf gap | Max cosine | Mean cosine |
|---|---|---:|---:|---:|---:|
| Long | click | 1 | 0.99 | 0.142845 | 0.047931 |
| Man | cent | 1 | 0.99 | 0.187863 | 0.046466 |
| Slow | hall, freeing cent | 0 | 0.02 | 0.157009 | 0.020312 |

The isolated assignment keeps the other 48 current proposed words exactly the
same, with 51 unique candidates. This is a feasible matching using the existing
reviewed choices, not a claim that a fresh numerical ranking at ±1.00 would return
the same 48 words. All 51 assignments and nine tolerance scenarios are in
`global_reassignment_sensitivity.json`; complete scores are in the numerical and
Long/Man sensitivity JSONs. At ±0.80, ±0.85, ±0.95 and ±0.98 this content shortlist
still fills only 49; at ±0.99 and ±1.00 it fills 51.

Click is an ordinary noun/base verb, but a long-duration click and interface
wording provide possible time-related readings; explicitly review this against
Long's time, short and distance words. Cent is an ordinary unit noun and has no
identified specific person/sex association; its nearest reference is male,
still below the numerical cutoff. Hall is an ordinary building noun with no
specific speed/delay link; incidental surname readings should be judged using
the same salience standard as other common nouns. These are new human-review
decisions, not approved repairs.

Tradeoff: ±0.80 permits up to approximately 6.31-fold frequency differences;
±1.00 permits 10-fold differences. The two boundary candidates are about 9.77
times less frequent than their lures. This weakens frequency matching while
preserving semantic and length guards. It does not match part of speech,
concreteness, familiarity, or every sense of a word. Predefine the uniform rule
and any preservation-of-reviewed-assignments policy before a new selection;
do not tune it using experiment outcomes. If click is unacceptable, keep Long
unresolved and review the larger-gap alternatives rather than forcing a fill.

## Research-plan, schedule and specification comparison

The current research plan and `models/SPEC.md` agree on 51 matched lists and 15
studied entries. SPEC describes the human similarity model; it is not a Qwen
behavioral protocol. `docs/transformer_protocol_review.md` records the requested
critical-lure/unrelated-foil roles, full-list and zero-word controls, lengths
512/2,048/4,096 and 10 versions, but is explicitly a requirements transcription.
Repository filename/content searches found no separately supplied latest revised
ASI schedule and no implemented transformer specification beyond the placeholder
runner. Therefore agreement with that schedule cannot be certified.

The transcribed design has 3,060 documents and 7,650 separate recognition calls.
Adding recall for full-list documents only gives 9,180; adding it for both
conditions gives 10,710. The schedule/recall allocation, target rotation,
token-length accounting, filler settings and model/decoding revisions remain
approval decisions. No generated documents exist in this workflow, so final
document, template and filler contamination checks have **not** passed.

## Required approval before freezing

1. Review all 49 filled manifest rows and the 25 original-rejection judgments;
   the 16 disagreements and 12 independent uncertainties have explicit advice,
   not collaborator approval. Give particular attention to High–funny,
   Cabbage–quartet, Car–era, Chair–ocean, Health–artists, Mountain–database,
   Music–fuel, Smell–logic and Swift–clerk, and the retained Cottage–betting,
   Doctor–finish, Foot–drug, Justice–species, Stove–ebook and Cold–text.
2. Approve the uniform numerical rule, both explicit exclusion files, plural/
   base-verb/activity-noun/compound spelling treatment, and the recorded lexical
   salience standard. Automated scores are screening evidence, not approval.
3. Decide whether to authorize uniform ±1.00 Zipf and the proposed Long–click,
   Man–cent, Slow–hall reassignment. This change has not entered the manifest.
4. If approved, regenerate a separately versioned complete manifest, repeat
   exclusions/uniqueness/scores and obtain explicit approval for every final
   pairing; then record the approved manifest checksum before freezing.
5. Obtain the latest schedule and settle workload/protocol settings. Generate
   and check actual documents/templates for contamination before the Week 7 pilot.

Week 6 remains incomplete; the inputs are not ready for the pilot.
