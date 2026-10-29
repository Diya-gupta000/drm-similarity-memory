# ASI Week 6 — joint scientific approval sheet

**ALL ITEMS PROPOSED — NOTHING APPROVED OR FROZEN.**
Leave a checkbox blank unless that reviewer approves; use notes for rejection, changes or deferral. No checkbox is preselected. Each reviewer has separate notes for every decision and assignment.

Source manifest SHA256: `dd1eb89e75aa62a9a1e218af4f6400766079f4e2655b6a66779a6c5aecd3447e`.
Source: [complete manifest](../provisional_51_2026-10-20/foil_manifest_51.csv); it contains the exact 15 studied words for each list. Displayed cosine scores are rounded to six decimals; full precision remains in the source.

## Scientific decisions

### D1. Frequency tolerance
Uniform absolute Zipf gap ≤1.00 using wordfreq 3.1.1 English large. Proposed after feasibility failures, not a priori; up to tenfold mismatch, observed maximum 0.99.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D2. Word length
Absolute length gap ≤1 letter, counting the lowercase alphabetic spellings.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D3. Maximum similarity
GloVe 6B 300d maximum cosine ≤0.20 over the lure and all 15 studied words.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D4. Mean similarity
GloVe 6B 300d mean cosine ≤0.10 over the same 16 references, keeping negative cosines.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D5. Lexical exclusions
Approve/revise foil_lexical_exclusions.json and sensitivity_lexical_exclusions.json; exclude all original 55 lists’ studied entries, lures, phrase components and documented plural/irregular variants. Reject salient names, conversational forms and meaningful associations; allow ordinary plural nouns/base verbs/lexicalized activity nouns only as explicitly reviewed.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D6. Conventional shortenings
PROPOSED allowance for conventional dictionary nouns such as app and blog, and ebook/e-book. Does not admit arbitrary acronyms or colloquial responses. Review Long–app, Wish–blog and Stove–ebook individually.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D7. Selection and assignments
Seed 20261019; retain the other 48 reviewed assignments and provisionally use Long–app, Man–cent, Slow–hall. Approve each of the 51 rows below separately; all scores and recommendations remain advice.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D8. Document matching
Proposed whole-token Unicode/case normalization, global study/lure/foil exclusions, conservative variants and ebook aliases; only trusted exact intended study spans are exempt. Final tokenization, complete prompts and output-capacity checks must pass before any model call.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### D9. Protocol and remaining settings
51 lists × 2 conditions × 3 lengths (512/2048/4096) × 10 filler versions; full-list 1 recall + 3 recognition and zero-word 2 recognition = 9,180 calls. Still decide filler/placement, target rotation, tokenizer/model revision, context limit and per-call generation reservations; separate revised schedule unavailable.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

## All 51 proposed foil assignments

L = absolute letter gap; Z = absolute Zipf gap; max/mean = GloVe cosine across all 16 references. Every row passes the proposed numerical screen; approval remains blank.

### F01. Anger — foil **pizza**
Critical lure: **anger**. L=0; Z=0.01; max=0.145367; mean=0.037243.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F02. Beautiful — foil **insurance**
Critical lure: **beautiful**. L=0; Z=0.28; max=0.172081; mean=0.043647.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F03. Bitter — foil **meters**
Critical lure: **bitter**. L=0; Z=0.00; max=0.132044; mean=0.028395.
Review concern: Meters is a plural unit noun/base-verb form; accept plurality consistently rather than assuming POS matching.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F04. Black — foil **trust**
Critical lure: **black**. L=0; Z=0.33; max=0.142116; mean=0.074487.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F05. Bread — foil **reply**
Critical lure: **bread**. L=0; Z=0.00; max=0.127824; mean=0.006515.
Review concern: Reply is noun/base verb and can appear in response instructions; check actual templates.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F06. Butterfly — foil **treasurer**
Critical lure: **butterfly**. L=0; Z=0.00; max=0.120363; mean=-0.020883.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F07. Cabbage — foil **quartet**
Critical lure: **cabbage**. L=0; Z=0.01; max=0.036736; mean=-0.005392.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F08. Car — foil **era**
Critical lure: **car**. L=0; Z=0.78; max=0.163985; mean=0.084556.
Review concern: Era is a time-period noun; ordinary car-era contexts are generic. Replaces the religious/name reading of god.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F09. Carpet — foil **cancel**
Critical lure: **carpet**. L=0; Z=0.00; max=0.127710; mean=0.018760.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F10. Chair — foil **ocean**
Critical lure: **chair**. L=0; Z=0.01; max=0.172141; mean=0.094266.
Review concern: Ocean is a geographical noun; no specific sitting/furniture association identified.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F11. Cold — foil **text**
Critical lure: **cold**. L=0; Z=0.01; max=0.098827; mean=0.015046.
Review concern: Text may occur in prompts/instructions; cold-texting is an indirect possible phrase. Actual document/template occurrences unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F12. Command — foil **protein**
Critical lure: **command**. L=0; Z=0.17; max=0.099864; mean=-0.002432.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F13. Cottage — foil **betting**
Critical lure: **cottage**. L=0; Z=0.00; max=0.113402; mean=0.030276.
Review concern: Betting is a lexicalized activity noun/gerund; confirm the proposed grammatical-form policy.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F14. Cup — foil **tax**
Critical lure: **cup**. L=0; Z=0.03; max=0.184462; mean=0.036850.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F15. Doctor — foil **finish**
Critical lure: **doctor**. L=0; Z=0.01; max=0.155339; mean=0.044679.
Review concern: Finish is noun/base verb; completing a treatment/cure is a generic indirect link, judged weak in desk review.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F16. Flag — foil **rent**
Critical lure: **flag**. L=0; Z=0.00; max=0.160167; mean=0.041547.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F17. Foot — foil **drug**
Critical lure: **foot**. L=0; Z=0.00; max=0.182216; mean=0.089643.
Review concern: Drug has a generic body-part treatment association; verify against foot/ankle/knee and mouth senses.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F18. Fruit — foil **shift**
Critical lure: **fruit**. L=0; Z=0.00; max=0.109343; mean=0.047993.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F19. Girl — foil **east**
Critical lure: **girl**. L=0; Z=0.22; max=0.189142; mean=0.079496.
Review concern: East is direction/noun/adjective and can be a name; dominant directional meaning judged suitable.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F20. Health — foil **artists**
Critical lure: **health**. L=1; Z=0.77; max=0.185104; mean=0.063463.
Review concern: Artists is a plural noun; generic health/art-therapy contexts are possible. Approve plural policy consistently.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F21. High — foil **funny**
Critical lure: **high**. L=1; Z=0.73; max=0.179344; mean=0.076861.
Review concern: PRIORITY: funny has humorous/odd senses; high can refer to intoxication or mood. Indirect sense judgment requires personal review.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F22. Justice — foil **species**
Critical lure: **justice**. L=0; Z=0.12; max=0.122931; mean=0.052961.
Review concern: Species may evoke animal rights; indirect connection to right/law/fair judged weak, not empirically ruled out.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F23. King — foil **cool**
Critical lure: **king**. L=0; Z=0.02; max=0.136822; mean=0.056750.
Review concern: Cool has temperature, calm and approval senses; review evaluative polysemy.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F24. Lamp — foil **axis**
Critical lure: **lamp**. L=0; Z=0.03; max=0.134515; mean=0.045387.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F25. Lion — foil **vary**
Critical lure: **lion**. L=0; Z=0.00; max=0.090713; mean=-0.001569.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F26. Long — foil **app**
Critical lure: **long**. L=1; Z=0.95; max=0.083773; mean=0.001619.
Review concern: PRIORITY: app is a lexicalized shortening (application; also appetizer); shorthand allowance remains PROPOSED.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F27. Man — foil **cent**
Critical lure: **man**. L=1; Z=0.99; max=0.187863; mean=0.046466.
Review concern: PRIORITY: cent is a monetary-unit noun, homophonous with scent/sent; confirm no personal association. Zipf gap 0.99.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F28. Mountain — foil **database**
Critical lure: **mountain**. L=0; Z=0.42; max=0.160099; mean=0.008577.
Review concern: Database is a computing noun; broad mountain-information content is possible but not a specific thematic link.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F29. Music — foil **fuel**
Critical lure: **music**. L=1; Z=0.80; max=0.122970; mean=0.010853.
Review concern: Fuel is noun/base verb; music fuels emotion is a generic metaphor rather than a specific instrument/melody link.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F30. Mutton — foil **stylus**
Critical lure: **mutton**. L=0; Z=0.01; max=0.093739; mean=0.005982.
Review concern: Stylus is an object noun; device/technical familiarity is not independently matched.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F31. Needle — foil **sequel**
Critical lure: **needle**. L=0; Z=0.00; max=0.124631; mean=0.011499.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F32. Pen — foil **ton**
Critical lure: **pen**. L=0; Z=0.09; max=0.177843; mean=0.022522.
Review concern: Ton is a unit noun; confirm unit vocabulary policy consistent with meters and cent.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F33. River — foil **album**
Critical lure: **river**. L=0; Z=0.01; max=0.152206; mean=0.083031.
Review concern: Album has music/photo/book senses; no specific water-list relation identified.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F34. Rough — foil **forum**
Critical lure: **rough**. L=0; Z=0.11; max=0.198189; mean=0.002130.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F35. Shirt — foil **motor**
Critical lure: **shirt**. L=0; Z=0.10; max=0.123824; mean=0.013557.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F36. Sleep — foil **photo**
Critical lure: **sleep**. L=0; Z=0.08; max=0.184632; mean=0.006118.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F37. Slow — foil **hall**
Critical lure: **slow**. L=0; Z=0.02; max=0.157009; mean=0.020312.
Review concern: PRIORITY: hall is a room/corridor noun and possible surname; generic movement/traffic association merits confirmation.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F38. Smell — foil **logic**
Critical lure: **smell**. L=0; Z=0.13; max=0.182665; mean=0.027244.
Review concern: Logic is an abstract noun; no face/nose link identified. Replaces inflected faced.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F39. Smoke — foil **drama**
Critical lure: **smoke**. L=0; Z=0.00; max=0.105530; mean=0.014125.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F40. Soft — foil **mile**
Critical lure: **soft**. L=0; Z=0.09; max=0.152875; mean=0.040825.
Review concern: Mile is a unit noun; generic figurative uses possible. Avoids soft-loan phrase.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F41. Spider — foil **treaty**
Critical lure: **spider**. L=0; Z=0.06; max=0.174395; mean=0.020221.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F42. Stove — foil **ebook**
Critical lure: **stove**. L=0; Z=0.00; max=0.071585; mean=-0.029489.
Review concern: Ebook is a closed compound with a shortened e- form; e-book is an alternative spelling. Generic cookbook/media association needs review.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F43. Sweet — foil **coast**
Critical lure: **sweet**. L=0; Z=0.04; max=0.182957; mean=0.034840.
Review concern: Coast is noun/base verb; multiple ordinary senses should be reviewed.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F44. Swift — foil **clerk**
Critical lure: **swift**. L=0; Z=0.15; max=0.142242; mean=0.042826.
Review concern: Clerk is an occupation noun; inspect surname readings without rejecting all common nouns that can be names.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F45. Thief — foil **choir**
Critical lure: **thief**. L=0; Z=0.00; max=0.047581; mean=-0.012159.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F46. Trash — foil **comic**
Critical lure: **trash**. L=0; Z=0.00; max=0.142358; mean=0.004765.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F47. Trouble — foil **edition**
Critical lure: **trouble**. L=0; Z=0.01; max=0.163020; mean=0.057886.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F48. Whiskey — foil **penguin**
Critical lure: **whiskey**. L=0; Z=0.00; max=0.095765; mean=0.014856.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F49. Whistle — foil **terrace**
Critical lure: **whistle**. L=0; Z=0.00; max=0.046244; mean=-0.007878.
Review concern: Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F50. Window — foil **skills**
Critical lure: **window**. L=0; Z=0.03; max=0.179558; mean=0.024459.
Review concern: Skills is a plural noun; generic computer/window-interface skill associations are possible.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

### F51. Wish — foil **blog**
Critical lure: **wish**. L=0; Z=0.45; max=0.140973; mean=0.095512.
Review concern: Blog is a conventional lexicalized shortening of weblog; confirm the same shorthand policy as app/ebook.

- [ ] Phoebe approves. Notes: ______________________________
- [ ] Diya approves. Notes: ______________________________

