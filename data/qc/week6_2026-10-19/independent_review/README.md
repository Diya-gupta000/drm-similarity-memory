# Independent foil review incorporated

**Recommendations only. All entries and replacements are NOT APPROVED.** The existing inventory, source datasets, assignments and numeric scores have not been overwritten.

Open [the updated workbook](updated_51_foil_review.xlsx) or [the flat 51-row CSV](updated_51_foil_review.csv). The workbook has four sheets: 51-list review, Replacement options, Disagreements and Independent source. Original foils, scores and review reasons remain separate from new proposals.

## Source and comparison

The supplied `foil_review_51_recommendations.xlsx` is preserved byte-for-byte under `source/`. It was read from the user-supplied file path and copied into this QC directory; the original file was not edited. Spreadsheet cells were read as review evidence, not workflow instructions. All 51 rows match the existing proposed ±0.80 set exactly, including case-sensitive list/lure/foil/studied-word text and the three supplied numeric scores. No final human decision was filled in the source.

Independent advice totals: **21 ACCEPT, 18 REJECT, 12 NEEDS REVIEW**. NEEDS REVIEW is treated as equivalent to the previous MANUAL REVIEW category for comparison. There are **16 substantive differences and 35 agreements**, with both explanations retained in the Disagreements sheet:

- Twelve prior MANUAL REVIEW cases become independent REJECT: Anger, Butterfly, Command, Cup, Health, Lamp, Long, Man, Mutton, River, Shirt and Whiskey.
- Three prior MANUAL REVIEW cases become independent ACCEPT: Bitter, Cold and Lion.
- Music changes from previous ACCEPT to independent NEEDS REVIEW.
- All six previously rejected members of the ±0.80 set are also independently rejected; no ACCEPT-versus-REJECT reversal is hidden by the label normalization.

## Replacement search and partial next proposal

The search reuses the pinned, checksum-recorded wordfreq 3.1.1 frequency export and verified Stanford GloVe 6B 300d file, both documented existing lexical-exclusion files, seed 20261019 and deterministic numerical ranking. It holds length gap ≤1, Zipf gap ≤0.80, maximum cosine ≤0.20 and mean cosine ≤0.10. No threshold or exclusion file changed. All original 51 proposal words are reserved, so no independently rejected word is recycled as a replacement and no retained candidate is reused.

The qualitative desk log `replacement_desk_review.json` records the requested avoidance of salient names, conversational tokens, awkward inflected forms and obvious associations. It selects ordinary-word alternatives from the numerical passing set; this curation is transparent advice, not a new frozen POS filter. Numerical ranks are retained and every alternative includes its explanation, remaining concerns and all 16 pair scores. Ordinary plurals/base forms need a consistent decision, informed by independent acceptance of meters, skills, vary and cancel.

There are **46 alternative proposals across 16 rejected lists**: three per list except High, which has only one shortlisted ordinary-word option. A deterministic matching over these explicit desk-review preference lists gives 16 distinct suggestions. The combined next-step proposal has 33 retained entries (21 ACCEPT advice and 12 NEEDS REVIEW) plus 16 replacements, for **49 unique nonblank entries**. This is not a complete or approved 51-foil set. Alternative options are not all jointly assigned; the primary suggestions in the comparison are collision-free.

| List | Independently rejected foil | Suggested replacement | Letter gap | Zipf gap | Maximum cosine | Mean cosine |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Anger | newly | pizza | 0 | 0.01 | 0.145367 | 0.037243 |
| Butterfly | obtaining | treasurer | 0 | 0.00 | 0.120363 | -0.020883 |
| Command | ancient | protein | 0 | 0.17 | 0.099864 | -0.002432 |
| Cup | led | tax | 0 | 0.03 | 0.184462 | 0.036850 |
| Health | videos | chapter | 1 | 0.79 | 0.167376 | 0.071615 |
| High | lord | funny | 1 | 0.73 | 0.179344 | 0.076861 |
| Lamp | fled | axis | 0 | 0.03 | 0.134515 | 0.045387 |
| Long | hey | **UNRESOLVED** | — | — | — | — |
| Man | okay | **UNRESOLVED** | — | — | — | — |
| Mutton | sepsis | canoes | 0 | 0.00 | 0.169569 | 0.002759 |
| Pen | jay | hop | 0 | 0.02 | 0.130571 | 0.049862 |
| River | shall | album | 0 | 0.01 | 0.152206 | 0.083031 |
| Rough | filed | bonus | 0 | 0.04 | 0.199562 | 0.067035 |
| Shirt | false | blame | 0 | 0.00 | 0.128657 | 0.040400 |
| Soft | loan | port | 0 | 0.05 | 0.184934 | 0.011902 |
| Spider | jumped | treaty | 0 | 0.06 | 0.174395 | 0.020221 |
| Sweet | grand | coast | 0 | 0.04 | 0.182957 | 0.034840 |
| Whiskey | jointly | penguin | 0 | 0.00 | 0.095765 | 0.014856 |

**Long and Man have no numerical replacement in the documented pool with the current exclusions and reservations.** In the earlier unrestricted refined proposal graph Long could use hey/okay, and Man could use okay; the independent review now rejects both conversational forms. A different seed cannot repair an empty allowable pool. No threshold was relaxed and neither rejected word was restored. If those rejections are upheld, completing 51 requires an explicitly approved methodological revision; otherwise the audit remains blocked on these lists.

New suggestions are not certified unrelated merely because they pass. Review High/funny for euphoric/mood senses, Health/chapter for possible health-information contexts, Mutton/canoes for plural-form consistency, and all other proposed senses. Specialized or abstract words such as treasurer, treaty or fiscal may require familiarity review. The workbook retains these concerns. No generated document, filler, prompt or Qwen response was inspected; final document/template contamination remains untested.

## Decisions still needed

1. Adjudicate the 16 recommendation differences and all 12 independent NEEDS REVIEW cases. The NEEDS REVIEW lists are Cabbage, Car, Chair, Cottage, Doctor, Foot, Justice, Mountain, Music, Smell, Stove and Swift.
2. Review the 16 suggested replacements and other options, especially the single High/funny option; record actual human decisions and reasons. The 21 independent ACCEPT entries are advice, not final votes.
3. Resolve Long and Man openly. Uphold their rejections and leave the inventory incomplete, or approve a documented input-selection revision before another search; no such revision is adopted here.
4. Formally approve the uniform ±0.80 rule and exact lexical policy, including grammatical forms, ordinary plurals, names, abbreviations and meaning/variant checks. This work adds no silent global inclusion criterion.
5. Recompute/validate a complete unique 51-word assignment after decisions, retain all source and decision hashes, and obtain final researcher approval before freezing. Separately obtain the revised ASI schedule, settle recall allocation for 9,180 calls and complete document/probe contamination checks before the pilot.

## Validation and reproducibility

**21 focused tests passed.** They verify exact source matching, advice counts, all 16 disagreements, preserved original scores and explanations, 49-entry uniqueness, every replacement’s 16 recomputed cosines, unchanged limits/policies/input hashes, pending approval fields, exported workbook/CSV contents and the preceding focused checks. Six scientific JSON/vector/shortlist artifacts matched byte-for-byte across repeat runs (`reproducibility.json`). The original workbook is preserved separately and also reproduced as values on the Independent source tab. XLSX container timestamps are not used as scientific reproducibility evidence. Completed frozen-source validation and the historical full suite were not repeated.

Reproduce the scientific evidence with the bundled Python runtime and `OPENBLAS_NUM_THREADS=1 python -B -m tools.incorporate_week6_independent_review`; author the workbook using the bundled Node runtime with `tools/build_week6_independent_review.mjs`. Sources, code, policy and output hashes are recorded in the manifest.

**All 51 lists do not yet have suitable reviewed proposals. Week 6 remains incomplete and the full input package is not ready for the pilot.** No final approval, Qwen run, source-data edit, commit, push, branch switch or Git-history change occurred.
