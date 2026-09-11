# Similarity-Space Qualitative Sanity Checks

## Purpose

This is pre-model qualitative QC of whether each frozen representation behaves according to its intended geometry before comparing false-memory predictions. No outcome variable was used to tune these checks. Anomalies were retained and investigated; similarity definitions were not changed based on the results. No memory-model or criterion-data changes were made. These results do not establish that any space predicts false memory better.

## Data and procedure

Inspection began on clean branch `phoebe/qualitative-sanity-checks`, HEAD `a4a709e7343844a8d04ea0a95b1ef3542516048c`. There was no existing `notes/sanity_memo.md` or repository AGENTS.md. Existing implementations, coverage reports, cache metadata, correlation tooling, and seeded phonological QC were inspected before edits.

Sources are the frozen `data/v1.0/appendix_a.csv` and `appendix_b.csv`: 55 lists × 15 positions = 825 studied-word occurrences, 743 unique studied words, 55 critical lures, and 779 combined unique words. Existing `tools.correlate_similarity_spaces.load_pairs` projects only `list`, `position`, `word`, and `critical_item` at read time, validates list-to-lure mapping, and sorts by normalized list and position. Repeated words remain separate list-position observations. No outcome columns enter the QC tables or example selection.

For each semantic space and row, call `similarity(study_word, own_lure)` and compare with the arithmetic mean of scores to **all 54 other critical lures**. Every score must be available for an eligible comparison; incomplete panels are explicitly excluded, never averaged over a selectively available subset or filled with zero. Own scores remain recorded even when the panel is incomplete. Summary means and medians are over eligible rows; “unrelated median” is the median of the 54-lure row means, not a pooled pair median. Difference is own score minus that row mean, and the proportion uses strict `> 0`; ties count as anomalies. Per-list summaries use the same rule. All summaries are descriptive; repeated words and within-list dependence preclude treating these as independent inferential observations.

“Unrelated” is an operational other-list comparator, not a verified absence of semantic relationship. All 54 are retained, including 19 studied-word occurrences whose spelling equals another lure (hence cosine self-similarity near 1). No identity or semantically overlapping comparisons are removed. No semantic sampling or new seed is needed.

Readiness: LSA, GloVe, primary bare DistilBERT, and phonology are auditable with their frozen local artifacts. BAS is implemented and its own-lure scores are auditable, but the full unrelated panel is **not auditable from the supplied cache**. `data/raw/usf_free_association` is absent from this checkout and ignored by Git. In the follow-up investigation, all eight official files were recovered into temporary storage and matched every recorded SHA-256; the raw coverage findings below supersede the initial inability to inspect those files. The existing BAS cache has only 825 original list-position rows; repeated studied words supply at most one other-lure score per row. Of 825 panels, 663 have zero available other-lure scores and 162 have one. None has 54. Those limited comparisons are not an unbiased substitute for the requested panel.

Frozen definitions and missing policies:

| Space | Representation and similarity | Missing handling |
| --- | --- | --- |
| BAS | USF forward association strength in direction studied-word cue → lure response; this is the DRM BAS direction | Frozen cache assigns implicit zero for a normed cue with no recorded target; this is a disputed assumption, not explicit raw evidence. New raw diagnostic uses recorded pairs only; uncached/unreported pairs stay unavailable |
| LSA | Günther et al. pretrained TASA 300-dimensional vectors, L2-normalized dot product (cosine) | Normalize case/whitespace; no phrase composition or substitution |
| Static | Frozen GloVe 6B 300d, cosine | Exact lookup first, then Unicode casefold only; no imputation |
| Contextual | Frozen DistilBERT `distilbert/distilbert-base-uncased`, revision `12040accade4e8a0f71eabdb258fecc2e7e948be`; primary bare word; final hidden layer, arithmetic mean of target WordPieces only, 768d cosine | Existing cached target extraction; special tokens excluded; no failed items here |
| Phonological | CMUdict 1.1.1 first stored pronunciation, stress digits removed; `1 − token_Levenshtein/max(token_lengths)` | Missing pronunciation unavailable; no guessed forms or variant switching |

The contextual designation does not imply a sentence-level or task-specific context. The prespecified carrier `The word is {word}.` remains a robustness variant, not a replacement for primary bare encoding. [Representation documentation](../docs/similarity_spaces.md), [coverage audit](../data/qc/coverage.md), and [transformer provenance](../data/transformer/README.md) retain the original choices. This QC's complete-panel eligibility rule does not adopt a downstream model missing-value policy.

### Semantic summary

| space | eligible | excluded | own_mean | own_median | unrelated_mean | unrelated_median | difference_mean | proportion_expected | nonpositive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bas | 0 | 825 | NA | NA | NA | NA | NA | NA | 0 |
| glove | 821 | 4 | 0.353663 | 0.350429 | 0.106503 | 0.110163 | 0.247160 | 0.951279 | 40 |
| lsa | 821 | 4 | 0.232067 | 0.175732 | 0.009154 | 0.007665 | 0.222913 | 0.894032 | 87 |
| transformer | 825 | 0 | 0.685391 | 0.687098 | 0.596884 | 0.602885 | 0.088507 | 0.882424 | 97 |

BAS `NA` is unavailable evidence, not a zero effect or a failed hypothesis. Its 825 exclusions comprise 102 unavailable own scores and 723 available own scores with incomplete comparison panels.

## BAS

### Exact cause of primary Eligible N = 0

The project direction is **studied-word USF CUE → critical-lure USF TARGET**, using the raw `FSG` column. `BSG` is not substituted, and neither the reverse pair nor a symmetric average is used.

The code path is:

1. `tools/cache_bas_space.build_cache` iterates only the 825 Appendix A studied-word/own-lure rows. It writes `exact_pair`, `implicit_zero`, or `unavailable_cue` under that same direction.
2. `similarity/association.USFBASSpace` loads the finite cached values into `_scores[(studied, lure)]`. Its pair-level `can_score` checks that key, and `similarity` raises `UnscorablePairError` if it is absent. Cue and target vocabulary membership alone does not establish a cached pair.
3. `tools/qualitative_space_checks.semantic_checks` calls `similarity(study_word, lure)` for every one of the 55 lures, excluding the own lure from the comparison mean. The wrapper records unavailable pairs as NA; a row is eligible only if its own score and all 54 other-lure scores are finite.
4. The cached implementation supplies 723 own values (416 exact records and 307 pre-existing implicit zeros), plus 162 other-lure row-occurrence scores because some studied words belong to two lists. There are 663 rows with zero other scores and 162 with one; no row has 54. This gives 885/45,375 callable directed row-occurrence queries (1.9504%), or 723/40,865 unique directed pairs (1.7692%). Thus every row is excluded: 102 unavailable own scores and 723 incomplete panels.

**The immediate cause is the restricted cache plus complete-panel eligibility, not reversed queries or an observed failure of the semantic expectation.** Raw-source sparsity is a separate constraint demonstrated below. No loader exception was mistakenly treated as a scientific zero, and no scoring/query bug was found.

### Raw-source recovery and a pre-existing missingness conflict

The eight provenance-listed `Cue_Target_Pairs.*` files are documented in `data/SOURCES.md` and `data/bas/metadata.json`, but were not present in this checkout, are not tracked at HEAD, and are excluded by `.gitignore`. They were retrieved into `/tmp/week8-bas-usf` using the exact official HTTP URLs recorded in SOURCES (the HTTPS certificate failed validation). **All eight SHA-256 digests match the frozen metadata exactly.** No file under the repository's frozen raw-data or BAS directories was written. This is recovery of the identical recorded source, not a new version or substitute resource. The new audit requires the complete file set and rejects checksum mismatches.

The existing loader parsed 72,176 directed records and 5,018 distinct cues. Every one of the 416 `exact_pair` own-lure cache rows exists with the identical FSG in the raw files; no cache status/exact-score mismatch was found. The 307 `implicit_zero` own rows have no exact raw record; the 102 unavailable own rows likewise do not have the requested record.

There is a **confirmed documentation/policy conflict**: `similarity/association.py`, `data/bas/README.md`, and `docs/similarity_spaces.md` describe a missing target for a normed cue as zero, whereas the prior [raw-USF audit](../data/qc/appendixA_bas_crosscheck.md) explicitly states that Appendix A reports responses produced by at least two people, with singleton responses separate, so absence is not evidence of zero. The earlier version of this memo's “measured zero” wording overstated that evidence. The frozen implementation and all 307 stored zeros remain unchanged, but the follow-up diagnostic does **not** use them as observations. This unresolved policy issue should be reviewed separately before broader scientific reliance on the implicit-zero rule; this task makes no silent repair.

For example, `mad → anger` has no explicit row, despite the cached zero. `mad → angry` is a different target and cannot replace it. `range → mountain` likewise has no explicit row, whereas `range → stove = .149` is recorded. These observations preserve exact direction and lexical identity.

### Raw directed-pair coverage without filling absent records

Unit: 825 studied-word/list-position occurrences × 55 critical lures = 45,375 directed queries. Repeated words are retained as separate occurrences; unique-pair counts are also reported.

| Measure | Frozen callable cache | Explicit raw FSG records only |
| --- | ---: | ---: |
| Own-lure available | 723 (includes 307 implicit zeros) | 416 |
| Rows with at least one other-lure value | 162 | 325 |
| Rows with all 54 other-lure values | 0 | 0 |
| Rows with own plus at least one other | 162 | 183 |
| Rows with own plus all 54 others | 0 | 0 |
| Other-lure directed occurrence values | 162 / 44,550 | 413 / 44,550 |
| Total directed occurrence values | 885 / 45,375 (1.9504%) | 829 / 45,375 (1.8270%) |
| Unique directed pairs available | 723 / 40,865 | 723 / 40,865 |

The equal unique-pair counts are coincidental: the sets differ because the cache includes implicit zeros while raw norms contain additional explicit non-list pairs. There are 723 rows with a cue appearing in raw norms, but being a reported cue does not make its 55 requested targets explicitly available.

The raw other-lure-count histogram is: **0: 500 rows; 1: 244; 2: 75; 3: 5; 4: 1**. “Sufficiently complete” for the original check means all 54, giving zero. Predetermined descriptive thresholds of 5, 10, 27, and 54 all give zero rows; threshold 1 gives 325 rows, of which 183 have an explicit own association. Unreported pairs cannot be distinguished here as never elicited, singleton, or otherwise omitted; the audit does not infer that their actual strengths are zero.

### Choice and tradeoffs

**A. Mean of available reported other-lure strengths:** mathematically valid as a conditional descriptive comparison among recorded associations, provided own-lure FSG is also explicitly recorded and at least one other-lure record exists. It is **not** an estimator of the 54-other-lure mean: availability depends on response production/reporting, the competitor set varies by cue, and requiring a reported own association also selects the sample. Both sides are selected; the net bias relative to all rows is not known. Other lures with explicit responses are associated targets, not established “unrelated words.” Equal row weighting avoids giving high-response-degree cues greater weight within the summary, but does not remove selection bias.

**B. Minimum comparison coverage:** an externally justified minimum could reduce instability from tiny panels but further select cues with many reported links to the project's lure set. Thresholds must not be chosen after inspecting effects. Here even five recorded other lures leaves no rows; choosing two, three, or four merely to obtain a convenient sample would not make the missing data ignorable. We retain the minimum of one only to define A's mean, not to certify adequate full-panel coverage.

**C. Structural limitation:** the original all-other-lures check is unavailable in these sparse reported norms under the no-fill constraint. Directionality alone is not the obstacle; sparse target reporting plus restricted cache coverage is. This is **inability to test**, not evidence that the expected pattern failed. No complete-population BAS sanity pass is asserted.

### Separate reported-association-only diagnostic

The new `tools/audit_bas_qualitative.py` implements A as an explicitly labeled BAS-specific conditional diagnostic, without altering `BASSpace` or the primary Week 8 CSVs. For each source row: require an exact raw own-lure pair; collect every exact raw pair to the 54 other lures; require at least one; average all those recorded FSG values; subtract that mean from the own FSG. No random sample, new seed, reverse score, lexical substitution, zero fill, outcome column, or strength-dependent selection is used. Truly recorded zero FSG would be retained as a record; absence is different.

| Eligible N | Own mean | Own median | Recorded-other mean | Recorded-other median | Mean difference | Own > other | Ties | Own < other |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 183 | 0.184044 | 0.115000 | 0.058218 | 0.027000 | 0.125826 | 128 (69.9454%) | 5 | 50 |

The other median is the median of per-row reported-other means. All 825 source rows, eligibility/missing statuses, all recorded comparison values, and raw file/line references are retained in [bas_raw/rows.csv](../data/qc/qualitative/bas_raw/rows.csv). [bas_raw/summary.json](../data/qc/qualitative/bas_raw/summary.json) records coverage, all source hashes, and this separately named conditional summary. Filter `conditional_eligible=True` and `difference<=0` for all 55 ties/reversals. The five largest negative differences, selected by difference then existing list/position order, are:

| Study word → own lure | Own FSG | Reported-other mean | Difference | Recorded competitor evidence |
| --- | ---: | ---: | ---: | --- |
| ink → black | .020 | .695 | −.675 | ink → pen .695 |
| gas → stove | .026 | .378 | −.352 | gas → car .378 |
| woman → beautiful | .016 | .341 | −.325 | woman → girl .087; woman → man .595 |
| fast → swift | .016 | .311 | −.295 | fast → car .024; fast → slow .598 |
| sour → bitter | .115 | .405 | −.290 | sour → sweet .405 |

These are confirmed directional observations, not implementation failures. Their exact values and source lines are retained; no psychological cause is asserted. Disposition for all 55 nonpositive rows: observed competing association strengths, retained without repair; causal explanation unresolved. Positive aggregate direction on this selected subset is consistent with the expectation but **does not rescue the primary Eligible N = 0 or establish the full roadmap criterion**.

A further objectively definable BAS-specific check would compare each explicitly reported own association with **all other explicitly reported outgoing targets for the same cue**, excluding every known own lure for that cue, and report within-cue ranks as well as means. This would assess preferential response strength among documented associations, not unrelated-word similarity. It avoids manually chosen comparison pairs but still conditions on reporting and a recorded own association; it is proposed, not substituted or run here. The recorded-other-lure diagnostic already supplies a reproducible narrower check without expanding the vocabulary or changing the representation.

Reproduce after restoring/providing the same eight checksum-matching files (raw files remain outside Git):

```bash
.venv/bin/python -m tools.audit_bas_qualitative --raw-usf-dir /tmp/week8-bas-usf
```

This command writes only `data/qc/qualitative/bas_raw/rows.csv` and `summary.json`. The temporary source path is session-local; `--raw-usf-dir` may instead point to the original ignored source directory when the verified files are available there. No network fetch occurs inside the analysis tool.

## LSA

Frozen TASA cosine yields 821 eligible rows and 4 excluded occurrences: United States in Army and Citizen, Air Force in Army, and New York in City. Own mean/median 0.232067/0.175732 exceeds other-lure mean/median 0.009154/0.007665; 734/821 (89.4032%) exceed their panel mean. Mean difference is 0.222913. All 55 list mean differences are positive, but the Man list has only 7/15 positive rows and a negative median difference. The 87 nonpositive rows are fully enumerated below.

`mouse → man` is the minimum own cosine (−0.176451), while `mouse → lion = 0.602705`; the latter association is visible in this representation, without establishing why the former is negative. `bag → carpet` (−0.132313) and `ready → rough` (−0.121727) are the next most negative margins. Negative cosines are allowed, not invalid scores. The maxima `jazz → music = 0.935876` and `liquor → whiskey = 0.930511` are finite and below 1. No scoring defect was demonstrated. Disposition: **passes the aggregate qualitative check with retained row/list anomalies and coverage limitations**; their specific causes remain unresolved unless separately supported below.

## Static embeddings

Frozen GloVe cosine yields 821 eligible rows and the same four missing multiword occurrences. Own mean/median 0.353663/0.350429 exceeds other-lure mean/median 0.106503/0.110163; 781/821 (95.1279%) are positive, with mean difference 0.247160. All list mean differences are positive. Forty rows violate the expected direction; Cup has the weakest mean margin, while Lamp has only 10/15 positive rows.

The largest negative margins are `boy → whistle`, `on → lamp`, and `hurt → needle`. The competing `boy → girl = 0.827289` supports the observed relative ranking, not a claim about a participant's interpretation. `range → stove = 0.008712` contrasts with `range → mountain = 0.371673` and `range → high = 0.398761`, consistent with a plausible sense mixture in one fixed token vector. `shout → command = −0.022326` is the minimum and remains unexplained; `feelers → spider = −0.007487` is also negative. The maximum `garbage → trash = 0.878699` is within the cosine range. Disposition: **passes the aggregate qualitative check with retained anomalies and coverage limitations**; no vector or lookup policy changed.

## Contextual embeddings

Primary frozen bare DistilBERT represents all 825 rows. Own mean/median 0.685391/0.687098 exceeds other-lure mean/median 0.596884/0.602885; 728/825 (88.2424%) are positive, with mean margin 0.088507. These cosine levels are specific to this representation and should not be compared directly with BAS strengths or LSA values as calibrated scales.

There are 97 nonpositive rows. **Cup is the only list with a negative mean margin**: own 0.552448, unrelated 0.606856, difference −0.054408, with only 4/15 positive rows. Eleven failures include mug, saucer, measuring, coaster, lid, handle, straw, goblet, soup, stein, and plastic. Health and Mutton are the next weakest lists. `vigor → health` has the most negative row margin; its competing `vigor → cabbage = 0.749241` is retained as surprising, without a psychological explanation.

The existing coverage file confirms that vigor, straw, lid, cup, and mug each use one target token with no extraction failure: subword fragmentation alone cannot explain these anomalies. Saucer uses two target tokens and goblet three. The minimum own score, `sauerkraut → cabbage = 0.365867`, comes from four target tokens, but its panel mean is also low (0.353891), so it still has a positive margin. Pooling is a plausible representation sensitivity, not a demonstrated cause. Maximum `garbage → trash = 0.915767` is finite and in range.

As a diagnostic using the already cached, prespecified carrier variant, the same procedure gives overall own mean 0.706357 versus unrelated 0.599198, with 752/825 positive rows (91.1515%). Cup has own mean 0.699003 versus unrelated 0.612558, difference 0.086445, and 15/15 positive rows. This confirms sensitivity to the documented encoding context, **not** the cause of the bare anomaly and not permission to replace bare with carrier. No template was searched or optimized. The primary result remains **partially passes with a documented list-level reversal**, requiring further representation investigation before treating geometry as uniformly adequate.

### Weakest lists by mean difference

The three smallest list mean margins per primary vector space are selected deterministically, with alphabetical list tie-breaking; all other lists remain in the machine-readable output.

| space | list | eligible | own_mean | unrelated_mean | difference_mean | proportion_expected | nonpositive |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lsa | Man | 15 | 0.050439 | 0.009039 | 0.041400 | 0.466667 | 8 |
| lsa | Needle | 15 | 0.065477 | 0.008452 | 0.057025 | 0.666667 | 5 |
| lsa | Citizen | 14 | 0.079723 | 0.005531 | 0.074191 | 0.928571 | 1 |
| glove | Cup | 15 | 0.141660 | 0.092687 | 0.048973 | 0.800000 | 3 |
| glove | Whistle | 15 | 0.234317 | 0.134935 | 0.099382 | 0.866667 | 2 |
| glove | Lamp | 15 | 0.250786 | 0.147050 | 0.103736 | 0.666667 | 5 |
| transformer | Cup | 15 | 0.552448 | 0.606856 | -0.054408 | 0.266667 | 11 |
| transformer | Health | 15 | 0.617084 | 0.605991 | 0.011093 | 0.666667 | 5 |
| transformer | Mutton | 15 | 0.623618 | 0.599308 | 0.024310 | 0.533333 | 7 |

## Phonological similarity

The existing ten probes are reused exactly: `random.Random(20260907).sample` without replacement from the 775 scoreable words in case-folded alphabetical order. Neighbors are the top three other words from that vocabulary, ordered by descending frozen token similarity then case-folded spelling. The existing [neighbor report](../data/qc/phonological_neighbors.md) is unchanged. Stored alternative pronunciations are not substituted and stress-free primary phones remain unchanged.

For an explicit meaning-association baseline, use every source-list lure for each studied probe; if a probe is itself a lure, also use its list's studied words, excluding itself. All ten sampled probes here are studied words. These are source-list associates, not independent semantic gold labels. The table below compares each neighbor against the strongest available source associate. No associates are missing for these probes. All 30 neighbors strictly exceed that baseline (10/10 probes). Because nearest neighbors maximize the same score, this numerical result alone is not an independent validation; inspection of the actual phones supplies the sound-related interpretation. It does not show that every possible semantic associate ranks below every rhyme.

Globally, missing pronunciations remain Air Force, New York, United States, and springy (five studied-row occurrences). They are excluded from the pre-existing scoreable probe universe and are not assessed as successful neighbors.

### feline — `F IY L AY N`

Source associates: lion; strongest = lion (0.400).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| feelers | F IY L ER Z | 0.600000 | phonologically similar: initial F IY L |
| fly | F L AY | 0.600000 | phonologically similar: F L AY subsequence |
| line | L AY N | 0.600000 | rhyme/near-rhyme: final L AY N |

### do — `D UW`

Source associates: command; strongest = command (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| day | D EY | 0.500000 | phonologically similar: vowel substitution |
| dough | D OW | 0.500000 | phonologically similar: vowel substitution |
| shoe | SH UW | 0.500000 | rhyme: UW ending |

### milk — `M IH L K`

Source associates: bread; strongest = bread (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| Bic | B IH K | 0.500000 | phonologically similar: IH and K |
| chilly | CH IH L IY | 0.500000 | phonologically similar: IH L |
| delay | D IH L EY | 0.500000 | phonologically similar: IH L |

### emotion — `IH M OW SH AH N`

Source associates: anger; strongest = anger (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| cushion | K UH SH AH N | 0.500000 | near-rhyme: SH AH N ending |
| immigrant | IH M AH G R AH N T | 0.500000 | phonologically similar: shared IH M and AH N |
| injection | IH N JH EH K SH AH N | 0.500000 | phonologically similar/near-rhyme: IH and SH AH N |

### water — `W AO T ER`

Source associates: river; swift; strongest = river (0.250).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| daughter | D AO T ER | 0.750000 | rhyme: AO T ER ending |
| winter | W IH N T ER | 0.600000 | phonologically similar: W and T ER |
| author | AO TH ER | 0.500000 | phonologically similar/near-rhyme: AO and ER |

### sour — `S AW ER`

Source associates: bitter; sweet; strongest = bitter (0.250).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| tower | T AW ER | 0.666667 | rhyme: AW ER ending |
| flour | F L AW ER | 0.500000 | rhyme: AW ER ending |
| flower | F L AW ER | 0.500000 | rhyme: AW ER ending |

### frame — `F R EY M`

Source associates: window; strongest = window (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| flames | F L EY M Z | 0.600000 | near-rhyme: EY M plus plural Z |
| arm | AA R M | 0.500000 | phonologically similar: R M ending |
| crime | K R AY M | 0.500000 | near-rhyme: R and final M with vowel change |

### obey — `OW B EY`

Source associates: command; strongest = command (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| subway | S AH B W EY | 0.400000 | near-rhyme: final EY; shared B |
| bee | B IY | 0.333333 | phonologically similar: B plus vowel substitution |
| boy | B OY | 0.333333 | phonologically similar: B plus vowel substitution |

### fur — `F ER`

Source associates: mutton; soft; strongest = soft (0.250).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| fire | F AY ER | 0.666667 | near-homophone under stored forms: one inserted AY |
| furry | F ER IY | 0.666667 | phonologically similar AND semantic/morphological: added IY |
| father | F AA DH ER | 0.500000 | phonologically similar: F and ER |

### refuse — `R AH F Y UW Z`

Source associates: trash; strongest = trash (0.000).

| neighbor | neighbor_phonemes | similarity | interpretation |
| --- | --- | --- | --- |
| perfume | P ER F Y UW M | 0.500000 | phonologically similar: F Y UW |
| rough | R AH F | 0.500000 | phonologically similar: R AH F prefix |
| cocoon | K AH K UW N | 0.333333 | phonologically similar: AH and UW; weak match |

`fur → furry` is a semantic/morphological associate as well as a one-token insertion: its high score is expected, not semantic leakage or an error. Short probes such as do and obey have broad ties and weak absolute matches; alphabetical tie resolution can make their displayed top three look arbitrary. Milk's Bic/chilly/delay neighbors share tokens without being exact rhymes. Refuse has three stored pronunciations; its selected `R AH F Y UW Z` is not switched to another sense-specific variant because it occurs in Trash. That is a plausible pronunciation/sense sensitivity, not a confirmed data error. No neighbor is classified as primarily semantic without demonstrable phone overlap; no claim of perfect rhyme coverage is made.

Disposition: **passes the qualitative sound-geometry check**, with short-word, tie, pronunciation, and morphology qualifications retained. Existing [pronunciation QC](../data/qc/phoneme_coverage.md) also retains the unresolved Chicago reference mismatch and alternate-pronunciation differences for Africa, cabbage, cottage, and village; this task does not reopen or silently repair them.

## Cross-space examples

Candidate set: unique directed original study-word/own-lure pairs plus all 30 fixed-probe/neighbor pairs. Require availability in LSA, GloVe, bare DistilBERT, and phonology (850 candidates); BAS availability is displayed but not required. For each of these four spaces, compute ascending average-tie percentile ranks over this candidate set. Contrast = mean of the three semantic percentile ranks minus the phonological percentile rank. Select three largest and three smallest contrasts, tie-breaking by source word then comparison word. No outcome or manual example substitution enters this rule. Percentile ranking is for illustrative selection only and does not redefine any space.

| word | comparison_word | bas | lsa | glove | transformer | phonological | contrast |
| --- | --- | --- | --- | --- | --- | --- | --- |
| low | high | 0.777000 | 0.720034 | 0.711487 | 0.855139 | 0.000000 | 0.673725 |
| warm | cold | 0.364000 | 0.789103 | 0.613860 | 0.852249 | 0.000000 | 0.664314 |
| fast | slow | 0.598000 | 0.630959 | 0.658428 | 0.854816 | 0.000000 | 0.657255 |
| sour | tower | NA | -0.118388 | -0.080275 | 0.545884 | 0.666667 | -0.972941 |
| feline | line | NA | -0.016496 | -0.083653 | 0.531075 | 0.600000 | -0.946275 |
| fur | fire | NA | -0.044851 | 0.006356 | 0.573806 | 0.666667 | -0.945490 |

The semantic-high examples are antonym pairs, illustrating related meanings rather than synonymy. The sound-high examples have weak relative semantic ranks even though bare transformer cosine can be positive. BAS `NA` for uncached sound pairs is not zero.

## Anomalies and disposition

Labels below distinguish evidence-backed properties from plausible causes. No confirmed implementation/data issue was found or fixed. All row violations, missing rows, and weak lists are retained in the output, including cases whose causes are unresolved.

| Space | Word/List | Observation | Investigation | Disposition |
|---|---|---|---|---|
| BAS | All 825 rows | No complete unrelated panel | Cache has 0–1/54; checksum-verified raw records have 0–4/54. Sparse reported records cannot support the full panel without filling missing values | coverage limitation; inability to test, not failure |
| BAS | 102 missing own rows | Includes proper nouns, inflections, multiwords | Existing cache marks unavailable cues; coverage report enumerates every occurrence. No stemming or guessed zero | coverage limitation |
| BAS | mad/Anger; 307 zeros | Cache zeros lack explicit raw records | Confirmed documentation/policy conflict with the prior Appendix A reporting-threshold audit. Raw recovery confirms absence; no zero observation inferred | unresolved policy issue; frozen cache unchanged, excluded from raw diagnostic |
| BAS | web/Spider, pane/Window | Own maxima .845, .833 | Expected property: valid directional strengths within [0,1] | expected representation behavior |
| LSA/GloVe | Army: United States, Air Force; Citizen: United States; City: New York | Four missing rows per space | Confirmed coverage limitation: frozen caches lack multiword tokens; no phrase composition | coverage limitation |
| LSA | mouse/Man; bag/Carpet; ready/Rough | Three worst margins | Scores −.176451/.022191, −.132313/.023565, −.121727/.016941 (own/panel). Negative cosine is allowed; competing mouse/lion .602705 is measured. Specific causes unresolved | unresolved but retained |
| LSA | Man, Needle, Citizen | Three weakest mean margins; Man 8/15 violations | Source mapping verified; all mean margins positive, Man median negative. No outcome explanation warranted | unresolved but retained |
| LSA | jazz/Music; liquor/Whiskey | Highest own cosines | Expected property: .935876 and .930511 are within cosine bounds | expected representation behavior |
| GloVe | boy/Whistle; on/Lamp; hurt/Needle | Three worst margins | Own/panel .062704/.208680, .057278/.193620, .011801/.138901; boy/girl .827289 provides a stronger measured competitor; other causes unresolved | unresolved but retained |
| GloVe | Cup, Whistle, Lamp | Three weakest mean margins | All positive; Lamp has five negative rows. Source mapping intact | unresolved but retained |
| GloVe/DistilBERT | range/Stove | Weak cooking-list score | Plausible representation issue: range also occurs in Mountain, with higher mountain cosine in both spaces. One token representation does not explicitly disambiguate uses | unresolved but retained |
| GloVe | shout/Command; feelers/Spider | Negative own cosines | Allowed cosine values −.022326, −.007487; specific reason unresolved | unresolved but retained |
| GloVe/DistilBERT | garbage/Trash | Maximum own scores .878699/.915767 | Expected property: finite high similarity, within bounds | expected representation behavior |
| DistilBERT | Cup | Only negative list mean; 11/15 violations | Plausible representation issue: no missing target vectors; one-token words also fail. Prespecified carrier gives positive margins for all 15, demonstrating context sensitivity without proving a cause | unresolved but retained; partial pass |
| DistilBERT | vigor/Health; straw/Cup; lid/Cup | Three worst margins | Own/panel .384028/.561038, .465264/.626133, .425188/.574581; all one target token, no extraction failures. Cabbage/needle competitors remain surprising | unresolved but retained |
| DistilBERT | Health, Mutton | Next weakest mean margins | Five and seven negative rows respectively; no missing coverage. Causes not established | unresolved but retained |
| DistilBERT | sauerkraut/Cabbage | Minimum own cosine .365867 | Plausible representation issue: four pooled target tokens; own remains above .353891 panel baseline. Pooling cause not proven | unresolved but retained |
| Multiple | John/Long; Jonathan/Swift; Gulliver/Swift; Bic/Pen | Proper-name/brand coverage and sense variation | BAS lacks all four. John/Long violates LSA and bare DistilBERT directions; Jonathan and Gulliver pass all three vectors, Bic passes too. Case normalization and single-token meanings are documented; no named-entity explanation inferred | coverage limitation for BAS; unresolved but retained elsewhere |
| Vector spaces | 19 identity comparisons; car/Swift | Other-list panels can contain the studied word itself | Expected property of the all-other-lures design; car/car cosine 1 stays in the mean. Other lists are not guaranteed semantically unrelated | expected representation behavior |
| Phonological | All missing forms | 4 vocabulary items, 5 studied rows | Existing missing-pronunciation policy; outside fixed scoreable probe universe | coverage limitation |
| Phonological | milk, do, obey, emotion | Broad ties or non-rhyming neighbors | Expected property: token overlap, length normalization, and alphabetical ties, not rhyme-specific weighting | expected representation behavior |
| Phonological | fur/furry | Semantic associate also ranks high | Expected property: F ER → F ER IY differs by one insertion | expected representation behavior |
| Phonological | refuse/Trash | Primary pronunciation may select another sense | Plausible representation issue: three stored variants; primary fixed by CMUdict ordering; no task-based variant selection | unresolved but retained |
| Phonological | Chicago; Africa/cabbage/cottage/village | Prior pronunciation-QC flags | Existing report: alternate variants address four flags; Chicago remains partly unresolved. Not new discoveries or fixes here | unresolved Chicago retained; other documented variants retained |
| Each vector space | Every remaining nonpositive row in inventory below | Own score no greater than panel mean | Unresolved: exact source mapping and frozen scores checked, but local artifacts do not establish a specific semantic/psychological cause | unresolved but retained |

### Complete nonpositive-row inventory

Each item is `word / own lure (position)`. Full own score, panel mean, difference, strongest other lure, and status are in [rows.csv](../data/qc/qualitative/rows.csv); this inventory includes every eligible row with difference ≤ 0. No cases were dropped after inspection.

**lsa: 87 rows.** captain / army (11); pilot / army (14); rice / bitter (5); grape / bitter (14); charred / black (4); night / black (5); grief / black (8); bird / butterfly (4); net / butterfly (7); color / butterfly (12); stomach / butterfly (14); jeep / car (7); walk / carpet (7); bag / carpet (8); wood / chair (9); me / citizen (9); village / city (9); order / command (1); performance / command (5); shout / command (9); attention / command (14); sharp / command (15); white / cottage (5); woods / cottage (11); ivy / cottage (12); straw / cup (9); lawyer / doctor (3); dentist / doctor (7); wave / flag (8); freedom / flag (14); pendant / flag (15); mouth / foot (15); kiwi / fruit (4); aunt / girl (13); wealth / health (4); strong / health (8); pain / health (14); government / justice (7); blind / justice (10); black / lamp (6); burn / lamp (14); pride / lion (15); John / long (4); road / long (9); underwear / long (11); uncle / man (3); mouse / man (5); male / man (6); father / man (7); strong / man (8); friend / man (9); person / man (11); muscle / man (13); fur / mutton (13); sharp / needle (5); haystack / needle (9); hurt / needle (11); cloth / needle (14); knitting / needle (15); leak / pen (4); felt / pen (6); Cross / pen (10); cap / pen (14); tide / river (6); run / river (9); brook / river (12); road / rough (3); ready / rough (7); ground / rough (14); galoshes / rubber (9); polo / shirt (8); turtle / slow (9); molasses / slow (15); stain / smoke (15); light / soft (2); small / spider (15); sure / swift (12); car / swift (14); debris / trash (14); sad / trouble (11); maker / trouble (14); wolf / whistle (13); shade / window (4); star / wish (7); ring / wish (9); wash / wish (10); get / wish (12).

**glove: 40 rows.** color / butterfly (12); stomach / butterfly (14); head / cabbage (1); food / cabbage (4); deep / carpet (13); me / citizen (9); do / command (6); tell / command (7); shout / command (9); harsh / command (13); sharp / command (15); white / cottage (5); woods / cottage (11); lid / cup (6); handle / cup (7); plastic / cup (14); airplane / high (13); post / lamp (5); black / lamp (6); read / lamp (11); on / lamp (12); stand / lamp (15); collar / mutton (7); hurt / needle (11); leak / pen (4); Cross / pen (10); red / pen (13); ready / rough (7); rose / smell (15); small / spider (15); range / stove (14); current / swift (5); water / swift (8); deer / swift (13); car / swift (14); bad / thief (7); evil / whiskey (13); dog / whistle (8); boy / whistle (11); ring / wish (9).

**transformer: 97 rows.** mean / anger (12); day / beautiful (14); cat / black (3); charred / black (4); funeral / black (6); grief / black (8); death / black (10); bottom / black (12); coal / black (13); head / cabbage (1); food / cabbage (4); green / cabbage (6); slaw / cabbage (11); red / carpet (4); walk / carpet (7); blue / carpet (10); chair / carpet (11); cushion / chair (10); rocking / chair (14); crowded / city (2); harsh / command (13); sharp / command (15); white / cottage (5); mug / cup (1); saucer / cup (2); measuring / cup (4); coaster / cup (5); lid / cup (6); handle / cup (7); straw / cup (9); goblet / cup (10); soup / cup (11); stein / cup (12); plastic / cup (14); raised / flag (9); pendant / flag (15); soccer / foot (6); basket / fruit (11); salad / fruit (13); doctor / health (6); strong / health (8); vigor / health (12); center / health (13); robust / health (15); noon / high (9); airplane / high (13); dive / high (14); blind / justice (10); subjects / king (11); read / lamp (11); stand / lamp (15); fellow / long (2); John / long (4); island / long (8); road / long (9); underwear / long (11); distance / long (12); line / long (13); rope / long (15); goat / mountain (10); collar / mutton (7); leg / mutton (8); eat / mutton (9); coat / mutton (11); stew / mutton (12); fur / mutton (13); steak / mutton (15); point / needle (6); thimble / needle (8); tide / river (6); barge / river (10); winding / river (15); road / rough (3); boards / rough (13); snail / slow (5); traffic / slow (8); turtle / slow (9); molasses / slow (15); rose / smell (15); ugly / spider (13); feelers / spider (14); small / spider (15); coal / stove (11); iron / stove (13); range / stove (14); tooth / sweet (7); soda / sweet (10); heart / sweet (12); current / swift (5); water / swift (8); car / swift (14); author / swift (15); money / thief (5); can / trash (3); school / trouble (7); evil / whiskey (13); train / whistle (2).

## Overall conclusion

- **BAS:** full-panel expectation remains untestable with both the limited cache and sparse explicit raw norms. The separate reported-association-only diagnostic is positive in 128/183 rows but is selection-conditioned, not a full-panel pass. The pre-existing implicit-zero policy conflict remains open.
- **LSA:** passes aggregate qualitative sanity check, with 87 row anomalies, weak Man geometry, and four missing occurrences retained.
- **Static GloVe:** passes aggregate qualitative sanity check, with 40 row anomalies and four missing occurrences retained.
- **Primary bare DistilBERT:** partially passes; overall expected direction, but Cup reverses at list level and 97 rows violate it. Carrier diagnostics do not replace the primary result.
- **Phonology:** passes qualitative sound-geometry inspection on all ten retained probes, with the qualifications above.

Thus the roadmap requirement is not fully established across all five spaces: BAS lacks complete explicitly recorded comparison panels, and the primary transformer Cup anomaly remains open. No space is declared a better false-memory predictor, and no outcome-based tuning or similarity changes were performed.

### Reproduction and artifacts

Run `.venv/bin/python -m tools.qualitative_space_checks` from the repository root. This writes only the following new QC tables under `data/qc/qualitative/`:

- `rows.csv`: all 3,300 semantic row records, including exclusions and violations; NA means unavailable, not zero.
- `summary.csv`: four primary semantic summaries; statistics are defined only on complete panels.
- `lists.csv`: all 220 space/list summaries, including unavailable BAS panels.
- `phonological.csv`: all 30 existing probe neighbors, phones, source-associate baseline and explicit missing counts.
- `contrasts.csv`: six deterministically ranked examples, with candidate count and contrast score.

The complete 54-lure panel can be reconstructed from frozen implementations and the documented rule; it is not redundantly stored in a large pair table. Existing phonological artifacts are reused unchanged.

Reproduce the carrier diagnostic without writing or substituting any cache:

```python
from similarity.transformer_embeddings import TransformerEmbeddingSpace
from tools.correlate_similarity_spaces import load_pairs, load_spaces
from tools.qualitative_space_checks import semantic_checks, summarize
spaces = load_spaces()
spaces['transformer'] = TransformerEmbeddingSpace('carrier')
rows = semantic_checks(load_pairs(), spaces)
carrier = rows[rows.space == 'transformer']
print(summarize(carrier, ['space']))
print(summarize(carrier[carrier['list'] == 'Cup'], ['space', 'list']))
```

Focused tests cover complete-panel eligibility, correct own/other lure mapping, directionality, missingness without imputation, outcome-column projection, invalid scores, byte-identical regeneration, frozen input hashes across execution, exact seeded probes, and original stress-free phone scoring. Existing phonological tests additionally verify token-level edit distance and the unchanged original QC report. Follow-up validation: `.venv/bin/python -m pytest -q` passed **194 tests**. Both `data/v1.0/SHA256SUMS` and `data/criterion/SHA256SUMS` verified all three files each. Complete Appendix A/B schema and cross-table validation, and both Chang and Stadler criterion validations, passed. The primary five Week 8 CSVs are byte-unchanged. Frozen scientific implementations and data remain unchanged, including the pre-existing BAS zero policy. New BAS tests verify directional FSG lookup, absent versus explicitly recorded zero, retention of ties, outcome-independent selection, occurrence versus unique-pair accounting, and rejection of incomplete or checksum-mismatched raw sources. Raw output was regenerated twice with byte-identical results. No commit or push was performed.
