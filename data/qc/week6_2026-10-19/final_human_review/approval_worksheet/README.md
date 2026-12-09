# Approval worksheet and replacement search

All records remain **PROPOSED and NOT APPROVED**. Fill `My decision` and
`My explanation`; no decision has been filled on your behalf. The column named
`Automatic recommendation` carries forward the assistant desk-review recommendation,
not an experimental result or a researcher vote.

## Files to use

- [51 proposed assignments](approval_51_zipf080.csv): one list per row, all 15
  studied words in published order, lure, foil, letter/frequency differences,
  maximum/mean cosine, recommendation, rejection/priority flags and blank inputs.
- [Alternative candidates](alternatives_zipf080.csv): up to ten numerical
  alternatives per searched list, with lengths, both frequencies, gaps, maximum,
  mean, closest reference, all 16 cosines, ranking and lexical concerns.
- [Seven-rejection register](seven_rejection_flags.csv): explicitly separates
  six current ±0.80 rejections from historical Wish/cent. Under ±0.80, Wish's
  proposed foil is **blog**, not cent; cent is proposed for Slow.

CSV files preserve blank fields and numerical evidence but do not store workbook
formatting, filters or validation menus. Use your spreadsheet application's
filter on recommendation or priority; do not treat ACCEPT recommendations as
completed decisions. Suggested decision values are ACCEPT, REJECT and MANUAL REVIEW.

## Exact pairings requiring substantive personal review

**Six current REJECT recommendations:** Pen/jay, Rough/filed, Spider/jumped,
Soft/loan, Sweet/grand and High/lord. Inspect the reasons and decide whether to
reject, replace or override the recommendation with a recorded explanation.

**Two additional priority reviews:** Long/hey and Man/okay. They are greeting/
affirmative tokens. Check grammatical suitability and the actual recognition,
instruction and filler text before accepting them as quoted probe words.

**Other 24 current MANUAL REVIEW recommendations:** Anger/newly, Bitter/meters,
Butterfly/obtaining, Cabbage/motions, Car/god, Chair/honor, Cold/text,
Command/ancient, Cottage/betting, Cup/led, Doctor/finish, Foot/drug,
Health/videos, Justice/species, Lamp/fled, Lion/vary, Mountain/religion,
Mutton/sepsis, River/shall, Shirt/false, Smell/faced, Stove/ebook, Swift/bacon
and Whiskey/jointly.

The remaining 19 rows carry ACCEPT recommendations, including Wish/blog; these
also require your actual decision before freezing. The historical Wish/cent
rejection must be acknowledged as context, not accidentally imported as the
current Wish assignment. All 51 selected pairs must ultimately be reviewed
against their lure and all 15 studied words, with Diya/Phoebe disagreements resolved.

## What the alternative search did

It reused wordfreq 3.1.1 and the verified GloVe 6B 300d cache, the existing
candidate pool and **both previously proposed lexical-exclusion files**. It held
length ±1, absolute Zipf gap ±0.80, maximum cosine ≤0.20 and mean cosine ≤0.10.
Seed 20261019 and the established rank order remain fixed: length gap, frequency
gap, maximum cosine, seeded SHA-256 tie key, spelling. No added lexical flags
were silently applied as selection rules.

The search covers 33 lists: all 32 currently rejected/questionable rows plus Wish,
whose rejected original foil needs historical tracking. It excludes every foil
word already reserved in the proposed 51-row set. For 31 lists it reports the
first ten numerical alternatives, or all available when fewer exist, for a total
of **304 candidates**. High has six and Health has eight; the other successful
searches have at least ten. Long and Man have zero and receive explicit rows
with blank unavailable statistics, not false zero scores. Thus the CSV has
306 rows including these two absence records.

### Important shortage and assignment limitation

There is **no unreserved replacement** for Long/hey or Man/okay under these
rules. This statement includes the current reservation constraint; it does not
pretend that the existing hey/okay words fail numerically. The earlier refined
graph admits hey/okay for Long and okay for Man, so a unique full set depends on
these choices. If you reject either pairing, the present rule/pool cannot simply
produce another unique foil without an explicitly approved methodological change.

Alternative shortlists are not jointly assigned. Some candidates occur in several
lists' shortlists; the CSV names those collisions. Selecting individually acceptable
alternatives still requires a new deterministic global matching and review of any
resulting changes. No worksheet choice currently changes the original inventory.

### Examples worth inspecting, not replacements selected for you

| Pair to reconsider | Numerical alternative | Rank | Letter gap | Zipf gap | Maximum cosine | Mean cosine |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Pen/jay | hop | 5 | 0 | 0.02 | 0.130571 | 0.049862 |
| Rough/filed | chart | 10 | 0 | 0.02 | 0.143749 | 0.037132 |
| Spider/jumped | fiscal | 7 | 0 | 0.01 | 0.137488 | 0.006762 |
| Soft/loan | crew | 2 | 0 | 0.02 | 0.171252 | 0.038137 |
| Sweet/grand | coast | 1 | 0 | 0.04 | 0.182957 | 0.034840 |
| High/lord | funny | 4 | 1 | 0.73 | 0.179344 | 0.076861 |
| Health/videos | seconds | 3 | 1 | 0.58 | 0.184623 | 0.063102 |

These examples need the same sense/grammar/document checks as every other row.
For example, crew has clothing-related senses and funny may evoke other meanings
of high. No example is accepted or approved by the researchers.

## Lexical concerns are not hidden

The numerical rank often promotes unsuitable names or abbreviations. All 304
rows have explicit concerns or a limited surface-review note; their inclusion
does not certify lexical acceptability. Name-like candidates, month abbreviations,
profanity, informal answer tokens, British spellings and ambiguous forms are
flagged. The finite existing exclusion lists are not exhaustive dictionaries.

Specific problems include Spider/errors through studied bug, Pen/pot through a
pen pot holding pencils/markers, Rough/quote through a rough quote/estimate,
and Wish/grey as a spelling variant of globally excluded studied gray. These
are review recommendations, not unrecorded automatic removals. Regional-spelling,
homophone, name, grammatical-form and abbreviation policies still need agreement.
No spelling was corrected and no failed numerical threshold was overridden.

## Methodological decisions to approve

1. The **uniform ±0.80 frequency rule**, length ±1, maximum cosine 0.20 and
   mean cosine 0.10, together with the exact two proposed lexical-exclusion files.
2. A consistent lexical policy for names, religious terms, abbreviations,
   spelling/homophone variants, grammatical forms and conversational/function
   words. Decide specifically whether hey and okay can be valid probe words.
3. Your pair-by-pair decisions and replacement choices, followed by a reproducible
   unique global assignment. Human association judgments must not be replaced by
   numerical PASS, and shortlist collisions must be resolved.
4. Final document/probe separation and contamination checks. Inspect all future
   memory documents, filler and templates for final foils, lures and unintended
   studied words. Such documents do not yet exist here, so absence is untested.

Only freeze a 51-row manifest after human decisions, replacements, global matching
and final validation are complete. The revised ASI schedule and the 9,180-call
allocation remain separate protocol/pilot decisions. This worksheet does not
approve inputs or establish pilot readiness.

## Verification and provenance

Seventeen focused tests passed, including all 51 worksheet rows and pending
decision fields, seven rejection flags, all numerical alternatives and their
16 recomputed comparisons, current-foil exclusion, unchanged input/policy hashes,
and the earlier review/investigation tests. See `focused_tests.txt` and
`worksheet_manifest.json`. No frozen source validation, Qwen run or full
historical suite was repeated.

The CSV author uses the bundled Artifact Tool with typed values, inspection and
preview verification. CSV serialization preserves those values and blank fields;
no additional XLSX was created. Rebuilding refuses to overwrite nonblank
`My decision` or `My explanation` fields. Save completed decisions before any
approved regeneration. The archived inventory and scenario CSV remain unchanged.
