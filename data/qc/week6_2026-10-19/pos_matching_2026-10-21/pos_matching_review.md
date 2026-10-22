# Critical-lure POS matching and foil resolution — 2026-10-21

**PROPOSED, NOT APPROVED, NOT FROZEN. 51 numerical review candidates; 50 proposals without the new Long lexical-policy decision.**

## Scientific recommendation

Replace the blanket noun-only proposal with strict matching of an established common part of speech to a documented intended lure reading. Recommend noun → noun, adjective → adjective and verb → base verb. Do not use a noun fallback for an adjective when the search is difficult. If no candidate meets the numerical, lexical and intended-POS requirements, mark that list UNRESOLVED; any relaxation is a separate uniform policy proposal for Phoebe and Diya. This is a methodological refinement proposed before Qwen outcomes were collected in this workflow, not an outcome-selected adjustment. No Qwen trial or response collection is run here.

The methodological rationale is that noun-only foils paired with adjective lures could provide a grammatical-category cue to probe type, beyond the intended semantic relationship. POS matching addresses that plausible nuisance cue; we have not measured its effect or established that it removes all recognition confounds. This is a proposed selection-method refinement, not a change to the frozen source lists or experimental call design.

All numerical rules remain unchanged: length difference ≤1 letter, absolute wordfreq 3.1.1 Zipf difference ≤1.00, GloVe 6B 300d maximum cosine ≤0.20 and mean cosine ≤0.10 across the lure plus all 15 studied words. All original 55-list studied items, lures, phrase components, documented variants and both lexical exclusion files remain excluded; all foil strings are globally unique. The frequency tolerance itself remains a proposed scientific policy rather than a newly approved rule.

The strict requirement should be the documented common POS, not an infallible automatic tag or a demand to match every dictionary sense. Prefer base singular/count or mass nouns, base verbs and ordinary positive-form adjectives. Do not rescue an unsuitable candidate using a rare technical noun sense or an unusual inflection. Plurals/gerunds require an explicit exception; an -ing word with a genuine noun sense is still not automatically admitted. Common noun/verb words may be compatible in their ordinary target reading and remain flagged. Common shortenings (ebook/blog, and any future app/exam/photo) need a uniform explicit policy and spelling-alias checks; a dictionary POS entry is not itself approval.

Coarse POS matching does not equate concreteness, count/mass number, adjective gradability, attributive versus predicative use, or POS-specific frequency. Strategic, binary, global, dual and naval illustrate relational/non-gradable adjectives; okay is often predicative. Wordfreq and GloVe combine senses and grammatical uses. Human review must decide whether this coarse match is adequate, or whether additional syntactic matching is needed as a separate uniform refinement. No additional rule is silently imposed or relaxed here.

## Critical-lure audit

Contextual desk classification: **34 noun-dominant, 10 adjective-dominant, 0 uniquely verb-dominant, 7 ambiguous**. These are disjoint contextual categories, not counts of all possible dictionary POS. The absence of a uniquely verb-dominant label does not mean the lists have no verb readings. The ten adjective-dominant lists are Beautiful, Bitter, Black, Cold, High, Long, Rough, Slow, Soft and Sweet. The seven explicitly ambiguous lists are Command, Sleep, Smell, Smoke, Whistle, Wish and Swift.

All lures were examined against the complete 15-item list and Princeton WordNet 3.0 indices/senses. The source provides isolated associations, not grammatical annotations or sentences, so an intended POS cannot always be recovered uniquely. The contextual labels, including claims about predominant use, are documented judgments, not modern corpus POS probabilities. Black also has a color-noun reading and Sweet a confection noun; their working adjective readings are favored by their adjective associates rather than assumed to be the only readings.

The working interpretation is noun for the six noun/verb ambiguities and adjective for Swift, yielding **40 working noun targets and 11 working adjective targets**. These seven choices require joint confirmation. Swift explicitly contains Jonathan, Gulliver and author as well as speed associates: vague matches fast/rapid only, not the proper-name interpretation, which is not erased from the source. No proper-name foil or source-list change is introduced to conceal that ambiguity.

The preceding noun-only package had **40 compatible proposals** under these working readings, **10 grammatical mismatches** and **Long missing**. The new review table changes 11 existing assignments (ten adjective matches plus King) and adds Long–okay only as a conditional alternative. Every one of the 51 review strings has the intended dictionary POS and passes the numeric guards, but this is not confirmation of all intended meanings or lexical suitability. The seven ambiguous interpretations remain conditional; Long remains operationally unresolved.

| List | Contextual category | Working POS | Intended meaning / uncertainty | Previous foil | Previous compatibility |
|---|---|---|---|---|---|
| Anger | NOUN | noun | emotion/state; rage, wrath and emotion favor the noun over the causative verb | pizza | COMPATIBLE |
| Beautiful | ADJECTIVE | adj | aesthetic quality; ugly, pretty, homely, lovely and gorgeous are adjective associates | insurance | MISMATCH |
| Bitter | ADJECTIVE | adj | taste/emotional quality; sour, sweet, angry and mad support adjective readings | wallet | MISMATCH |
| Black | ADJECTIVE | adj | color/dark quality; white, dark and charred favor an adjective; the color noun remains possible | trust | MISMATCH |
| Bread | NOUN | noun | food substance/loaf; flour, dough and crust, not the culinary verb to bread | reply | COMPATIBLE |
| Butterfly | NOUN | noun | insect; moth, cocoon and wing; stomach also cues the figurative noun | treasurer | COMPATIBLE |
| Cabbage | NOUN | noun | vegetable; lettuce, sauerkraut and slaw, not an unusual verb | quartet | COMPATIBLE |
| Car | NOUN | noun | vehicle; automobile, sedan, van and taxi | era | COMPATIBLE |
| Carpet | NOUN | noun | floor covering; rug, floor and wool, not the verb to carpet | census | COMPATIBLE |
| Chair | NOUN | noun | seat/furniture; stool, recliner and bench, not the meeting-chair verb | ocean | COMPATIBLE |
| Cold | ADJECTIVE | adj | temperature quality; hot, warm, frigid and chilly, not the illness noun | plot | MISMATCH |
| Command | AMBIGUOUS | noun | working reading: an order; order/officer/army coexist with obey/do/tell/shout, so noun versus verb is not uniquely recoverable | protein | COMPATIBLE conditional on intended reading |
| Cottage | NOUN | noun | dwelling; cabin, house and hut; cheese cues the same noun in a compound | admiral | COMPATIBLE |
| Cup | NOUN | noun | vessel; mug, saucer and goblet, not the hand-shaping verb | tax | COMPATIBLE |
| Doctor | NOUN | noun | medical professional; nurse, physician and surgeon, not the alteration verb | engine | COMPATIBLE |
| Flag | NOUN | noun | banner/emblem; stripes, pole and national, not the decline/mark verb | rent | COMPATIBLE |
| Foot | NOUN | noun | body part/measurement unit; toe, ankle, inch and yard, not paying a bill | visa | COMPATIBLE |
| Fruit | NOUN | noun | produce; apple, pear, berry and ripe, not the fruiting verb | shift | COMPATIBLE |
| Girl | NOUN | noun | person; boy, daughter and sister | east | COMPATIBLE |
| Health | NOUN | noun | condition/wellbeing; sickness, disease and vigor | chapter | COMPATIBLE |
| High | ADJECTIVE | adj | height/elevation; low, tall, above, sky and cliff, not intoxication or a high-point noun | agent | MISMATCH |
| Justice | NOUN | noun | fairness/legal concept; law, courts, jury and fair, not a proper-name interpretation | storage | COMPATIBLE |
| King | NOUN | noun | monarch/chess piece; queen, throne, crown and chess, not the uncommon crowning verb | cool | COMPATIBLE |
| Lamp | NOUN | noun | lighting object; bulb, shade and cord | axis | COMPATIBLE |
| Lion | NOUN | noun | animal; tiger, mane, cub and feline | mall | COMPATIBLE |
| Long | ADJECTIVE | adj | extent/duration; short, narrow, far, hair, road and distance; John/island/underwear cue compounds, not the desire verb long for | [missing] | UNRESOLVED |
| Man | NOUN | noun | person/adult male; husband, father, beard and person, not the staffing verb | cent | COMPATIBLE |
| Mountain | NOUN | noun | landform; hill, summit, peak and steep | database | COMPATIBLE |
| Music | NOUN | noun | musical sound/activity; melody, orchestra and rhythm | labor | COMPATIBLE |
| Mutton | NOUN | noun | meat; lamb, sheep, chops and stew | suffix | COMPATIBLE |
| Needle | NOUN | noun | sewing/medical object; thread, pin, syringe and thimble, not the teasing verb | sequel | COMPATIBLE |
| Pen | NOUN | noun | writing implement; pencil, quill and marker, not the writing/confining verb | ton | COMPATIBLE |
| River | NOUN | noun | watercourse; stream, creek and brook | album | COMPATIBLE |
| Rough | ADJECTIVE | adj | uneven/coarse quality; smooth, bumpy, jagged and coarse; riders also cues a nominalized phrase | forum | MISMATCH |
| Shirt | NOUN | noun | garment; blouse, sleeves, collar and cuffs | motor | COMPATIBLE |
| Sleep | AMBIGUOUS | noun | working reading: state/activity; bed/rest/slumber coexist with wake/snore/doze, so noun versus verb remains ambiguous | mayor | COMPATIBLE conditional on intended reading |
| Slow | ADJECTIVE | adj | speed/tempo quality; fast, lethargic, sluggish and quick, with possible verb/adverb senses | hero | MISMATCH |
| Smell | AMBIGUOUS | noun | working reading: odor/sensation; aroma/scent/stench coexist with sniff/breathe/hear/see, so verb perception is also salient | logic | COMPATIBLE conditional on intended reading |
| Smoke | AMBIGUOUS | noun | working reading: airborne substance; pollution/ashes/fire coexist with cigarette/pipe/puff, supporting both noun substance and verb activity | prize | COMPATIBLE conditional on intended reading |
| Soft | ADJECTIVE | adj | texture/intensity quality; hard, plush, fluffy and tender; loud also cues sound quality | mile | MISMATCH |
| Spider | NOUN | noun | animal; arachnid, web and tarantula | treaty | COMPATIBLE |
| Stove | NOUN | noun | heating/cooking appliance; oven, kitchen and furnace | ebook | COMPATIBLE |
| Sweet | ADJECTIVE | adj | taste/pleasant quality; sour, bitter, nice and good; candy can also cue a count noun sweet | coast | MISMATCH |
| Swift | AMBIGUOUS | adj | working reading: fast/rapid; Jonathan, Gulliver and author simultaneously cue the proper noun Jonathan Swift; bird noun is possible in the dictionary but not clearly supported by this list | clerk | MISMATCH |
| Thief | NOUN | noun | person; robber, crook, burglar and bandit | choir | COMPATIBLE |
| Trash | NOUN | noun | waste; garbage, rubbish, landfill and debris, not the destruction/criticism verb | comic | COMPATIBLE |
| Trouble | NOUN | noun | problem/difficulty; problem, difficulty, danger and sorrow, not the bothering verb | edition | COMPATIBLE |
| Whiskey | NOUN | noun | alcoholic drink; liquor, bourbon, scotch and rye | penguin | COMPATIBLE |
| Whistle | AMBIGUOUS | noun | working reading: sound/signal/instrument; train/noise/sound coexist with blow/sing/lips, supporting both noun and verb | terrace | COMPATIBLE conditional on intended reading |
| Window | NOUN | noun | opening/architectural object; pane, sill, sash and shutter | salary | COMPATIBLE |
| Wish | AMBIGUOUS | noun | working reading: desire; thought/star/bone/well coexist with want/hope/think/for, supporting both noun and verb | blog | COMPATIBLE conditional on intended reading |

## Long: adjective, not a forced noun

Short/narrow/far and duration/extent associates support an adjective reading. John, island and underwear cue compounds with long; they do not establish long for as the intended desire verb. The six full numerical survivors are below. Only okay has an established ordinary adjective entry in WordNet and the dictionary supplement. App is a noun shortening rejected by Diya; click is a noun/verb with the direct long-click gesture association; dude is a noun synonymous with studied fellow; hey/wow are conversational expressions without an ordinary qualifying adjective use.

Okay means satisfactory as a normal adjective, but it is also a highly salient standalone conversational answer/interjection. The earlier preference to avoid conversational foils is not silently removed. The main review CSV shows okay as a **conditional candidate with recommendation UNRESOLVED**, and strict_lexical_manifest_50.json omits Long entirely. To use okay, Phoebe and Diya must explicitly decide a uniform content-POS policy for words that also function conversationally, and review prompt contamination, predicative use and semantic remoteness. This is a lexical decision, not a POS or numerical relaxation. If that policy is rejected, Long remains unresolved; global reassignment cannot create another adjective in this existing pool.

| Candidate | Dictionary POS | Length gap | Zipf gap | Max cosine | Mean cosine |
|---|---|---:|---:|---:|---:|
| okay | noun; verb; adj; adv | 0 | 0.75 | 0.168213822 | 0.043020447 |
| dude | noun | 0 | 1.00 | 0.189383750 | 0.026425803 |
| hey | interjection; no ordinary content-POS entry | 1 | 0.69 | 0.179638382 | 0.077538630 |
| wow | noun; verb | 1 | 0.85 | 0.131851825 | 0.035811751 |
| app | modern noun shortening; Cambridge | 1 | 0.95 | 0.083773070 | 0.001618809 |
| click | noun; verb | 1 | 0.99 | 0.142844644 | 0.047930744 |

## Window: preserve three distinct versions

The authoritative input for this continuation is the latest noun-only proposal, Window–salary; it is not a formally approved assignment. Historically, the provisional manifest used skills, while the actual reviewer PDF named skill and Phoebe rejected that singular version. Those records are preserved verbatim, never normalized into the same word. Skills passes the old numerical screen but is plural and has a Windows-skills association; skill is singular but **fails max cosine**. Salary is the latest base-noun replacement, passes and matches window as a noun. No approval of either historical spelling transfers to salary.

| Version | Length gap | Zipf gap | Max cosine | Mean cosine | Numerical result |
|---|---:|---:|---:|---:|---|
| skill | 1 | 0.38 | 0.215358978 | 0.030082643 | FAIL |
| skills | 0 | 0.03 | 0.179557638 | 0.024458918 | PASS |
| salary | 0 | 0.44 | 0.138192528 | 0.025574769 | PASS |

Skill has maximum cosine with studied screen. This explains why simply changing skills to skill is not an acceptable correction. The discrepancy is technically reconciled as version history; the new salary assignment still needs both approvals.

## King and other replacements

King is a noun in the monarch/chess list. Cool can genuinely be a mass noun (composure/coolness), so it was never correctly described as categorically verb/adjective-only. Nevertheless, that less immediately apparent noun reading and the King of Cool association make it an inferior final proposal. King–fuel is a new ordinary mass-noun proposal, with tube and mile as screened alternatives. Fuel is also a verb; intended noun usage remains a review question. Any previous review of Music–fuel belongs to that pairing, not King–fuel.

Other new primary choices: Beautiful–strategic, Bitter–binary, Black–global, Cold–wise, High–frank, Rough–valid, Slow–bare, Soft–dual, Sweet–naval and Swift–vague. High–frank requires explicit review because Frank is also a common name; the proposal uses the established lowercase candid adjective, not a proper-name exception. Near-cutoff cases are flagged without rounding their scores into eligibility. All retained noun proposals keep their previous lexical concerns and separate historical reviewer decisions.

The qualitative desk review rejected superficially numerical alternatives such as Cold–legal (cold-case association), High–dear (dear/high prices), High–weird (intoxication), Swift–blank (Blank Space) and Swift–cruel (Cruel Summer). The latter two illustrate alternative proper-name contamination involving Taylor Swift, even though Jonathan Swift is the name directly cued by the published list. Neither song-associated alternative is selected.

| List | Candidate | Selected? | Qualitative tier | Length gap | Zipf gap | Max cosine | Mean cosine | Concern |
|---|---|---|---:|---:|---:|---:|---:|---|
| Beautiful | strategic | Yes | 0 | 0 | 0.79 | 0.169080626 | 0.040421108 | Ordinary adjective about planning; no salient aesthetic/list association identified. Relational rather than strongly gradable: coarse POS match only. |
| Beautiful | automatic | No | 1 | 0 | 0.86 | 0.151447928 | 0.073314242 | Established adjective; automatic camera modes provide a generic picture/scene link. |
| Beautiful | permanent | No | 1 | 0 | 0.65 | 0.184463355 | 0.057764482 | Established adjective; permanent makeup/hair treatment gives an indirect beauty/girls/woman link. |
| Bitter | binary | Yes | 0 | 0 | 0.26 | 0.133054456 | 0.028430860 | Established technical adjective; no salient taste/anger association found. Usually non-gradable, unlike bitter; review coarse POS and familiarity. |
| Bitter | mutual | No | 1 | 0 | 0.05 | 0.176900360 | 0.074139597 | Ordinary adjective; mutual anger/hatred is a possible emotional link to angry/mad. |
| Bitter | indoor | No | 1 | 0 | 0.12 | 0.157660739 | 0.043726807 | Ordinary adjective; indoor versus cold/outdoor environments is an indirect studied-cold link. |
| Black | global | Yes | 0 | 1 | 0.51 | 0.179806180 | 0.097386010 | Ordinary adjective; no direct color/darkness relation found. Mean cosine is close to 0.10; general global-coal/environment links remain possible. |
| Black | stable | No | 1 | 1 | 0.98 | 0.163780418 | 0.089301912 | Common adjective plus noun/verb; stable colors/inks is a weak indirect connection. |
| Black | honest | No | 1 | 1 | 0.73 | 0.158773191 | 0.065970843 | Common adjective; moral black/white versus honesty is an indirect sense relationship. |
| Cold | wise | Yes | 0 | 0 | 0.51 | 0.144412944 | 0.059144130 | Common adjective about judgment; no salient temperature/list association identified. Wise is also a surname, but the ordinary adjective use is well established. |
| Cold | dual | No | 1 | 0 | 0.74 | 0.152504579 | 0.025758356 | Established adjective; generic dual heating/cooling systems give a broad indirect link. |
| Cold | legal | No | 2 | 1 | 0.06 | 0.157617824 | 0.039621224 | DO NOT PREFER: cold case is an established legal-investigation association, despite intended temperature sense. |
| High | frank | Yes | 0 | 1 | 1.00 | 0.182618047 | 0.079121365 | Common candid/honest adjective; no salient elevation/list association identified. Also a frequent personal name; lowercase dictionary adjective reading needs explicit review, no name-only exception is adopted. |
| High | dear | No | 2 | 0 | 0.98 | 0.085298301 | 0.021327569 | DO NOT PREFER: dear meaning expensive overlaps high prices in an alternative high sense. |
| High | weird | No | 2 | 1 | 0.94 | 0.187087538 | 0.078883201 | DO NOT PREFER: altered behavior/intoxication links weird to high, analogous to the rejected funny pairing. |
| King | fuel | Yes | 0 | 0 | 0.45 | 0.156851386 | -0.001119683 | Common mass noun plus verb; no salient monarch/chess/list link found. Previously rejected Music-fuel advice/decisions do not constitute approval or rejection of this different pairing. |
| King | tube | No | 1 | 0 | 0.81 | 0.125915244 | 0.038083735 | Common singular noun/verb; no salient royal/chess link found; incidental product/place names cannot be exhaustively excluded. |
| King | mile | No | 1 | 0 | 0.58 | 0.187026698 | 0.081477097 | Common unit noun; no salient royal/chess link found; unit versus person difference remains beyond coarse POS matching. |
| Long | okay | Yes, conditional | 0 | 0 | 0.75 | 0.168213822 | 0.043020447 | CONDITIONAL: common satisfactory adjective, but also conversational response/interjection; earlier avoid-conversational-foils preference is not silently waived. Needs a uniform lexical-policy decision and review of its mainly predicative use. |
| Rough | valid | Yes | 0 | 0 | 0.11 | 0.140596913 | 0.010778977 | Ordinary adjective about validity; no salient texture/list link found. Fixed degree/gradable syntax is not matched by the coarse POS rule. |
| Rough | solar | No | 1 | 0 | 0.04 | 0.162778780 | 0.031148138 | Ordinary adjective; solar roads/solar heat on sand are possible broad indirect studied-road/sand links. |
| Rough | noble | No | 1 | 0 | 0.25 | 0.090053641 | -0.022520548 | Ordinary adjective and noun; noble/rugged character can be an indirect narrative association. |
| Slow | bare | Yes | 0 | 0 | 0.67 | 0.126774988 | 0.019345084 | Common adjective about uncovered/empty state, also a verb; no salient speed/list relationship found. A genuine adjective, not a past-participle rescue. |
| Slow | lone | No | 1 | 0 | 0.94 | 0.181763450 | 0.071124678 | Common adjective, mostly attributive; broader syntactic distribution differs from slow. No salient pace/list relation found. |
| Slow | epic | No | 1 | 0 | 0.50 | 0.094549547 | 0.003794728 | Common adjective/noun; long epic narratives can be slow, an indirect duration/pace link. |
| Soft | dual | Yes | 0 | 0 | 0.40 | 0.177699661 | -0.019355710 | Established adjective about twofold nature; no salient texture/intensity link found. Often technical/attributive and non-gradable; human syntax review needed. |
| Soft | epic | No | 1 | 0 | 0.33 | 0.138194743 | 0.029031684 | Common adjective/noun; generally unrelated, but intensity/evaluative reading is broader than softness. |
| Soft | naval | No | 1 | 1 | 0.44 | 0.104763685 | -0.025643442 | Ordinary relational adjective; soft power versus naval power gives a possible indirect alternative-sense link. |
| Sweet | naval | Yes | 0 | 0 | 0.67 | 0.090217510 | -0.034201606 | Ordinary military adjective; no salient taste/food/list link found. Relational adjective differs from gradable sweet; coarse POS match only. |
| Sweet | solar | No | 1 | 0 | 0.38 | 0.118732222 | 0.013240132 | Ordinary relational adjective; plant sugar/photosynthesis is a broad indirect sun-food link. |
| Sweet | exact | No | 1 | 0 | 0.40 | 0.189748440 | 0.066495806 | Ordinary adjective; exact sugar measurements in cake recipes are a generic indirect connection. |
| Swift | vague | Yes | 0 | 0 | 0.28 | 0.180084275 | 0.050902884 | Ordinary adjective; no salient speed/list phrase identified. This matches only the proposed fast/rapid reading, not Jonathan Swift as a proper noun; human sense adjudication required. |
| Swift | blank | No | 2 | 0 | 0.01 | 0.194969301 | 0.042042629 | DO NOT PREFER: Blank Space is a Taylor Swift song; an alternative proper-name association can contaminate this pairing. |
| Swift | cruel | No | 2 | 0 | 0.03 | 0.184745170 | 0.075923235 | DO NOT PREFER: Cruel Summer is a Taylor Swift song; an alternative proper-name association can contaminate this pairing. |

## Selection and verification

Resources are reused without downloads: wordfreq 3.1.1 English large top-50,000 pool (Zipf ≥3), Stanford GloVe 6B 300d normalized float64 vectors, and Princeton WordNet 3.0 from the previously checksum-recorded NLTK distribution. Existing complete numerical pools are filtered by the working POS, not just top-k suggestions; dictionary membership is only a search filter and all shortlisted common meanings are desk-reviewed. Retain compatible proposals except King; record explicit qualitative tiers for changed rows, then sort by (tier, absolute length gap, absolute Zipf gap, max cosine, SHA-256 of seed|list|candidate, spelling). Seed is **20261019**. Tier 2 candidates are diagnostic counterfactuals, not acceptable fallbacks. Each changed list has one tier-0 candidate and the final choices have no uniqueness collision; no random draw or optimality claim is made.

Exactly 51 list identities, all 15 published words in order, critical-lure mappings, exclusion variants, uniqueness, full-precision numeric guards, original reviewer decisions and all 16 reference cosines are checked. Selected scores are independently recomputed from the existing vector cache and must agree with prior numerical screening within 1e-12. Window skill/skills/salary are separately recomputed, including the deliberate failed singular candidate. SHA-256 provenance and a preservation baseline protect original reviewer sources, frozen data/results, and the entire preceding noun-only package.

Recommendations are **30 ACCEPT RECOMMENDATION, 20 NEEDS HUMAN REVIEW, 1 UNRESOLVED**. ACCEPT RECOMMENDATION is desk advice only; all 51 scientific approval fields remain NOT APPROVED and both new reviewers fields are blank. There are zero working-POS dictionary mismatches, seven unadjudicated lure interpretations and one unresolved lexical-policy decision. Semantic desk screening cannot establish absence of every direct/indirect relationship; embeddings mix senses, and incidental phrases/names require final human judgment. No semantic-relatedness PASS is claimed from numerical thresholds alone.

Focused test results are in focused_tests.txt; repeat-run comparisons are in reproducibility.json. Reproduce with bundled Python tools/prepare_week6_pos_matching.py, bundled Node tools/build_week6_pos_matching.mjs and bundled Python tools/document_week6_pos_matching.py. New reviewer fields are protected against overwriting. No Qwen response, frozen-data write, branch switch, commit or push is part of this workflow.

## Joint decisions before freezing

1. Approve strict common-POS matching as a pre-outcome refinement, including the 40 noun / 11 adjective working interpretations, rather than treating all lures as nouns.
2. Explicitly adjudicate Command, Sleep, Smell, Smoke, Whistle, Wish and especially the adjective/proper-name mixture in Swift; a rejected interpretation requires re-screening under the selected POS, not changing the source list.
3. Resolve Long–okay under a uniform conversational/content-POS lexical policy. If disallowed, retain Long as unresolved; no noun or other numerical fallback is authorized.
4. Review common adjectives with name readings (especially frank/wise), relational/non-gradable adjectives (binary/global/dual/naval/strategic), mixed noun/verb forms, mass nouns, and ebook/blog shortenings and spelling aliases.
5. Approve each of the 51 final pairings separately for Phoebe and Diya, including new King–fuel and current Window–salary, while preserving old decisions on their original versions.
6. Confirm the still-proposed uniform ±1.00 frequency band and all unchanged length/semantic/exclusion rules; no approval is inferred from a numerical pass.

**Ready for joint review, not ready for unconditional final approval or freezing.** There is a complete 51-row sensitivity/review table with 51 distinct numerical strings, but only 50 are supplied in the strict lexical-policy proposal. Week 6 remains incomplete. Previously validated tokenizer infrastructure is preserved; approved inputs, final experimental settings/runner and the separately missing revised schedule still precede a Week 7 experimental pilot.

Sources: [WordNet POS and sense-frequency documentation](https://wordnet.princeton.edu/documentation/wn1wn); [Cambridge OK/okay entry](https://dictionary.cambridge.org/dictionary/english/ok); [Cambridge swift adjective/bird noun entry](https://dictionary.cambridge.org/dictionary/english/swift?topic=other-wild-birds); [Taylor Swift songwriter page listing Blank Space and Cruel Summer](https://artists.spotify.com/songwriter/1AHTiowIWg25JvwX4wr1MR). The contextual judgments and methodological recommendation are our inferences, not claims that these sources prescribe this foil policy.
