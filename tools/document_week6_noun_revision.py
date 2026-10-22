"""Write review narrative and a fresh, separate scientific approval document."""
import json
from pathlib import Path

from prepare_week6_noun_revision import DEST


def main():
    rows = json.loads((DEST/'noun_manifest_data.json').read_text())
    counts = json.loads((DEST/'summary.json').read_text())
    alternatives = json.loads((DEST/'replacement_alternatives.json').read_text())
    lines = [
        '# Noun-only foil revision — 2026-10-21',
        '', '**PROPOSED / NOT APPROVED / NOT FROZEN. 51 rows, 50 unique proposals, Long unresolved.**',
        '', 'The new noun-only instruction is applied to foils, never to critical lures. Earlier audit packages and human decisions remain intact. Numerical screening is unchanged: absolute length gap ≤1, absolute wordfreq 3.1.1 Zipf gap ≤1.00, maximum GloVe 6B 300d cosine ≤0.20 and mean ≤0.10 over the lure and all 15 studied items. Negative cosines remain negative. No numerical or lexical exclusion was relaxed.',
        '', '## Actual reviewer evidence',
        '', 'The supplied source CSV contains 51 rows but all final approval cells are blank. The two-page PDF contains the actual decisions, so only its Final Phoebe approval and Final Diya approval fields were extracted. Recommendation and Reason columns were ignored throughout; none of their advice or explanations was imported as a human decision. Content-stream order plus column origins separates decision text from overflowing Reason text; both pages were rendered and visually checked. Original files are unchanged and their SHA-256 checksums are recorded in provenance.json.',
        '', 'There are no pairs with two explicit accepts, hence no joint-acceptance/noun-policy conflicts. Phoebe accepted reply, app, cent and blog; her ebook entry is exactly accept? and remains tentative. Diya rejected app, creating a real disagreement; it cannot be retained as approved. Blanks remain blanks. PDF Window names skill, whereas the latest manifest and CSV name skills: preserve the PDF rejection on skill separately, flag the mismatch, and replace plural skills on grammatical grounds without claiming the decision was made on that plural candidate.',
        '', '## Counts and interpretation',
        '', f'- {counts["original_noun_eligible"]} original forms have an ordinary noun use under the documented rule, including base mass nouns and established common shortenings; eligibility is conditional on human lexical/semantic review.',
        f'- {counts["grammar_replacement"]} grammatical replacements: Bitter–meters, Carpet–cancel, Cottage–betting, Health–artists, High–funny, Lion–vary, Window–skills.',
        f'- {counts["reviewer_rejected_lists"]} lists have a rejection in the actual PDF: 15 exact latest pairings plus the Window singular/plural mismatch. Six of those lists also have grammatical failures; the union requires 17 replacements.',
        f'- {counts["replacements_found"]} numerically valid, ordinary-noun replacement proposals; {counts["retained"]} existing noun-eligible proposals retained for review; {counts["unresolved"]} unresolved list. These are desk-screened candidates, not proof of empirical unrelatedness.',
        '', '## Lexical classification and limitations',
        '', 'Princeton WordNet 3.0 supplies noun, verb, adjective and adverb indices, noun exceptions and sense glosses. The Princeton archive endpoints timed out; the NLTK project distribution of the same 3.0 database was acquired once (README version verified), with its URL and SHA-256 recorded. No new wordfreq/GloVe download was needed. WordNet can include proper names and rare senses, so noun-index membership alone was not accepted as sufficient. Primary/common-use classifications and shortlist suitability are explicit desk judgments, not measured modern POS probabilities. All original dictionary senses are preserved in wordnet_original_senses.json for checking.',
        '', 'Reply, shift and finish have common noun and verb readings; finish is nevertheless replaced because Diya rejected it. East is a common uncountable direction noun as well as adjective/adverb, so Girl–east remains a review proposal. Cool has established mass noun senses (composure and coolness), so it is not classified as verb/adjective-only, but King–cool has an indirect King of Cool nickname association and requires priority review or another replacement search. Cancel has a rare technical noun sense but is ordinarily a verb; vary is a verb; funny is ordinarily an adjective despite a rare joke noun; none is rescued using a rare dictionary sense. Betting is a gerund, and meters/artists/skills are plurals. Species is genuinely invariant singular/plural (a species), although reviewer rejection independently removes it. Axis and stylus are singular nouns, not plurals inferred from final s.',
        '', 'The latest proposal retains the lexicalized nouns ebook and blog under a still-proposed common-shortening policy. Neither is automatically approved; e-book spelling/alias handling and blog noun/verb ambiguity need decisions. No plural, gerund, verb-only or threshold exception is proposed. Some mass nouns and nouns with other common POS remain, so this is a noun-eligible set, not a set proven to elicit identical grammatical interpretations.',
        '', 'Dictionary supplements: [cancel](https://dictionary.cambridge.org/dictionary/english/cancel), [reply](https://dictionary.cambridge.org/dictionary/english/reply), [east](https://dictionary.cambridge.org/dictionary/english/east), [funny](https://dictionary.cambridge.org/dictionary/english/funny), [cool](https://dictionary.cambridge.org/us/dictionary/english/cool), [app](https://dictionary.cambridge.org/us/dictionary/english/app), [ebook](https://dictionary.cambridge.org/dictionary/english/ebook). WordNet documentation: https://wordnet.princeton.edu/documentation/wnpkgs7wn . Modern entries absent in WordNet (app/ebook) use the documented dictionary supplement, not an inference of ineligibility from their age.',
        '', '## Long: complete numerical pool, no silent relaxation',
        '', '| Numerical candidate | Length gap | Zipf gap | Max cosine | Mean cosine | Desk disposition |',
        '|---|---:|---:|---:|---:|---|',
    ]
    long_notes = {
        'app':'Common noun shortening, but Diya explicitly rejected it; not reselected.',
        'click':'Common noun/verb, but long click is an established UI gesture; reject semantic association.',
        'dude':'Common informal person noun, but synonymous with studied fellow; conversational address is an additional concern.',
        'okay':'Ordinarily conversational interjection/adjective; nominal approval use does not meet ordinary content-noun preference.',
        'hey':'Conversational interjection; no ordinary content-noun use.',
        'wow':'Ordinarily interjection; rare success/person noun use is insufficient for this noun rule.',
    }
    for s in json.loads((DEST/'long_all_numerical_candidates.json').read_text()):
        lines.append(f'| {s["candidate"]} | {s["length_gap"]} | {s["zipf_gap"]:.2f} | {s["max_cosine"]:.8f} | {s["mean_cosine"]:.8f} | {long_notes[s["candidate"]]} |')
    lines += ['', 'These are all six survivors in the existing full ±1.00 numerical pool, not just a top-k search. Reassigning other lists cannot produce an acceptable Long candidate once all six are withheld; uniqueness is not its blocker. No missing value is replaced by a threshold violation or recycled rejected foil.',
              '', '## Replacement proposals and alternatives',
              '', 'Preferences are curated desk judgments recorded in SHORTLISTS/PREFERRED in the preparation script. They favor clear noun readings and avoid salient associations; they do not claim to numerically optimize semantic distance. The selected preferred noun for each replacement is unique and does not displace any retained foil. Alternatives can collide with another list and are not simultaneous assignments. Numerical candidates are from the existing all-list ±1.00 pool; seed 20261019 and SHA-256 tie keys are recorded, while explicit preference order makes the present selection deterministic without a random draw. DO NOT PREFER alternatives are diagnostic rejected/questionable options, not recommendations.',
              '', '| List | Candidate | Selected? | Length gap | Zipf gap | Max cosine | Mean cosine | Lexical/semantic assessment |',
              '|---|---|---|---:|---:|---:|---:|---|']
    for a in alternatives:
        lines.append(f'| {a["list"]} | {a["candidate"]} | {"Yes" if a["selected"] else "No"} | {a["length_gap"]} | {a["zipf_gap"]:.2f} | {a["max_cosine"]:.8f} | {a["mean_cosine"]:.8f} | {a["concern"]} |')
    lines += [
        '', '## Validation and reproducibility',
        '', 'Preparation recomputes all 16 reference cosines for every selected foil from the existing normalized float64 GloVe cache and requires agreement with prior screening to 1e-12. It checks length/frequency/semantic guards, dictionary noun entries (or documented modern supplements), global uniqueness, all original 55-list protected words and their documented variants, and both lexical exclusion files. Exactly 51 source rows/critical lures and published studied-word lists are matched. Full precision scores are supplied in CSV and selected_screening.json; no rounding is used to turn a failure into a pass.',
        '', 'Run the bundled Python tools/prepare_week6_noun_revision.py, bundled Node tools/build_week6_noun_revision.mjs, then bundled Python tools/document_week6_noun_revision.py. The builder refuses to overwrite nonblank new reviewer fields. Focused tests and repeat-run hashes are recorded in focused_tests.txt and reproducibility.json. preservation_baseline.json guards all data/v1.0 and results files, original reviewer PDF/CSV, and the prior manifest/approval sheet. No Qwen responses, Git history changes or frozen-input writes occur.',
        '', 'Semantic unrelatedness is a desk-review assessment, not an automated PASS claim: embeddings average senses and can miss synonyms, phrases, brands, prompts and indirect links. Wordfreq Zipf values aggregate grammatical uses and are not noun-specific frequencies. Priority remaining reviews include King–cool, Girl–east, Bread–reply, Trash–comic, Foot–visa, High–agent, Music–labor, Mutton–suffix and ebook/blog, plus every replacement and all 51 final pairings. The contamination validator must receive the eventually approved manifest; this task does not regenerate or approve experimental documents.',
        '', '## Decisions before freezing',
        '', 'Phoebe and Diya must reconcile Long–app or choose a separately justified way forward without quietly changing the rules; resolve Window skill/skills provenance; review all 16 replacements and all retained noun readings/semantic concerns; and record separate new decisions on every assignment. Confirm the noun rule (including mass nouns and common noun/verb forms), lexical exclusions, common-shortening allowance, and still-proposed uniform ±1.00/±1/max≤0.20/mean≤0.10 policy. No original pairing has joint explicit approval in the supplied PDF. Scientific approval and freezing are separate human steps; this package does neither.',
        '', 'Week 6 is not complete and the Week 7 experimental pilot is not ready: Long is unresolved and all new decisions are blank. The prior actual-tokenizer technical validation is preserved, not rerun or invalidated. The separate revised schedule remains an outstanding dependency; the confirmed 51-list, 15-word/zero-word, 512/2048/4096, 10-version, 9,180-call protocol is unchanged.',
    ]
    (DEST/'noun_replacement_review.md').write_text('\n'.join(lines)+'\n')
    approval = DEST/'scientific_approval_sheet.md'
    if approval.exists():
        old = approval.read_text()
        if '[x]' in old.lower() or any('notes:' in line and not line.endswith('notes: ______') for line in old.splitlines()):
            raise RuntimeError('Preserving human edits in scientific approval sheet')
    sheet = ['# Scientific approval — noun-only revision, 2026-10-21', '',
             '**PROPOSED, NOT APPROVED, NOT FROZEN. Long unresolved.**', '',
             'Use the original PDF decisions as history only; the two new approval fields below are independent, blank decisions. A blank or tentative accept? is not approval. All 51 assignments require explicit Phoebe and Diya decisions before freezing. See noun_replacement_review.md and both CSVs for complete evidence.', '']
    policies = [
        'Noun policy: ordinary English nouns; prefer singular/base forms; common mass nouns and invariant singulars allowed; no rare noun-sense rescue, plural/gerund exception or verb/adjective/interjection-only foil.',
        'Mixed grammatical uses: established common noun/verb forms require review; decide whether the adjective-dominant common mass noun cool is acceptable, especially its King of Cool association.',
        'Uniform proposed Zipf tolerance ±1.00 using wordfreq 3.1.1 English large; no per-list relaxation.',
        'Length tolerance ±1 letter; GloVe 6B 300d maximum cosine ≤0.20 and mean ≤0.10 over lure plus 15 studied words; negative cosines retained.',
        'Lexical exclusions: all original 55 lists/lures, normalized variants, documented names/abbreviations/profanity/conversational and awkward forms; unique foils across all 51.',
        'Common-shortening policy: ebook/e-book and blog remain proposed; app is a noun but cannot be retained against Diya rejection without explicit adjudication. No new shortening/inflection exception is silently applied.',
        'Reviewer-source reconciliation: PDF has decisions, CSV has blank approval columns; Window PDF skill differs from latest skills; retain original decisions verbatim and resolve this mismatch.',
        'Long resolution: no proposed acceptable replacement among the six numerical survivors. Explicitly resolve the disagreement or separately approve a new scientific search policy before completing 51 foils.',
        'All 51 final assignments: review every new row; numerical passes are not semantic validation or human approval. Keep manifest unapproved until both people explicitly approve the complete resolved set.',
    ]
    for i, policy in enumerate(policies,1):
        sheet += [f'## Decision {i}', '', policy, '', 'Phoebe: [ ] Approve; notes: ______', '', 'Diya: [ ] Approve; notes: ______', '']
    for r in rows:
        p = r['Proposed foil'] or 'UNRESOLVED'
        sheet += [f'## {r["DRM list"]}: {r["Critical lure"]} → {p}', '',
                  f'Studied words (published order): {r["All 15 studied words"]}', '',
                  f'Original: {r["Original proposed foil"]}; PDF reviewed foil: {r["PDF reviewed foil"]}; original Phoebe: {r["Original Phoebe decision"] or "[blank]"}; original Diya: {r["Original Diya decision"] or "[blank]"}.', '',
                  f'{r["Candidate origin"]}. POS: {r["Proposed POS"] or "not assigned"}; number: {r["Proposed number"] or "not assigned"}.', '',
                  f'Length gap: {r["Word-length gap"]}; Zipf gap: {r["Zipf frequency gap"]}; max cosine: {r["Maximum GloVe cosine"]}; mean cosine: {r["Mean GloVe cosine"]}.', '',
                  r['Lexical/semantic concerns'], '', 'Phoebe: [ ] Approve; notes: ______', '', 'Diya: [ ] Approve; notes: ______', '']
    approval.write_text('\n'.join(sheet)+'\n')


if __name__ == '__main__':
    main()
