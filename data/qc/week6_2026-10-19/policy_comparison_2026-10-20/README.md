# Final foil-policy comparison and approval decision — 2026-10-20

**Recommendation: consider a uniform ±1.00 Zipf rule, with Long–app, Man–cent
and Slow–hall. Do not adopt it automatically. Reject Long–click as the preferred
foil.** The alternative is numerically complete and ready to present for joint
human review, conditional on explicitly allowing a conventional lexicalized
shortening such as app. It is not an approved/frozen manifest or pilot-ready input.

The CSV and two-sheet workbook include all 51 lists, exact 15-word study sets,
critical lures, both policies' assignments and scores, the earlier click scenario,
current desk recommendations and blank final human approval/explanation fields.
The second sheet examines all current numerical Long/Man survivors plus Slow–hall.
Current desk advice is a fresh assessment using prior evidence and documented
lexical meanings; it is **not** a new independent human review. Historical
independent human recommendations are separately labeled with their original
foil, to prevent applying a hey/okay judgment to app/cent by mistake.

## Three-pair reassessment

**Long studied words:** short, fellow, narrow, John, time, far, hair, island,
road, thin, underwear, distance, line, low, rope. **Lure:** long.

Long–click: **REJECT recommendation.** Click is an ordinary noun/base verb, with
sound, button-activation and interpersonal-connection senses. However, a long
click is an established interface gesture, not only an invented possible phrase:
[Android's official OnLongClickListener documentation](https://developer.android.com/reference/android/view/View.OnLongClickListener)
documents that event. Duration connects directly to long/short/time; static
GloVe averages do not make this sense disappear. This conservative reassessment
strengthens the earlier caveat into a rejection recommendation; it does not
establish that a behavioral confound has been empirically observed.

Long–app: **ACCEPT recommendation conditional on lexical-policy approval.**
[Cambridge Dictionary](https://dictionary.cambridge.org/us/dictionary/english/app)
lists app as a count noun for an application and an informal food sense for an
appetizer (documentation checked 2026-10-20 via indexed dictionary content; direct
page fetch returned HTTP 403). Neither software nor appetizer has a specific
relation to the complete Long list. An app can concern any topic, but generic
possible subject matter alone was not used to reject ordinary nouns elsewhere.
No salient proper name, response expression, inflected verb or conventional
long-app phrase was identified. App is nevertheless a shortening: accepting
it must explicitly distinguish established dictionary nouns from unlexicalized
acronyms, URLs or clipped function words. It appears in neither explicit exclusion
file, but we do not silently interpret an intended blanket abbreviation ban away.

All six numerical Long survivors at ±1.00 are reviewed in `pair_reviews.json`:
okay/hey/wow are rejected as conversational; dude is informal address and has a
person/fellow link; click has the duration phrase; app is the conditional preference.
If lexicalized shortenings are forbidden, this review demonstrates no fully
recommended Long assignment at ±1.00, even with global reassignment.

**Man studied words:** woman, husband, uncle, lady, mouse, male, father, strong,
friend, beard, person, handsome, muscle, suit, old. **Lure:** man.

Man–cent: **ACCEPT recommendation.** The ordinary meaning is a monetary unit;
no specific person/sex/family/muscle relation was identified. Homophones scent
and sent are not studied here; incidental acronym/name uses are not dominant
ordinary readings. The closest GloVe reference is male, still below threshold.
Uniqueness requires freeing cent from Slow. Okay and wow remain conversational
rejections; mid is a positional modifier/slang form with a possible midlife/old
bridge and is not a clearer standalone control. All four numerical survivors
at ±1.00 are reviewed explicitly. Cent is the preferred ordinary noun under
these lexical standards, not an empirically normed unrelatedness guarantee.

**Slow studied words:** fast, lethargic, stop, listless, snail, cautious, delay,
traffic, turtle, hesitant, speed, quick, sluggish, wait, molasses. **Lure:** slow.

Slow–hall: **ACCEPT recommendation.** Hall has ordinary room/corridor meanings;
the surname Hall and homophone haul are secondary. Traffic or movement in a hall
is a generic scenario, rather than a distinctive slow/hall phrase or speed
synonym. No direct snail/turtle/molasses association was identified. Hall passes
the narrower ±0.80 rule as well; its reassignment is needed only to free cent.

## All-51 policy comparison and global assignment

| Pairing | ±0.80 current | ±1.00 proposal | Letter gap | Zipf gap | Maximum cosine | Mean cosine | Desk advice |
|---|---|---|---:|---:|---:|---:|---|
| Long | blank | app (preferred) | 1 | 0.95 | 0.083773 | 0.001619 | ACCEPT conditional on shortening policy |
| Long | blank | click (earlier scenario) | 1 | 0.99 | 0.142845 | 0.047931 | REJECT |
| Man | blank | cent | 1 | 0.99 | 0.187863 | 0.046466 | ACCEPT |
| Slow | cent | hall | 0 | 0.02 | 0.157009 | 0.020312 | ACCEPT |

Slow–cent previously had length gap 0, Zipf gap 0.02, max cosine 0.112601 and
mean cosine 0.043143. Hall's max cosine increases while its mean decreases;
both remain comfortably within the specified guards. The other 48 assignments
and their displayed original numerical values are preserved; freshly computed
±1.00 scores may differ only at floating-point rounding scale.

Both the earlier click scenario and preferred app scenario have 51 unique words.
Relative to ±0.80, **three rows change: two blank rows filled and one existing
assignment replaced**; this is not three replacements of existing words. Replacing
click with app changes one row relative to the earlier ±1.00 scenario. Numerical
candidate availability expands for all 51 lists, but a uniform tolerance is an
eligibility bound, not an instruction to discard already reviewed choices.
This comparison uses the explicit proposed policy of preserving the other 48,
then deterministic matching, rather than claiming an unconstrained global optimum
or a fresh automatic ranking would return these exact words.

The complete pinned wordfreq pool was freshly screened against original GloVe
6B 300d text for all 51 lists at ±1.00, not just the three proposed repairs.
`numerical_candidates_100.json.gz` preserves all passing options, including other
lists' old words, without reservations. `candidate_counts_all51.json` compares
the two frequency bounds, and `selected_scores.json` records all 16 reference
comparisons for every proposed word. `matching_options.json` records the explicit
reviewed option sets, seed 20261019 and assignment inputs; the existing deterministic
matching function is reused. No scientific exclusion file was edited.

| Frequency-gap statistic | Current ±0.80 (49 filled) | Preferred ±1.00 (51 filled) | Earlier click ±1.00 (51 filled) |
|---|---:|---:|---:|
| Mean absolute Zipf gap | 0.125102 | 0.158235 | 0.159020 |
| Median absolute Zipf gap | 0.020000 | 0.020000 | 0.020000 |
| Maximum absolute Zipf gap | 0.800000 | 0.990000 | 0.990000 |

Those means have different denominators: over the same 49 formerly filled rows,
the mean gap remains 0.125102 because Slow–hall and Slow–cent both differ by 0.02.
The increase in the 51-row mean comes from the two newly filled, lower-frequency
probes. ±0.80 permits at most approximately 6.31-fold frequency mismatch; ±1.00
permits tenfold, with app about 8.91 times and cent 9.77 times less frequent than
their lures. Length ±1, max cosine ≤0.20, mean cosine ≤0.10, original source-word/
lure/variant exclusions and global uniqueness are unchanged.

The wider band is scientifically defensible as a **documented exploratory
eligibility rule**, since it is uniform, preserves the semantic guards and avoids
per-list hidden exceptions or conversational foils. It is not evidence of equal
frequency or a confirmatory a-priori rule: it was proposed after feasibility
failures, allows a meaningful frequency mismatch and has no empirical association
norms, sense disambiguation or familiarity/POS/concreteness matching. Record that
history and the actual gaps, keep outcomes out of selection, and approve the
uniform rule, lexicalized-shortening treatment and preservation policy explicitly.
The same population of ±1.00 candidates is available to every list; only app and
cent exceed ±0.80 among the selected proposals. Nothing was adopted by this audit.

## Protocol check against the current explicit request

| Requirement | Confirmed documentation and calculation |
|---|---|
| Matched lists | 51; source mappings and published order retained |
| Conditions | full-list with all 15 words; zero-word with none |
| Document lengths | 512, 2,048, 4,096 tokens |
| Filler versions | 10 per list × condition × length |
| Documents per condition | 51 × 3 × 10 = 1,530 |
| Full-list calls | one recall + three recognition = 4/document; 6,120 |
| Zero-word calls | two recognition, no recall = 2/document; 3,060 |
| Total | 3,060 documents; 1,530 recall + 7,650 recognition = **9,180 calls** |

The current user message explicitly resolves the prior recall-allocation ambiguity.
The current research plan and transformer protocol review now record every item
above. `models/SPEC.md` remains the frozen human similarity-model specification,
not a Qwen behavioral specification; it agrees on 51 matched lists and 15 traces
and is not rewritten to describe Qwen. The transformer runner remains a placeholder,
so documentation agreement is not implementation validation. The separately latest
revised ASI schedule is still not found in the repository; no older schedule is
treated as authoritative. Schedule-file comparison is unavailable, not evidence
that the now-explicit 9,180-call arithmetic is still ambiguous.

Remaining implementation choices include target rotation, tokenizer/length
accounting, filler source/placement and seed derivation, model revision and decoding.
No documents were generated and no contamination checks are claimed to have passed.

## Joint decision before freezing

1. Decide whether uniform ±1.00 should replace ±0.80, accepting the documented
   frequency tradeoff and outcome-independent feasibility-driven provenance.
2. Explicitly allow or reject conventional lexicalized shortenings such as app;
   this does not authorize every acronym or other inappropriate token.
3. Review Long–app, Man–cent and Slow–hall personally; do not accept Long–click
   just to achieve 51. Review all remaining 48 proposed rows and prior borderline
   lexical advice, including High–funny; none has formal approval.
4. Approve preserving the other 48 words and the deterministic assignment procedure,
   both existing exclusions and unchanged semantic/length thresholds. Enter explicit
   final decisions in the workbook/CSV rather than treating desk ACCEPT as approval.
5. After decisions, generate a separately versioned approved 51-foil manifest,
   rerun checks and record its checksum. The existing ±0.80 manifest remains untouched.
6. Obtain the schedule for documentary comparison, settle remaining implementation
   settings and validate actual documents/templates before the pilot.

The **comparison is ready for joint human approval review**, including a feasible
51-word alternative and explicit decisions. The foil inventory is **not ready to
freeze**, and Week 6 / Week 7 pilot input readiness remains incomplete.

## Validation and reproducibility

All 33 focused tests passed (six new tests plus the earlier relevant checks).
Nine new scientific artifacts reproduced byte-for-byte after a fresh GloVe read,
full51 screening and matching. Both saved CSV and workbook sheets were checked
against the complete typed table, including numerical values and blank approvals;
workbook container timestamps are not treated as scientific reproducibility.
See `focused_tests.txt`, `reproducibility.json` and `file_manifest.json` for commands,
scope, hashes and the exact created/updated file inventory. Frozen data/results
have no tracked changes, the branch is unchanged, and no Qwen experiment, policy
adoption, foil approval, commit or push occurred.
