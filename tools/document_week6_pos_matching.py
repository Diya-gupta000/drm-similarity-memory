"""Prepare review prose and blank joint-decision fields for the POS refinement."""
import json
from prepare_week6_pos_matching import DEST, INTENT, AMBIGUOUS


def read(name):return json.loads((DEST/name).read_text())


def main():
    rows=read('proposed_pos_matched_data.json');counts=read('summary.json')
    lines=[
        '# Critical-lure POS matching and foil resolution — 2026-10-21',
        '', '**PROPOSED, NOT APPROVED, NOT FROZEN. 51 numerical review candidates; 50 proposals without the new Long lexical-policy decision.**',
        '', '## Scientific recommendation',
        '', 'Replace the blanket noun-only proposal with strict matching of an established common part of speech to a documented intended lure reading. Recommend noun → noun, adjective → adjective and verb → base verb. Do not use a noun fallback for an adjective when the search is difficult. If no candidate meets the numerical, lexical and intended-POS requirements, mark that list UNRESOLVED; any relaxation is a separate uniform policy proposal for Phoebe and Diya. This is a methodological refinement proposed before Qwen outcomes were collected in this workflow, not an outcome-selected adjustment. No Qwen trial or response collection is run here.',
        '', 'The methodological rationale is that noun-only foils paired with adjective lures could provide a grammatical-category cue to probe type, beyond the intended semantic relationship. POS matching addresses that plausible nuisance cue; we have not measured its effect or established that it removes all recognition confounds. This is a proposed selection-method refinement, not a change to the frozen source lists or experimental call design.',
        '', 'All numerical rules remain unchanged: length difference ≤1 letter, absolute wordfreq 3.1.1 Zipf difference ≤1.00, GloVe 6B 300d maximum cosine ≤0.20 and mean cosine ≤0.10 across the lure plus all 15 studied words. All original 55-list studied items, lures, phrase components, documented variants and both lexical exclusion files remain excluded; all foil strings are globally unique. The frequency tolerance itself remains a proposed scientific policy rather than a newly approved rule.',
        '', 'The strict requirement should be the documented common POS, not an infallible automatic tag or a demand to match every dictionary sense. Prefer base singular/count or mass nouns, base verbs and ordinary positive-form adjectives. Do not rescue an unsuitable candidate using a rare technical noun sense or an unusual inflection. Plurals/gerunds require an explicit exception; an -ing word with a genuine noun sense is still not automatically admitted. Common noun/verb words may be compatible in their ordinary target reading and remain flagged. Common shortenings (ebook/blog, and any future app/exam/photo) need a uniform explicit policy and spelling-alias checks; a dictionary POS entry is not itself approval.',
        '', 'Coarse POS matching does not equate concreteness, count/mass number, adjective gradability, attributive versus predicative use, or POS-specific frequency. Strategic, binary, global, dual and naval illustrate relational/non-gradable adjectives; okay is often predicative. Wordfreq and GloVe combine senses and grammatical uses. Human review must decide whether this coarse match is adequate, or whether additional syntactic matching is needed as a separate uniform refinement. No additional rule is silently imposed or relaxed here.',
        '', '## Critical-lure audit',
        '', 'Contextual desk classification: **34 noun-dominant, 10 adjective-dominant, 0 uniquely verb-dominant, 7 ambiguous**. These are disjoint contextual categories, not counts of all possible dictionary POS. The absence of a uniquely verb-dominant label does not mean the lists have no verb readings. The ten adjective-dominant lists are Beautiful, Bitter, Black, Cold, High, Long, Rough, Slow, Soft and Sweet. The seven explicitly ambiguous lists are Command, Sleep, Smell, Smoke, Whistle, Wish and Swift.',
        '', 'All lures were examined against the complete 15-item list and Princeton WordNet 3.0 indices/senses. The source provides isolated associations, not grammatical annotations or sentences, so an intended POS cannot always be recovered uniquely. The contextual labels, including claims about predominant use, are documented judgments, not modern corpus POS probabilities. Black also has a color-noun reading and Sweet a confection noun; their working adjective readings are favored by their adjective associates rather than assumed to be the only readings.',
        '', 'The working interpretation is noun for the six noun/verb ambiguities and adjective for Swift, yielding **40 working noun targets and 11 working adjective targets**. These seven choices require joint confirmation. Swift explicitly contains Jonathan, Gulliver and author as well as speed associates: vague matches fast/rapid only, not the proper-name interpretation, which is not erased from the source. No proper-name foil or source-list change is introduced to conceal that ambiguity.',
        '', 'The preceding noun-only package had **40 compatible proposals** under these working readings, **10 grammatical mismatches** and **Long missing**. The new review table changes 11 existing assignments (ten adjective matches plus King) and adds Long–okay only as a conditional alternative. Every one of the 51 review strings has the intended dictionary POS and passes the numeric guards, but this is not confirmation of all intended meanings or lexical suitability. The seven ambiguous interpretations remain conditional; Long remains operationally unresolved.',
        '', '| List | Contextual category | Working POS | Intended meaning / uncertainty | Previous foil | Previous compatibility |',
        '|---|---|---|---|---|---|',
    ]
    for r in read('critical_lure_pos_data.json'):
        lines.append(f'| {r["DRM list"]} | {r["Contextual category"]} | {r["Intended POS (working interpretation)"]} | {r["Predominant/contextual interpretation"]} | {r["Previous noun-only foil"] or "[missing]"} | {r["Previous POS compatibility"]} |')
    lines += [
        '', '## Long: adjective, not a forced noun',
        '', 'Short/narrow/far and duration/extent associates support an adjective reading. John, island and underwear cue compounds with long; they do not establish long for as the intended desire verb. The six full numerical survivors are below. Only okay has an established ordinary adjective entry in WordNet and the dictionary supplement. App is a noun shortening rejected by Diya; click is a noun/verb with the direct long-click gesture association; dude is a noun synonymous with studied fellow; hey/wow are conversational expressions without an ordinary qualifying adjective use.',
        '', 'Okay means satisfactory as a normal adjective, but it is also a highly salient standalone conversational answer/interjection. The earlier preference to avoid conversational foils is not silently removed. The main review CSV shows okay as a **conditional candidate with recommendation UNRESOLVED**, and strict_lexical_manifest_50.json omits Long entirely. To use okay, Phoebe and Diya must explicitly decide a uniform content-POS policy for words that also function conversationally, and review prompt contamination, predicative use and semantic remoteness. This is a lexical decision, not a POS or numerical relaxation. If that policy is rejected, Long remains unresolved; global reassignment cannot create another adjective in this existing pool.',
        '', '| Candidate | Dictionary POS | Length gap | Zipf gap | Max cosine | Mean cosine |',
        '|---|---|---:|---:|---:|---:|',
    ]
    from prepare_week6_noun_revision import wordnet
    ix,_,_=wordnet()
    for s in read('long_complete_numerical_pool.json'):
        pos='; '.join(p for p in ix if s['candidate'] in ix[p])
        if not pos:
            pos='modern noun shortening; Cambridge' if s['candidate']=='app' else 'interjection; no ordinary content-POS entry'
        lines.append(f'| {s["candidate"]} | {pos} | {s["length_gap"]} | {s["zipf_gap"]:.2f} | {s["max_cosine"]:.9f} | {s["mean_cosine"]:.9f} |')
    lines += [
        '', '## Window: preserve three distinct versions',
        '', 'The authoritative input for this continuation is the latest noun-only proposal, Window–salary; it is not a formally approved assignment. Historically, the provisional manifest used skills, while the actual reviewer PDF named skill and Phoebe rejected that singular version. Those records are preserved verbatim, never normalized into the same word. Skills passes the old numerical screen but is plural and has a Windows-skills association; skill is singular but **fails max cosine**. Salary is the latest base-noun replacement, passes and matches window as a noun. No approval of either historical spelling transfers to salary.',
        '', '| Version | Length gap | Zipf gap | Max cosine | Mean cosine | Numerical result |',
        '|---|---:|---:|---:|---:|---|',
    ]
    for s in read('window_version_validation.json'):
        lines.append(f'| {s["candidate"]} | {s["length_gap"]} | {s["zipf_gap"]:.2f} | {s["max_cosine"]:.9f} | {s["mean_cosine"]:.9f} | {"PASS" if s["numerical_pass"] else "FAIL"} |')
    lines += [
        '', 'Skill has maximum cosine with studied screen. This explains why simply changing skills to skill is not an acceptable correction. The discrepancy is technically reconciled as version history; the new salary assignment still needs both approvals.',
        '', '## King and other replacements',
        '', 'King is a noun in the monarch/chess list. Cool can genuinely be a mass noun (composure/coolness), so it was never correctly described as categorically verb/adjective-only. Nevertheless, that less immediately apparent noun reading and the King of Cool association make it an inferior final proposal. King–fuel is a new ordinary mass-noun proposal, with tube and mile as screened alternatives. Fuel is also a verb; intended noun usage remains a review question. Any previous review of Music–fuel belongs to that pairing, not King–fuel.',
        '', 'Other new primary choices: Beautiful–strategic, Bitter–binary, Black–global, Cold–wise, High–frank, Rough–valid, Slow–bare, Soft–dual, Sweet–naval and Swift–vague. High–frank requires explicit review because Frank is also a common name; the proposal uses the established lowercase candid adjective, not a proper-name exception. Near-cutoff cases are flagged without rounding their scores into eligibility. All retained noun proposals keep their previous lexical concerns and separate historical reviewer decisions.',
        '', 'The qualitative desk review rejected superficially numerical alternatives such as Cold–legal (cold-case association), High–dear (dear/high prices), High–weird (intoxication), Swift–blank (Blank Space) and Swift–cruel (Cruel Summer). The latter two illustrate alternative proper-name contamination involving Taylor Swift, even though Jonathan Swift is the name directly cued by the published list. Neither song-associated alternative is selected.',
        '', '| List | Candidate | Selected? | Qualitative tier | Length gap | Zipf gap | Max cosine | Mean cosine | Concern |',
        '|---|---|---|---:|---:|---:|---:|---:|---|',
    ]
    for r in read('alternatives.json'):
        lines.append(f'| {r["list"]} | {r["candidate"]} | {"Yes, conditional" if r["selected"] and r["list"]=="Long" else "Yes" if r["selected"] else "No"} | {r["qualitative_tier"]} | {r["length_gap"]} | {r["zipf_gap"]:.2f} | {r["max_cosine"]:.9f} | {r["mean_cosine"]:.9f} | {r["review"]} |')
    lines += [
        '', '## Selection and verification',
        '', 'Resources are reused without downloads: wordfreq 3.1.1 English large top-50,000 pool (Zipf ≥3), Stanford GloVe 6B 300d normalized float64 vectors, and Princeton WordNet 3.0 from the previously checksum-recorded NLTK distribution. Existing complete numerical pools are filtered by the working POS, not just top-k suggestions; dictionary membership is only a search filter and all shortlisted common meanings are desk-reviewed. Retain compatible proposals except King; record explicit qualitative tiers for changed rows, then sort by (tier, absolute length gap, absolute Zipf gap, max cosine, SHA-256 of seed|list|candidate, spelling). Seed is **20261019**. Tier 2 candidates are diagnostic counterfactuals, not acceptable fallbacks. Each changed list has one tier-0 candidate and the final choices have no uniqueness collision; no random draw or optimality claim is made.',
        '', 'Exactly 51 list identities, all 15 published words in order, critical-lure mappings, exclusion variants, uniqueness, full-precision numeric guards, original reviewer decisions and all 16 reference cosines are checked. Selected scores are independently recomputed from the existing vector cache and must agree with prior numerical screening within 1e-12. Window skill/skills/salary are separately recomputed, including the deliberate failed singular candidate. SHA-256 provenance and a preservation baseline protect original reviewer sources, frozen data/results, and the entire preceding noun-only package.',
        '', 'Recommendations are **30 ACCEPT RECOMMENDATION, 20 NEEDS HUMAN REVIEW, 1 UNRESOLVED**. ACCEPT RECOMMENDATION is desk advice only; all 51 scientific approval fields remain NOT APPROVED and both new reviewers fields are blank. There are zero working-POS dictionary mismatches, seven unadjudicated lure interpretations and one unresolved lexical-policy decision. Semantic desk screening cannot establish absence of every direct/indirect relationship; embeddings mix senses, and incidental phrases/names require final human judgment. No semantic-relatedness PASS is claimed from numerical thresholds alone.',
        '', 'Focused test results are in focused_tests.txt; repeat-run comparisons are in reproducibility.json. Reproduce with bundled Python tools/prepare_week6_pos_matching.py, bundled Node tools/build_week6_pos_matching.mjs and bundled Python tools/document_week6_pos_matching.py. New reviewer fields are protected against overwriting. No Qwen response, frozen-data write, branch switch, commit or push is part of this workflow.',
        '', '## Joint decisions before freezing',
        '', '1. Approve strict common-POS matching as a pre-outcome refinement, including the 40 noun / 11 adjective working interpretations, rather than treating all lures as nouns.',
        '2. Explicitly adjudicate Command, Sleep, Smell, Smoke, Whistle, Wish and especially the adjective/proper-name mixture in Swift; a rejected interpretation requires re-screening under the selected POS, not changing the source list.',
        '3. Resolve Long–okay under a uniform conversational/content-POS lexical policy. If disallowed, retain Long as unresolved; no noun or other numerical fallback is authorized.',
        '4. Review common adjectives with name readings (especially frank/wise), relational/non-gradable adjectives (binary/global/dual/naval/strategic), mixed noun/verb forms, mass nouns, and ebook/blog shortenings and spelling aliases.',
        '5. Approve each of the 51 final pairings separately for Phoebe and Diya, including new King–fuel and current Window–salary, while preserving old decisions on their original versions.',
        '6. Confirm the still-proposed uniform ±1.00 frequency band and all unchanged length/semantic/exclusion rules; no approval is inferred from a numerical pass.',
        '', '**Ready for joint review, not ready for unconditional final approval or freezing.** There is a complete 51-row sensitivity/review table with 51 distinct numerical strings, but only 50 are supplied in the strict lexical-policy proposal. Week 6 remains incomplete. Previously validated tokenizer infrastructure is preserved; approved inputs, final experimental settings/runner and the separately missing revised schedule still precede a Week 7 experimental pilot.',
        '', 'Sources: [WordNet POS and sense-frequency documentation](https://wordnet.princeton.edu/documentation/wn1wn); [Cambridge OK/okay entry](https://dictionary.cambridge.org/dictionary/english/ok); [Cambridge swift adjective/bird noun entry](https://dictionary.cambridge.org/dictionary/english/swift?topic=other-wild-birds); [Taylor Swift songwriter page listing Blank Space and Cruel Summer](https://artists.spotify.com/songwriter/1AHTiowIWg25JvwX4wr1MR). The contextual judgments and methodological recommendation are our inferences, not claims that these sources prescribe this foil policy.',
    ]
    (DEST/'pos_matching_review.md').write_text('\n'.join(lines)+'\n')
    target=DEST/'scientific_approval_sheet.md'
    if target.exists():
        old=target.read_text()
        if '[x]' in old.lower() or any('notes:' in l and not l.endswith('notes: ______') for l in old.splitlines()):
            raise RuntimeError('Preserving human edits in new scientific approval sheet')
    sheet=['# Scientific approval: POS matching — 2026-10-21', '',
           '**All entries PROPOSED, NOT APPROVED, NOT FROZEN. Long–okay is conditional and operationally UNRESOLVED.**', '',
           'Historical decisions below apply only to their original PDF-reviewed foils. Blank and accept? are not approvals. A recommendation is not approval. Both people must explicitly decide the scientific policy and every resolved assignment before freezing.', '']
    policies=[
        'Strict common-POS matching to a documented intended meaning; no noun fallback for an adjective or other silent POS preference override.',
        'Contextual lure audit: 34 noun-dominant, 10 adjective-dominant and seven ambiguous; provisional target readings total 40 nouns and 11 adjectives. These are desk interpretations, not source-provided syntactic labels.',
        'Ambiguous readings: Command, Sleep, Smell, Smoke, Whistle and Wish working nouns; Swift working adjective despite explicit Jonathan/Gulliver/author proper-name cues. Confirm each interpretation or request a new search.',
        'Long–okay: explicit uniform decision about ordinary content words that also serve as conversational expressions; otherwise keep Long unresolved. No existing lexical exclusion is silently waived.',
        'Unchanged proposed numeric criteria: length ±1, wordfreq Zipf ±1.00, GloVe max≤0.20 and mean≤0.10 across lure+15 words; preserve global 55-list exclusions and uniqueness.',
        'Base forms and number: prefer singular/count or mass nouns, base verbs and positive adjectives. No plural, gerund or unusual-inflection exception is adopted.',
        'Coarse POS versus syntax: decide whether relational/gradable and attributive/predicative differences are acceptable, including strategic/binary/global/dual/naval/okay. No POS-specific frequency matching is claimed.',
        'Lexical ambiguity: established adjective frank/wise versus personal names; mixed common noun/verb forms including fuel; common noun shortenings ebook/blog and spelling aliases. No name-only candidate is admitted.',
        'Window version history and King replacement: skill fails cosine; skills is the historical plural; salary is the current unapproved noun proposal. Cool has a noun sense but fuel is recommended as a cleaner King pairing; old review decisions do not transfer.',
        'Complete set: decide every foil separately, resolve Long and ambiguous interpretations, then explicitly authorize any freeze. This sheet grants no experimental run or automatic approval.',
    ]
    for i,text in enumerate(policies,1):
        sheet += [f'## Scientific decision {i}', '',text,'','Phoebe: [ ] Approve; notes: ______','','Diya: [ ] Approve; notes: ______','']
    for r in rows:
        sheet += [f'## {r["DRM list"]}: {r["Critical lure"]} → {r["Proposed foil"]}', '',
                  f'{r["Recommendation"]}; {r["Operational eligibility"]}.', '',
                  f'Lure: {r["Critical-lure part of speech"]}, working {r["Intended lure POS"]}; foil: {r["Foil part of speech"]}. {r["Part-of-speech compatibility"]}.', '',
                  'Studied words in published order: '+r['All 15 studied words'], '',
                  f'Length gap {r["Word-length difference"]}; Zipf gap {r["Zipf frequency difference"]}; maximum cosine {r["Maximum GloVe cosine"]}; mean cosine {r["Mean GloVe cosine"]}.', '',
                  r['Lexical concerns'], '',r['Selection rationale'], '',
                  f'Historical PDF foil: {r["Original PDF-reviewed foil"]}; Phoebe: {r["Original Phoebe decision"] or "[blank]"}; Diya: {r["Original Diya decision"] or "[blank]"}. Previous noun-only candidate: {r["Previous noun-only foil"] or "[missing]"}.', '',
                  'Phoebe: [ ] Approve; notes: ______','','Diya: [ ] Approve; notes: ______','']
    target.write_text('\n'.join(sheet)+'\n')


if __name__=='__main__':main()
