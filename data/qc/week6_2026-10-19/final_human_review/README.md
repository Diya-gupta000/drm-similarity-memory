# Week 6 final human-review package

**Review package complete; foil selection NOT complete. All assignments are
PROPOSED and NOT APPROVED.** Recommendations are assistant desk-review judgments,
not Diya's or Phoebe's decisions. ACCEPT means no specific objection identified,
conditional on a consistent lexical policy; it never means approved or validated
as conceptually unrelated. REJECT and MANUAL REVIEW likewise do not edit any input.

## Start here

For the single ±0.80 approval CSV and new replacement candidates, use the
[approval worksheet package](approval_worksheet/README.md). It preserves the
original comparison/review evidence and leaves all human decisions blank.

1. [Compare all 51 lists side by side](comparison_all_51.md).
2. [Inspect all 54 distinct pairings in detail](pair_review_all_54.md): both
   scenarios' scores, six review dimensions, and all 15 studied words per pair.
3. Record your decisions in [the 51-row comparison CSV](comparison_all_51.csv)
   and [the 54-pair review CSV](pair_review_all_54.csv). Diya/Phoebe decisions,
   reasons and final approval fields are blank/PENDING, not prefilled.
4. [Provenance and counts](manifest.json) and [focused test results](focused_tests.txt).

The current inventory is untouched. The ±0.80 column reuses the prior isolated
`proposed_frequency_0.80_lexical_refinement` scenario, including its additional
proposed lexical exclusions; it is not a frequency-only comparison with an
otherwise identical finite exclusion list. Both policies and their hashes are
recorded. Length remains ±1 letter, maximum cosine 0.20 and mean cosine 0.10.
No thresholds, source data or assignments were changed for this package.

## Six affected rows

| List | Change | Original ±0.50 | Proposed ±0.80 | Original recommendation | Proposed recommendation |
| --- | --- | --- | --- | --- | --- |
| Health | NEWLY FILLED | unresolved | videos | No pairing | MANUAL REVIEW |
| Long | NEWLY FILLED | unresolved | hey | No pairing | MANUAL REVIEW |
| Man | NEWLY FILLED | unresolved | okay | No pairing | MANUAL REVIEW |
| High | CHANGED ASSIGNMENT | thank | lord | MANUAL REVIEW | REJECT |
| Slow | CHANGED ASSIGNMENT | hall | cent | ACCEPT | ACCEPT |
| Wish | CHANGED ASSIGNMENT | cent | blog | REJECT | ACCEPT |

All other 45 pairs occur in both scenarios. The union therefore has 54 distinct
pairings, not 99 independent proposals. The three original empty cells receive
MANUAL REVIEW in the comparison as unresolved decisions; they are excluded from
pair/recommendation counts because there is no original foil to review.

## Recommendations and priority concerns

| Scope | ACCEPT recommendation | REJECT recommendation | MANUAL REVIEW recommendation |
| --- | ---: | ---: | ---: |
| Original 48 actual pairings | 18 | 6 | 24 |
| Proposed ±0.80 set of 51 | 19 | 6 | 26 |
| Union of 54 distinct pairs | 20 | 7 | 27 |

The union's seven REJECT recommendations are Pen/jay (bird/quill), Rough/filed
(surface smoothing), Spider/jumped (jumping spiders/fright), Wish/cent (studied
money), Soft/loan (soft loan phrase), Sweet/grand (good/nice evaluative overlap),
and proposed High/lord (high lord phrase/title). All remain NOT APPROVED; the
recommendation does not remove them from their source scenario.

Long/hey and Man/okay are HIGH-priority MANUAL REVIEW, not automatic rejections.
Hey is a greeting/interjection; okay can be an affirmative response as well as a
stimulus word. Check the exact intended document, instructions and response
format. No Qwen output or generated filler was inspected, so actual confusion or
contamination has not been demonstrated. Proposed High/lord also has religious
and title/name-like senses; Health/videos needs topic review. Ordinary polysemy
and grammatical mismatch alone are not new automatic exclusions.

Every detailed review covers spelling, grammatical form, names, ambiguity and
associations, exact normalized original-token overlap, and document/template
contamination. All 54 pairs avoid exact original studied-word/lure/component
identity. This does NOT certify absence of inflectional relations, semantic links
or accidental future occurrences in filler. No spelling was silently corrected.
Other flagged issues include ebook/e-book, led/LED/lid, vary/very, specialized
sepsis, religious terms, surname senses and function words such as shall.

## Decisions Diya and Phoebe must make

1. Approve a **uniform frequency rule**: retain ±0.50 with three unresolved rows,
   or authorize a revised band such as ±0.80. Approve the exact lexical exclusion
   policy too, including the extra sensitivity exclusions. Keep the semantic and
   length limits fixed unless a separate documented change is explicitly approved.
2. Decide a consistent policy for names/religious terms, abbreviations/shortened
   forms, spelling variants, function words and inflected forms. No POS-matching
   rule has been added. If you require one, specify it before regenerating candidates.
3. Independently inspect each candidate against its lure and all 15 studied words,
   record accept/reject/review plus a reason, and resolve disagreements. At minimum
   reconsider all seven recommended rejections and the hey/okay/lord priorities;
   inspect ACCEPT rows as well. An ACCEPT recommendation is not a researcher vote.
4. Decide replacements for rejected/unresolved pairs. Regenerate under the approved
   policy and deterministic seed-20261019 assignment; review any other changed rows
   caused by enforcing uniqueness. Do not assume the current ±0.80 column is a
   reviewed final 51-set, or silently splice together scenarios with a new algorithm.
5. Freeze only after 51 unique, reviewed assignments exist and both researchers'
   final decisions are recorded. Recheck global original-word/lure exclusions,
   approved variants, length/frequency gaps, all 16 semantic comparisons and hashes;
   save a versioned decision log and final input manifest.

Before the Week 7 pilot, separately settle the missing revised ASI schedule,
recall allocation for the 9,180 calls, tokenizer/length and filler settings,
and implement/test exclusion of every final foil and lure from memory documents.
Recognition questions intentionally mention probe words; memory documents must
not accidentally contain absent probes. Check templates and assembled documents
with clear scope, rather than claiming that this input-identity check tested them.

The package can now be reviewed. **The foil inventory cannot yet be frozen and
the full input package is not ready for the pilot.**

## Supplied independent review incorporated

The later [independent-review package](../independent_review/README.md) preserves
this package and overlays the supplied 21 ACCEPT / 18 REJECT / 12 NEEDS REVIEW
advice, with 16 disagreements and new replacement proposals. No prior table was
overwritten or automatically approved. Use that package for the latest comparison.
