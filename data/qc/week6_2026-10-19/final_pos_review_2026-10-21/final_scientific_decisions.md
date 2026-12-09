# Final scientific decisions — POS-matched foil proposal, 2026-10-21

**PROPOSED / NOT APPROVED / NOT FROZEN. 51 source rows; 50 assigned unique foils; Long unresolved.**

These are desk recommendations for Phoebe and Diya, not scientific approvals. The preceding 51-candidate sensitivity table is preserved unchanged. The current activation proposal withholds Long–okay and explicitly replaces Music–labor with Music–trust. No numerical threshold, source list or experimental call allocation is changed.

## Recommended uniform policy

| Decision | Recommendation | Development history | Approval state |
|---|---|---|---|
| Intended POS | Strict common intended-POS compatibility; no noun fallback for an adjective or other per-list override. Ambiguous source meanings need an explicit working reading. | POS refinement proposed 2026-10-21, after noun-only sensitivity; before Qwen outcomes in this workflow. | Pending Phoebe and Diya |
| Length | Absolute difference ≤1 letter; lowercase ASCII vocabulary and documented word forms retained. | Existing Week 6 selection rule; not changed in this review. | Pending joint scientific confirmation |
| Frequency | Uniform absolute wordfreq 3.1.1 English-large Zipf gap ≤1.00. | Earlier ±0.50 and ±0.80 analyses were sensitivity stages; uniform ±1.00 proposed on 2026-10-20. | Still proposed, not approved |
| Maximum semantic similarity | GloVe 6B 300d maximum cosine ≤0.20 over lure + all 15 studied items. | Existing Week 6 rule; unchanged. | Pending joint scientific confirmation |
| Mean semantic similarity | GloVe mean cosine ≤0.10 across the same 16 items; retain negative values. | Existing Week 6 rule; unchanged. | Pending joint scientific confirmation |
| Protected vocabulary | Exclude original 55-list studied words and lures, normalized phrase components and documented variants, plus both existing explicit exclusion files. Require global uniqueness. | Existing Week 6 exclusions; preserved exactly. | Pending joint scientific confirmation |
| Names and multiple uses | Exclude name-only, acronym-only, conversational-only and rare-sense rescues. A common ordinary content-POS sense can be considered despite other uses, but flags such as frank, visa, east and mixed noun/verb forms require consistent review. Explicit excluded tokens stay excluded. | Common mixed-use noun/verb forms already proposed; a broader uniform conversational/content-word clarification is newly proposed here, not applied to okay. | Pending joint decision; no literal exclusion removed |
| Inflections | Prefer singular/base nouns (including ordinary mass nouns), base verbs and positive adjectives. Plurals, gerunds and unusual inflections are not automatically admitted; any exception requires an explicit uniform justification. | Noun/base-form refinement introduced 2026-10-21; adapted transparently to POS matching. | Pending joint decision; no exception adopted |
| Shortenings | Consider established lexicalized words such as app, blog and ebook under ordinary target-POS use; exclude ad hoc abbreviation/contraction forms. Check spelling aliases separately. Do not reinstate a rejected pairing just because its word meets this policy. | Common-shortening allowance proposed 2026-10-20, still unresolved. Blog/ebook remain flagged; app is not used. | Pending joint decision |

Coarse POS matching does not equate count versus mass nouns, adjective gradability, attributive/predicative distribution, familiarity, valence or POS-specific frequency. Relational adjectives binary/global/dual/naval and the mostly predicative okay illustrate that limitation. These are limitations to decide, not additional silently imposed matching rules. Wordfreq aggregates ordinary and proper-name/POS uses; GloVe also mixes senses. Numerical passes cannot prove semantic unrelatedness.

## Seven ambiguous lure interpretations

| Lure | Previous working POS | Recommended POS | Confidence | Reason | Foil compatibility |
|---|---|---|---|---|---|
| Command | noun | noun | MODERATE | Order is the leading associate and an object that one obeys; army/officer/general/soldier support an issued order. Do/tell/shout/halt also support the verb, so the source does not uniquely determine syntax. | protein: established noun use |
| Sleep | noun | noun | MODERATE | Bed, rest, blanket, slumber, nap and peace support the state/activity noun. Wake, snore and doze also support the verb; many associates themselves have both POS. Retain the state noun as a working interpretation, not a uniquely established intention. | mayor: established noun use |
| Smell | noun | noun | MODERATE | Aroma, whiff, scent, stench, fragrance and perfume support an odor/sensation noun. Sniff/breathe/hear/see also support sensory verbs; joint interpretation is still required. | logic: established noun use |
| Smoke | noun | noun | HIGH contextual preference; not exclusive | Cigarette, blaze, pollution, ashes, chimney, fire, tobacco, lungs and flames strongly support the airborne-substance noun. Puff/billows/stink/stain can also be verbs; that does not erase the concrete noun theme. | prize: established noun use |
| Whistle | noun | noun | MODERATE | Train, noise, tune, sound, song and call support a signal/sound/instrument noun, including train whistle and wolf whistle. Sing/blow/lips also support the action verb. The noun is defensible but not unambiguous. | terrace: established noun use |
| Wish | noun | verb | MODERATE; EXPLICIT PROPOSED CHANGE | Want, dream, desire, hope, think, get and for support the desire action and wish-for construction. Well/star/bone/ring/true retain noun/compound readings, including wishing well/wishbone and a wish coming true. Recommend the verb as a proposed refinement, not a correction of known source annotations; blog has an established base-verb use. | blog: established verb use |
| Swift | adj | adj | LOW for a single exclusive POS; mixed senses explicit | Fast/slow/rapid/quick plus river/current/stream/water/run favor the speed adjective. Jonathan/Gulliver/author explicitly cue the proper noun Jonathan Swift. Vague matches the speed reading only; do not remove or reclassify the name cues to claim full disambiguation. | vague: established adj use |

**Wish noun → verb is an explicit proposed change**, not an inferred correction of source annotations or a silently adopted decision. Blog is an established noun and base verb, so no foil string or numerical score changes for Wish. The other six working interpretations are retained after contextual review. Recommended target counts become 39 nouns, 11 adjectives and one verb across all 51 source rows; the assigned 50 exclude Long. All seven need human confirmation; Smoke has a stronger noun preference, while Swift cannot honestly be called unambiguously adjective-only.

## Long: exact blocker and smallest proposed change

The complete published list is: **short | fellow | narrow | John | time | far | hair | island | road | thin | underwear | distance | line | low | rope**. Short/narrow/far and the hair/time/road/distance/line/rope cluster support an extent/duration adjective. John, island and underwear cue compounds; they do not make the desire verb long for a better interpretation.

A fresh scan read the canonical GloVe file, verified SHA-256, and searched every existing eligible 3–5-letter vocabulary token with Zipf ≥3. Under the current ±1.00 and semantic rules, exactly six survive: hey, okay, wow, app, click and dude. Only okay has an ordinary adjective entry. Click has the long-click gesture association; dude is synonymous with studied fellow; app is a noun shortening with a prior reviewer rejection; hey/wow do not supply an ordinary adjective control. These are genuine blockers, not an unsearched top-k remainder.

Search coverage: 6831 existing length/lexical vocabulary tokens, 6815 with GloVe vectors; 566 meet the current frequency band before semantic screening, and 566 of those have vectors. Missing current-band embeddings: []. The blocker is the adjective/lexical survivor set, not a claimed pass for unavailable vectors.

Okay has a natural satisfactory adjective use and no clear direct length/extent relationship to the lure or studied items was identified. It passes length 0, Zipf gap 0.75, max cosine 0.16821382190969103 and mean 0.043020447449515706. However, its salient standalone conversational/affirmative use conflicts with the earlier avoid-conversational-foils preference. Recognition-word context does not establish how Qwen would interpret it, and no response has been collected to decide that. Thus it is **potentially defensible under a newly clarified uniform policy, not suitable for automatic activation under the current strict preference**.

Deterministic maximum matching was run on a generous all-list dictionary-POS graph with okay withheld. It covers 50 lists; Long has an empty neighbor set. A single empty neighbor set proves that no global reassignment within this vocabulary and these rules can create 51 acceptable assignments. The matching is an upper-bound diagnostic, not a new scientific assignment of its other candidates.

The smallest recommended methodological change is an explicit **uniform lexical clarification**: allow a word with a common established ordinary target-POS sense despite additional conversational/name/grammatical uses, with individual semantic and pragmatic review; continue excluding conversational-only tokens, name-only tokens and rare-sense rescues, and keep all literal exclusion lists. This could permit consideration of adjective okay while leaving every numerical threshold unchanged. It also consistently addresses frank, visa, east and ordinary noun/verb forms. This clarification itself needs Phoebe and Diya approval; okay still needs its own pairing decision. If they reject it, keep Long unresolved rather than force a noun or alter the source list.

Frequency-only sensitivity is separate and **NOT ADOPTED**. The next dictionary adjective after okay first appears at Zipf gap **1.27: dumb**, max 0.13820694995144572, mean 0.05227823147746031. That is the minimum dictionary-adjective frequency expansion within this existing vocabulary under all other numerical limits, not a minimum scientifically acceptable foil: dumb has insulting/dated senses and a possible dumb-fellow association. Other later adjectives can also have lexical/semantic problems. We do not recommend widening the frequency rule just to admit that token; any such uniform change would require a new all-list comparison and joint approval.

## Changes, recommendations and readiness

The original 20 flagged pairings receive **9 ACCEPT, 1 REJECT, 10 NEEDS JOINT DECISION**. Music–labor is the rejected pairing: documented work/labor songs connect labor to music, sing and rhythm. Its new Music–trust replacement passes all current rules (length gap 0, Zipf gap 0.39, max 0.18561312646189607, mean 0.08258474287517724) and has no identified salient musical meaning/phrase in the complete list. Recommend ACCEPT for that replacement; no other list currently uses trust. This is a new desk judgment, not an approval or proof that no musical work ever uses Trust as a title.

Window–salary and King–fuel receive independent ACCEPT recommendations after their entire lists and common senses were reexamined. Salary is a natural compensation noun without a salient architectural relationship; fuel is a common mass noun without the cool/King-of-Cool ambiguity. Generic household income or a royal economy using energy are not treated as distinctive source-list associations. The old skill/skills discrepancy remains explicit: skill fails maximum cosine, skills passes numerically but is plural, and salary is the latest proposal. Original PDF decisions remain attached to their exact original words.

The final 51-row file has **40 ACCEPT, 0 retained REJECT pairings, 11 NEEDS JOINT DECISION rows**. Ten assigned pairings still need specific scientific decisions; Long is the eleventh decision row and remains unassigned. The rejected Music–labor is preserved in the separate original-20 review and replaced, while rejected-for-current-policy Long–okay is recorded as history, not a finalized candidate. All 50 assigned words are unique, numerically valid and compatible with the recommended working POS. There is no complete strict-policy 51-foil set and no automatic freeze.

Ready for joint scientific review, **not ready for blanket final approval, freezing or Week 7 outcomes**. Remaining decisions are the seven lure interpretations (especially the explicit Wish change and Swift mixed senses), Long lexical clarification and pairing, High–frank, Smell–logic, Stove–ebook and Trash–comic concerns, common-shortening/coarse-POS policies, all numerical-selection assumptions and every final foil assignment. Previous tokenizer technical evidence is preserved; the missing revised schedule and previously documented final-settings/runner dependencies remain outside this scientific review.

## Separate scientific decisions
### Decision 1

Strict intended-POS matching, including explicit handling of ambiguity; no per-list noun/POS fallback.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 2

The seven interpretations above, including Wish noun → verb and Swift adjective despite source proper-name cues.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 3

Unchanged ±1 length, uniform ±1.00 Zipf, max≤0.20, mean≤0.10, all 55-list exclusions and uniqueness.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 4

Uniform common-content-POS lexical clarification for words with other conversational/name readings; no literal excluded token is automatically restored.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 5

Long–okay separately: consider only after the lexical decision; otherwise leave the row unresolved. No frequency sensitivity is adopted.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 6

Base forms, ordinary mass nouns, common mixed grammatical uses, and coarse POS versus gradability/syntactic-distribution limitations.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 7

Conventional shortenings and aliases including ebook/e-book and blog; old app rejection and tentative accept? are preserved.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 8

Music–trust replacement, independent Window–salary/King–fuel recommendations, and all ten still-flagged assigned pairings.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

### Decision 9

Every final assignment: enter separate Phoebe/Diya decisions in the CSV; no automatic approval, freeze or outcome collection.

Phoebe: [ ] Approve; notes: ______

Diya: [ ] Approve; notes: ______

Sources: [Smithsonian labor songs](https://folkways.si.edu/classic-labor-songs-from-folkways/american-folk-struggle-protest/music/album/smithsonian), [Smithsonian work songs](https://folkways.si.edu/work-songs-b/caribbean-world/music/track/smithsonian), [okay adjective and other uses](https://dictionary.cambridge.org/dictionary/english/ok), [trust noun](https://www.oxfordlearnersdictionaries.com/definition/english/trust_1), [wish noun/verb](https://dictionary.cambridge.org/dictionary/english/wish), [blog noun/verb](https://dictionary.cambridge.org/dictionary/english/blog). The recommendations and intended-POS judgments are contextual desk inferences, not conclusions prescribed by these sources.
