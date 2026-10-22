"""Write final proposal review and separate blank scientific decisions."""
import json
from finalize_week6_pos_review import DEST,AMBIGUOUS


def read(name):return json.loads((DEST/name).read_text())


def preserve_human_notes(path):
    if path.exists():
        text=path.read_text()
        if '[x]' in text.lower() or any('notes:' in line and not line.endswith('notes: ______') for line in text.splitlines()):
            raise RuntimeError('Preserving human edits in '+str(path))


def main():
    rows=read('final_manifest_data.json')
    by_name={r['DRM list']:r for r in rows}
    sensitivity=read('long_frequency_sensitivity_NOT_ADOPTED.json')
    first=sensitivity[0]
    search=read('long_search_provenance.json')
    assert first['candidate']=='dumb' and first['zipf_gap']==1.27
    methods=[
        '# Final scientific decisions — POS-matched foil proposal, 2026-10-21',
        '', '**PROPOSED / NOT APPROVED / NOT FROZEN. 51 source rows; 50 assigned unique foils; Long unresolved.**',
        '', 'These are desk recommendations for Phoebe and Diya, not scientific approvals. The preceding 51-candidate sensitivity table is preserved unchanged. The current activation proposal withholds Long–okay and explicitly replaces Music–labor with Music–trust. No numerical threshold, source list or experimental call allocation is changed.',
        '', '## Recommended uniform policy',
        '', '| Decision | Recommendation | Development history | Approval state |',
        '|---|---|---|---|',
        '| Intended POS | Strict common intended-POS compatibility; no noun fallback for an adjective or other per-list override. Ambiguous source meanings need an explicit working reading. | POS refinement proposed 2026-10-21, after noun-only sensitivity; before Qwen outcomes in this workflow. | Pending Phoebe and Diya |',
        '| Length | Absolute difference ≤1 letter; lowercase ASCII vocabulary and documented word forms retained. | Existing Week 6 selection rule; not changed in this review. | Pending joint scientific confirmation |',
        '| Frequency | Uniform absolute wordfreq 3.1.1 English-large Zipf gap ≤1.00. | Earlier ±0.50 and ±0.80 analyses were sensitivity stages; uniform ±1.00 proposed on 2026-10-20. | Still proposed, not approved |',
        '| Maximum semantic similarity | GloVe 6B 300d maximum cosine ≤0.20 over lure + all 15 studied items. | Existing Week 6 rule; unchanged. | Pending joint scientific confirmation |',
        '| Mean semantic similarity | GloVe mean cosine ≤0.10 across the same 16 items; retain negative values. | Existing Week 6 rule; unchanged. | Pending joint scientific confirmation |',
        '| Protected vocabulary | Exclude original 55-list studied words and lures, normalized phrase components and documented variants, plus both existing explicit exclusion files. Require global uniqueness. | Existing Week 6 exclusions; preserved exactly. | Pending joint scientific confirmation |',
        '| Names and multiple uses | Exclude name-only, acronym-only, conversational-only and rare-sense rescues. A common ordinary content-POS sense can be considered despite other uses, but flags such as frank, visa, east and mixed noun/verb forms require consistent review. Explicit excluded tokens stay excluded. | Common mixed-use noun/verb forms already proposed; a broader uniform conversational/content-word clarification is newly proposed here, not applied to okay. | Pending joint decision; no literal exclusion removed |',
        '| Inflections | Prefer singular/base nouns (including ordinary mass nouns), base verbs and positive adjectives. Plurals, gerunds and unusual inflections are not automatically admitted; any exception requires an explicit uniform justification. | Noun/base-form refinement introduced 2026-10-21; adapted transparently to POS matching. | Pending joint decision; no exception adopted |',
        '| Shortenings | Consider established lexicalized words such as app, blog and ebook under ordinary target-POS use; exclude ad hoc abbreviation/contraction forms. Check spelling aliases separately. Do not reinstate a rejected pairing just because its word meets this policy. | Common-shortening allowance proposed 2026-10-20, still unresolved. Blog/ebook remain flagged; app is not used. | Pending joint decision |',
        '', 'Coarse POS matching does not equate count versus mass nouns, adjective gradability, attributive/predicative distribution, familiarity, valence or POS-specific frequency. Relational adjectives binary/global/dual/naval and the mostly predicative okay illustrate that limitation. These are limitations to decide, not additional silently imposed matching rules. Wordfreq aggregates ordinary and proper-name/POS uses; GloVe also mixes senses. Numerical passes cannot prove semantic unrelatedness.',
        '', '## Seven ambiguous lure interpretations',
        '', '| Lure | Previous working POS | Recommended POS | Confidence | Reason | Foil compatibility |',
        '|---|---|---|---|---|---|',
    ]
    for name,a in AMBIGUOUS.items():
        row=by_name[name]
        methods.append(f'| {name} | {a["previous"]} | {a["recommended"]} | {a["confidence"]} | {a["reason"]} | {row["Proposed foil"]}: established {a["recommended"]} use |')
    methods += [
        '', '**Wish noun → verb is an explicit proposed change**, not an inferred correction of source annotations or a silently adopted decision. Blog is an established noun and base verb, so no foil string or numerical score changes for Wish. The other six working interpretations are retained after contextual review. Recommended target counts become 39 nouns, 11 adjectives and one verb across all 51 source rows; the assigned 50 exclude Long. All seven need human confirmation; Smoke has a stronger noun preference, while Swift cannot honestly be called unambiguously adjective-only.',
        '', '## Long: exact blocker and smallest proposed change',
        '', 'The complete published list is: **'+by_name['Long']['All 15 studied words']+'**. Short/narrow/far and the hair/time/road/distance/line/rope cluster support an extent/duration adjective. John, island and underwear cue compounds; they do not make the desire verb long for a better interpretation.',
        '', 'A fresh scan read the canonical GloVe file, verified SHA-256, and searched every existing eligible 3–5-letter vocabulary token with Zipf ≥3. Under the current ±1.00 and semantic rules, exactly six survive: hey, okay, wow, app, click and dude. Only okay has an ordinary adjective entry. Click has the long-click gesture association; dude is synonymous with studied fellow; app is a noun shortening with a prior reviewer rejection; hey/wow do not supply an ordinary adjective control. These are genuine blockers, not an unsearched top-k remainder.',
        '', f'Search coverage: {search["vocabulary_eligible_before_embedding"]} existing length/lexical vocabulary tokens, {search["embedding_available"]} with GloVe vectors; {search["current_frequency_band_before_embedding"]} meet the current frequency band before semantic screening, and {search["current_frequency_band_with_embedding"]} of those have vectors. Missing current-band embeddings: {search["current_frequency_band_missing_embedding"]}. The blocker is the adjective/lexical survivor set, not a claimed pass for unavailable vectors.',
        '', 'Okay has a natural satisfactory adjective use and no clear direct length/extent relationship to the lure or studied items was identified. It passes length 0, Zipf gap 0.75, max cosine 0.16821382190969103 and mean 0.043020447449515706. However, its salient standalone conversational/affirmative use conflicts with the earlier avoid-conversational-foils preference. Recognition-word context does not establish how Qwen would interpret it, and no response has been collected to decide that. Thus it is **potentially defensible under a newly clarified uniform policy, not suitable for automatic activation under the current strict preference**.',
        '', 'Deterministic maximum matching was run on a generous all-list dictionary-POS graph with okay withheld. It covers 50 lists; Long has an empty neighbor set. A single empty neighbor set proves that no global reassignment within this vocabulary and these rules can create 51 acceptable assignments. The matching is an upper-bound diagnostic, not a new scientific assignment of its other candidates.',
        '', 'The smallest recommended methodological change is an explicit **uniform lexical clarification**: allow a word with a common established ordinary target-POS sense despite additional conversational/name/grammatical uses, with individual semantic and pragmatic review; continue excluding conversational-only tokens, name-only tokens and rare-sense rescues, and keep all literal exclusion lists. This could permit consideration of adjective okay while leaving every numerical threshold unchanged. It also consistently addresses frank, visa, east and ordinary noun/verb forms. This clarification itself needs Phoebe and Diya approval; okay still needs its own pairing decision. If they reject it, keep Long unresolved rather than force a noun or alter the source list.',
        '', 'Frequency-only sensitivity is separate and **NOT ADOPTED**. The next dictionary adjective after okay first appears at Zipf gap **1.27: dumb**, max 0.13820694995144572, mean 0.05227823147746031. That is the minimum dictionary-adjective frequency expansion within this existing vocabulary under all other numerical limits, not a minimum scientifically acceptable foil: dumb has insulting/dated senses and a possible dumb-fellow association. Other later adjectives can also have lexical/semantic problems. We do not recommend widening the frequency rule just to admit that token; any such uniform change would require a new all-list comparison and joint approval.',
        '', '## Changes, recommendations and readiness',
        '', 'The original 20 flagged pairings receive **9 ACCEPT, 1 REJECT, 10 NEEDS JOINT DECISION**. Music–labor is the rejected pairing: documented work/labor songs connect labor to music, sing and rhythm. Its new Music–trust replacement passes all current rules (length gap 0, Zipf gap 0.39, max 0.18561312646189607, mean 0.08258474287517724) and has no identified salient musical meaning/phrase in the complete list. Recommend ACCEPT for that replacement; no other list currently uses trust. This is a new desk judgment, not an approval or proof that no musical work ever uses Trust as a title.',
        '', 'Window–salary and King–fuel receive independent ACCEPT recommendations after their entire lists and common senses were reexamined. Salary is a natural compensation noun without a salient architectural relationship; fuel is a common mass noun without the cool/King-of-Cool ambiguity. Generic household income or a royal economy using energy are not treated as distinctive source-list associations. The old skill/skills discrepancy remains explicit: skill fails maximum cosine, skills passes numerically but is plural, and salary is the latest proposal. Original PDF decisions remain attached to their exact original words.',
        '', 'The final 51-row file has **40 ACCEPT, 0 retained REJECT pairings, 11 NEEDS JOINT DECISION rows**. Ten assigned pairings still need specific scientific decisions; Long is the eleventh decision row and remains unassigned. The rejected Music–labor is preserved in the separate original-20 review and replaced, while rejected-for-current-policy Long–okay is recorded as history, not a finalized candidate. All 50 assigned words are unique, numerically valid and compatible with the recommended working POS. There is no complete strict-policy 51-foil set and no automatic freeze.',
        '', 'Ready for joint scientific review, **not ready for blanket final approval, freezing or Week 7 outcomes**. Remaining decisions are the seven lure interpretations (especially the explicit Wish change and Swift mixed senses), Long lexical clarification and pairing, High–frank, Smell–logic, Stove–ebook and Trash–comic concerns, common-shortening/coarse-POS policies, all numerical-selection assumptions and every final foil assignment. Previous tokenizer technical evidence is preserved; the missing revised schedule and previously documented final-settings/runner dependencies remain outside this scientific review.',
        '', '## Separate scientific decisions',
    ]
    decisions=[
        'Strict intended-POS matching, including explicit handling of ambiguity; no per-list noun/POS fallback.',
        'The seven interpretations above, including Wish noun → verb and Swift adjective despite source proper-name cues.',
        'Unchanged ±1 length, uniform ±1.00 Zipf, max≤0.20, mean≤0.10, all 55-list exclusions and uniqueness.',
        'Uniform common-content-POS lexical clarification for words with other conversational/name readings; no literal excluded token is automatically restored.',
        'Long–okay separately: consider only after the lexical decision; otherwise leave the row unresolved. No frequency sensitivity is adopted.',
        'Base forms, ordinary mass nouns, common mixed grammatical uses, and coarse POS versus gradability/syntactic-distribution limitations.',
        'Conventional shortenings and aliases including ebook/e-book and blog; old app rejection and tentative accept? are preserved.',
        'Music–trust replacement, independent Window–salary/King–fuel recommendations, and all ten still-flagged assigned pairings.',
        'Every final assignment: enter separate Phoebe/Diya decisions in the CSV; no automatic approval, freeze or outcome collection.',
    ]
    for i,d in enumerate(decisions,1):
        methods += [f'### Decision {i}', '',d,'','Phoebe: [ ] Approve; notes: ______','','Diya: [ ] Approve; notes: ______','']
    methods += ['Sources: [Smithsonian labor songs](https://folkways.si.edu/classic-labor-songs-from-folkways/american-folk-struggle-protest/music/album/smithsonian), [Smithsonian work songs](https://folkways.si.edu/work-songs-b/caribbean-world/music/track/smithsonian), [okay adjective and other uses](https://dictionary.cambridge.org/dictionary/english/ok), [trust noun](https://www.oxfordlearnersdictionaries.com/definition/english/trust_1), [wish noun/verb](https://dictionary.cambridge.org/dictionary/english/wish), [blog noun/verb](https://dictionary.cambridge.org/dictionary/english/blog). The recommendations and intended-POS judgments are contextual desk inferences, not conclusions prescribed by these sources.']
    target=DEST/'final_scientific_decisions.md'
    preserve_human_notes(target)
    target.write_text('\n'.join(methods)+'\n')

    human=[
        '# Final human review — 51 POS-matched source lists',
        '', '**All entries PROPOSED or UNRESOLVED. No formal approvals.**',
        '', 'The CSV is the editable approval record: separate Final Phoebe approval/notes and Final Diya approval/notes are blank. Original reviewer decisions remain verbatim and tied to the original PDF foil. Blank and accept? are not approval. The 28 previously unflagged pairings outside Window/King/Long retain earlier semantic desk advice; their source mappings, POS and numerical guards are rechecked, not claimed as a new independent semantic audit.',
        '', 'Changed since the prior POS package: **Music labor → trust** after rejection for the work/labor-song relationship; **Long okay → UNRESOLVED** under the strict lexical policy; **Wish working noun → working verb** as an explicit unapproved interpretation proposal, with blog unchanged. Window–salary and King–fuel were independently reexamined and receive ACCEPT advice.',
        '', '| List | Lure | Intended POS | Proposed foil | Length gap | Zipf gap | Max cosine | Mean cosine | Recommendation |',
        '|---|---|---|---|---:|---:|---:|---:|---|',
    ]
    for r in rows:
        human.append(f'| {r["DRM list"]} | {r["Critical lure"]} | {r["Recommended intended POS"]} | {r["Proposed foil"] or "UNRESOLVED"} | {r["Word-length difference"]} | {r["Zipf frequency difference"]} | {r["Maximum cosine"]} | {r["Mean cosine"]} | {r["Review recommendation"]} |')
    human += ['', '## Independent review of the original 20 flagged pairings', '', 'Each entry below uses all 15 studied words and the lure, ordinary senses, common phrases, grammatical form and full-precision numerical scores. Numerical PASS is separate from the semantic/POS recommendation.']
    for r in read('independent_flagged20_review.json'):
        human += ['',f'### {r["list"]} → {r["reviewed_foil"]}: {r["recommendation"]}', '',
                  'Studied words: '+r['studied_words'], '',
                  f'Lure: {r["critical_lure"]}; recommended POS: {r["intended_POS"]}; previous POS: {r["prior_intended_POS"]}.', '',
                  f'Numerical PASS: length gap {r["length_gap"]}; Zipf gap {r["zipf_gap"]}; max {r["max_cosine"]}; mean {r["mean_cosine"]}.', '',r['reason']]
    human += ['', '## Additional independent checks and replacement', '']
    for name in ['Window','King','Music']:
        r=by_name[name]
        human += [f'### {name} → {r["Proposed foil"]}: {r["Review recommendation"]}', '',
                  'Studied words: '+r['All 15 studied words'], '',r['Lexical/semantic concerns and rationale'], '',
                  f'Length gap {r["Word-length difference"]}; Zipf gap {r["Zipf frequency difference"]}; max {r["Maximum cosine"]}; mean {r["Mean cosine"]}.', '']
    human += ['## Long: what a joint decision can and cannot do', '',
              'No current strict-policy foil is assigned. The old conditional okay scores remain in long_current_rules.json and the scientific decisions document. Maximum matching leaves Long uncovered; no reassignment can change its empty eligible adjective neighborhood. Approving the proposed uniform common-content-POS clarification could permit a separate okay pairing decision. Rejecting that clarification leaves Long unresolved; the frequency-only sensitivity is not an alternative active manifest.', '',
              'The single-POS interpretations are still proposals, especially Wish and Swift. ACCEPT means recommend after desk review, not approval; NEEDS JOINT DECISION means a specific interpretation/lexical concern remains; REJECT describes the superseded Music–labor or inactive okay under the current strict policy, not an automatically adopted replacement.', '',
              'Focused validation and reproducibility evidence: focused_tests.txt, reproducibility.json and preservation_baseline.json. Numerical screening cannot prove absence of every indirect association, and final generated-document/complete-prompt contamination must be checked after scientific decisions. No Qwen outcome was collected.']
    (DEST/'final_human_review.md').write_text('\n'.join(human)+'\n')


if __name__=='__main__':main()
