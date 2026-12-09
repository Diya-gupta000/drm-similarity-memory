# Noun-only foil revision — 2026-10-21

**PROPOSED / NOT APPROVED / NOT FROZEN. 51 rows, 50 unique proposals, Long unresolved.**

The new noun-only instruction is applied to foils, never to critical lures. Earlier audit packages and human decisions remain intact. Numerical screening is unchanged: absolute length gap ≤1, absolute wordfreq 3.1.1 Zipf gap ≤1.00, maximum GloVe 6B 300d cosine ≤0.20 and mean ≤0.10 over the lure and all 15 studied items. Negative cosines remain negative. No numerical or lexical exclusion was relaxed.

## Actual reviewer evidence

The supplied source CSV contains 51 rows but all final approval cells are blank. The two-page PDF contains the actual decisions, so only its Final Phoebe approval and Final Diya approval fields were extracted. Recommendation and Reason columns were ignored throughout; none of their advice or explanations was imported as a human decision. Content-stream order plus column origins separates decision text from overflowing Reason text; both pages were rendered and visually checked. Original files are unchanged and their SHA-256 checksums are recorded in provenance.json.

There are no pairs with two explicit accepts, hence no joint-acceptance/noun-policy conflicts. Phoebe accepted reply, app, cent and blog; her ebook entry is exactly accept? and remains tentative. Diya rejected app, creating a real disagreement; it cannot be retained as approved. Blanks remain blanks. PDF Window names skill, whereas the latest manifest and CSV name skills: preserve the PDF rejection on skill separately, flag the mismatch, and replace plural skills on grammatical grounds without claiming the decision was made on that plural candidate.

## Counts and interpretation

- 44 original forms have an ordinary noun use under the documented rule, including base mass nouns and established common shortenings; eligibility is conditional on human lexical/semantic review.
- 7 grammatical replacements: Bitter–meters, Carpet–cancel, Cottage–betting, Health–artists, High–funny, Lion–vary, Window–skills.
- 16 lists have a rejection in the actual PDF: 15 exact latest pairings plus the Window singular/plural mismatch. Six of those lists also have grammatical failures; the union requires 17 replacements.
- 16 numerically valid, ordinary-noun replacement proposals; 34 existing noun-eligible proposals retained for review; 1 unresolved list. These are desk-screened candidates, not proof of empirical unrelatedness.

## Lexical classification and limitations

Princeton WordNet 3.0 supplies noun, verb, adjective and adverb indices, noun exceptions and sense glosses. The Princeton archive endpoints timed out; the NLTK project distribution of the same 3.0 database was acquired once (README version verified), with its URL and SHA-256 recorded. No new wordfreq/GloVe download was needed. WordNet can include proper names and rare senses, so noun-index membership alone was not accepted as sufficient. Primary/common-use classifications and shortlist suitability are explicit desk judgments, not measured modern POS probabilities. All original dictionary senses are preserved in wordnet_original_senses.json for checking.

Reply, shift and finish have common noun and verb readings; finish is nevertheless replaced because Diya rejected it. East is a common uncountable direction noun as well as adjective/adverb, so Girl–east remains a review proposal. Cool has established mass noun senses (composure and coolness), so it is not classified as verb/adjective-only, but King–cool has an indirect King of Cool nickname association and requires priority review or another replacement search. Cancel has a rare technical noun sense but is ordinarily a verb; vary is a verb; funny is ordinarily an adjective despite a rare joke noun; none is rescued using a rare dictionary sense. Betting is a gerund, and meters/artists/skills are plurals. Species is genuinely invariant singular/plural (a species), although reviewer rejection independently removes it. Axis and stylus are singular nouns, not plurals inferred from final s.

The latest proposal retains the lexicalized nouns ebook and blog under a still-proposed common-shortening policy. Neither is automatically approved; e-book spelling/alias handling and blog noun/verb ambiguity need decisions. No plural, gerund, verb-only or threshold exception is proposed. Some mass nouns and nouns with other common POS remain, so this is a noun-eligible set, not a set proven to elicit identical grammatical interpretations.

Dictionary supplements: [cancel](https://dictionary.cambridge.org/dictionary/english/cancel), [reply](https://dictionary.cambridge.org/dictionary/english/reply), [east](https://dictionary.cambridge.org/dictionary/english/east), [funny](https://dictionary.cambridge.org/dictionary/english/funny), [cool](https://dictionary.cambridge.org/us/dictionary/english/cool), [app](https://dictionary.cambridge.org/us/dictionary/english/app), [ebook](https://dictionary.cambridge.org/dictionary/english/ebook). WordNet documentation: https://wordnet.princeton.edu/documentation/wnpkgs7wn . Modern entries absent in WordNet (app/ebook) use the documented dictionary supplement, not an inference of ineligibility from their age.

## Long: complete numerical pool, no silent relaxation

| Numerical candidate | Length gap | Zipf gap | Max cosine | Mean cosine | Desk disposition |
|---|---:|---:|---:|---:|---|
| okay | 0 | 0.75 | 0.16821382 | 0.04302045 | Ordinarily conversational interjection/adjective; nominal approval use does not meet ordinary content-noun preference. |
| dude | 0 | 1.00 | 0.18938375 | 0.02642580 | Common informal person noun, but synonymous with studied fellow; conversational address is an additional concern. |
| hey | 1 | 0.69 | 0.17963838 | 0.07753863 | Conversational interjection; no ordinary content-noun use. |
| wow | 1 | 0.85 | 0.13185182 | 0.03581175 | Ordinarily interjection; rare success/person noun use is insufficient for this noun rule. |
| app | 1 | 0.95 | 0.08377307 | 0.00161881 | Common noun shortening, but Diya explicitly rejected it; not reselected. |
| click | 1 | 0.99 | 0.14284464 | 0.04793074 | Common noun/verb, but long click is an established UI gesture; reject semantic association. |

These are all six survivors in the existing full ±1.00 numerical pool, not just a top-k search. Reassigning other lists cannot produce an acceptable Long candidate once all six are withheld; uniqueness is not its blocker. No missing value is replaced by a threshold violation or recycled rejected foil.

## Replacement proposals and alternatives

Preferences are curated desk judgments recorded in SHORTLISTS/PREFERRED in the preparation script. They favor clear noun readings and avoid salient associations; they do not claim to numerically optimize semantic distance. The selected preferred noun for each replacement is unique and does not displace any retained foil. Alternatives can collide with another list and are not simultaneous assignments. Numerical candidates are from the existing all-list ±1.00 pool; seed 20261019 and SHA-256 tie keys are recorded, while explicit preference order makes the present selection deterministic without a random draw. DO NOT PREFER alternatives are diagnostic rejected/questionable options, not recommendations.

| List | Candidate | Selected? | Length gap | Zipf gap | Max cosine | Mean cosine | Lexical/semantic assessment |
|---|---|---|---:|---:|---:|---:|---|
| Bitter | wallet | Yes | 0 | 0.06 | 0.09081735 | 0.02386500 | Ordinary singular money-container noun; no salient taste/list link. |
| Bitter | backup | No | 0 | 0.00 | 0.17729034 | -0.00256389 | Established compound noun, also adjective; context may read as computing. |
| Bitter | census | No | 0 | 0.02 | 0.06348367 | -0.00357955 | Ordinary population-count noun; reserved for Carpet in the proposal. |
| Carpet | census | Yes | 0 | 0.01 | 0.07676965 | 0.00136844 | Ordinary base noun; no salient link to rugs/floor/color/magic. |
| Carpet | gospel | No | 0 | 0.00 | 0.15933645 | 0.03228277 | Religion/music noun; weak religion-magic thematic link merits review. |
| Carpet | patent | No | 0 | 0.00 | 0.16882083 | 0.06606080 | Common noun/verb/adjective; inventions could include carpets; manual review. |
| Cold | plot | Yes | 0 | 0.44 | 0.11989927 | 0.02398446 | Common narrative/land/conspiracy noun and verb; no salient cold-list phrase found. |
| Cold | goal | No | 0 | 0.04 | 0.16170208 | 0.05627945 | Common noun; indirect ice-hockey goal association warrants review. |
| Cold | exam | No | 0 | 0.76 | 0.07431627 | -0.01512893 | Common lexicalized shortening; requires shortening-policy decision. |
| Cottage | admiral | Yes | 0 | 0.00 | 0.13814191 | 0.01940749 | Common naval-rank noun, also names/brands when capitalized; no salient list link. |
| Cottage | honesty | No | 0 | 0.01 | 0.09394267 | 0.00192698 | Established abstract mass noun; plant name honesty could weakly link vines/roses. |
| Cottage | lottery | No | 0 | 0.00 | 0.13968674 | 0.01395186 | Ordinary noun; houses are sometimes lottery prizes, weak indirect link. |
| Doctor | engine | Yes | 0 | 0.06 | 0.12854567 | 0.03123532 | Ordinary machinery noun; no salient clinical/list relationship identified. |
| Doctor | guitar | No | 0 | 0.42 | 0.14861375 | 0.01983858 | Common instrument noun; music therapy is a possible broad health link. |
| Doctor | hockey | No | 0 | 0.48 | 0.09753576 | 0.05105300 | Common sport noun; injuries/doctors give a broad indirect link. |
| Foot | visa | Yes | 0 | 0.74 | 0.11463055 | 0.03323602 | Common travel-permit noun; capitalized Visa brand and travel/walking link require review. |
| Foot | mode | No | 0 | 0.24 | 0.19959043 | 0.06844067 | Common manner/state noun; boot mode is an established computing phrase involving studied boot. DO NOT PREFER. |
| Health | chapter | Yes | 1 | 0.79 | 0.16737642 | 0.07161503 | Ordinary publication/organization noun; health-book chapters or organization chapters are generic connections, not a specific studied-item association. |
| Health | castle | No | 0 | 0.99 | 0.15078154 | 0.05291682 | Common building noun/verb; wealth and strong are studied, giving wealth/fortification associations. DO NOT PREFER. |
| Health | circuit | No | 1 | 0.97 | 0.13365718 | 0.04807334 | Common technical noun; circuit training connects health/vigor. DO NOT PREFER. |
| High | agent | Yes | 1 | 0.94 | 0.17596213 | 0.07074994 | Common occupation/substance noun; no salient height/list phrase identified; broad chemical/intoxication reading merits review. |
| High | adult | No | 1 | 0.95 | 0.18159469 | 0.09376220 | Common noun/adjective; tall adults and grown-up are indirect list links. |
| High | award | No | 1 | 0.87 | 0.17749730 | 0.07225678 | Common noun/verb; high award/elevated honors gives a weaker collocational link. |
| Justice | storage | Yes | 0 | 0.40 | 0.18418053 | 0.03502764 | Ordinary mass noun; generic administrative records link only, not a specific justice/list relation. |
| Justice | formula | No | 0 | 0.52 | 0.19157538 | 0.08462597 | Common noun; formulas for justice/fairness are possible abstract links. |
| Justice | stadium | No | 0 | 0.34 | 0.18923093 | 0.09204125 | Common location noun; studied courts can mean sports courts; indirect sports-venue link. |
| Lion | mall | Yes | 0 | 0.04 | 0.14474785 | 0.04223400 | Common shopping-location noun; no salient feline/circus/list link identified. |
| Lion | exam | No | 0 | 0.01 | 0.05160516 | -0.03466058 | Ordinary noun shortening; requires shortening-policy decision. |
| Lion | poem | No | 0 | 0.00 | 0.17815349 | 0.06906907 | Common noun; animal poems are generic, but indirect animal-literature link warrants review. |
| Music | labor | Yes | 0 | 0.75 | 0.13800010 | 0.04480402 | Established work/effort mass noun and verb (US spelling); work songs are a broad indirect connection, no salient synonym/phrase with this list identified. |
| Music | enemy | No | 0 | 0.82 | 0.18695932 | 0.07068532 | Ordinary noun, but Public Enemy is a familiar musical group; studied band makes this a potentially misleading association. DO NOT PREFER. |
| Music | chief | No | 0 | 0.41 | 0.19469901 | 0.07219958 | Common noun/adjective; chief conductor/leader is an indirect orchestra link. DO NOT PREFER. |
| Mutton | suffix | Yes | 0 | 0.04 | 0.09085141 | -0.01483659 | Ordinary linguistic unit noun, also verb; no salient food/sheep/list link found; familiarity varies. |
| Mutton | stanza | No | 0 | 0.00 | 0.06641676 | -0.01993459 | Common verse-unit noun; lamb/sheep nursery rhymes provide an indirect link. |
| Mutton | schism | No | 0 | 0.00 | 0.03619583 | -0.04581852 | Established noun; relatively abstract/unfamiliar, no salient food link. |
| Sleep | mayor | Yes | 0 | 0.43 | 0.17011544 | -0.02473783 | Ordinary public-office noun; no salient sleep/list link found. |
| Sleep | index | No | 0 | 0.48 | 0.14489121 | -0.01566620 | Common noun/verb; sleep index is a technical collocation. DO NOT PREFER. |
| Sleep | panel | No | 0 | 0.50 | 0.19186857 | -0.01005839 | Common noun/verb; no salient sleep association found; generic clinical panel possible. |
| Slow | hero | Yes | 0 | 0.17 | 0.16845235 | 0.04217508 | Common person noun; slow hero is generic narrative wording, not a strong conventional phrase. |
| Slow | vice | No | 0 | 0.14 | 0.14840977 | 0.02313138 | Common noun; sloth as a vice is an indirect lethargic/sluggish link. DO NOT PREFER. |
| Slow | soul | No | 0 | 0.04 | 0.16987996 | 0.04690754 | Common noun; slow soul music is an indirect familiar combination. DO NOT PREFER. |
| Smoke | prize | Yes | 0 | 0.08 | 0.13347288 | -0.00814990 | Common award noun/verb; no salient smoke/list relation found. |
| Smoke | chart | No | 0 | 0.20 | 0.06506560 | -0.00125908 | Common noun/verb; medical smoking/lung charts are a broad indirect link. |
| Smoke | grant | No | 0 | 0.00 | 0.14065712 | -0.03984413 | Common funding noun/verb; Grant is also a frequent name, but common noun use is established. |
| Window | salary | Yes | 0 | 0.44 | 0.13819253 | 0.02557477 | Common compensation noun; no salient architecture/Windows/list link found. |
| Window | profit | No | 0 | 0.10 | 0.19434903 | 0.05722352 | Common noun/verb; window of profit/opportunity is a broad figurative link. |
| Window | factor | No | 0 | 0.13 | 0.16388538 | 0.02988969 | Common noun/verb; window/screen factor can occur in technical contexts. |

## Validation and reproducibility

Preparation recomputes all 16 reference cosines for every selected foil from the existing normalized float64 GloVe cache and requires agreement with prior screening to 1e-12. It checks length/frequency/semantic guards, dictionary noun entries (or documented modern supplements), global uniqueness, all original 55-list protected words and their documented variants, and both lexical exclusion files. Exactly 51 source rows/critical lures and published studied-word lists are matched. Full precision scores are supplied in CSV and selected_screening.json; no rounding is used to turn a failure into a pass.

Run the bundled Python tools/prepare_week6_noun_revision.py, bundled Node tools/build_week6_noun_revision.mjs, then bundled Python tools/document_week6_noun_revision.py. The builder refuses to overwrite nonblank new reviewer fields. Focused tests and repeat-run hashes are recorded in focused_tests.txt and reproducibility.json. preservation_baseline.json guards all data/v1.0 and results files, original reviewer PDF/CSV, and the prior manifest/approval sheet. No Qwen responses, Git history changes or frozen-input writes occur.

Semantic unrelatedness is a desk-review assessment, not an automated PASS claim: embeddings average senses and can miss synonyms, phrases, brands, prompts and indirect links. Wordfreq Zipf values aggregate grammatical uses and are not noun-specific frequencies. Priority remaining reviews include King–cool, Girl–east, Bread–reply, Trash–comic, Foot–visa, High–agent, Music–labor, Mutton–suffix and ebook/blog, plus every replacement and all 51 final pairings. The contamination validator must receive the eventually approved manifest; this task does not regenerate or approve experimental documents.

## Decisions before freezing

Phoebe and Diya must reconcile Long–app or choose a separately justified way forward without quietly changing the rules; resolve Window skill/skills provenance; review all 16 replacements and all retained noun readings/semantic concerns; and record separate new decisions on every assignment. Confirm the noun rule (including mass nouns and common noun/verb forms), lexical exclusions, common-shortening allowance, and still-proposed uniform ±1.00/±1/max≤0.20/mean≤0.10 policy. No original pairing has joint explicit approval in the supplied PDF. Scientific approval and freezing are separate human steps; this package does neither.

Week 6 is not complete and the Week 7 experimental pilot is not ready: Long is unresolved and all new decisions are blank. The prior actual-tokenizer technical validation is preserved, not rerun or invalidated. The separate revised schedule remains an outstanding dependency; the confirmed 51-list, 15-word/zero-word, 512/2048/4096, 10-version, 9,180-call protocol is unchanged.
