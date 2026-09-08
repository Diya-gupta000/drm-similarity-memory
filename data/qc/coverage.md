# Similarity-Space Coverage Audit

This audit reports availability only. It does not calculate similarities,
alter a similarity definition, or implement a missing-value policy.

## Canonical vocabulary

- Sources: `data/v1.0/appendix_a.csv` and `data/v1.0/appendix_b.csv`
- Studied-word rows: 825
- Unique studied words: 743
- Unique critical lures: 55
- Words occurring as both studied word and lure: 19
- Total unique vocabulary: 779
- Canonical identity normalization: trim, Unicode case-fold, and collapse
  whitespace; no stemming, phrase splitting, synonym substitution, spelling
  repair, or imputation. Each resource's lookup policy is reported separately.

## BAS

The committed USF BAS cache is audited for exact **studied word -> critical
lure** pairs. Reverse lure-to-word pairs are not created or assumed.

- Required unique canonical words: 779
- Words usable in at least one required role: 678
- Missing as required studied-word cues: 101
- Unique studied-word cues covered: 642/743 (86.41%)
- Critical lures covered as targets: 55/55 (100.00%)
- Required directed pairs: 825
- Covered directed pairs: 723
- Missing directed pairs: 102
- Pair coverage: 87.64%
- Missing unique studied-word cues: `alien`, `almonds`, `anthem`, `arachnid`, `barge`, `bears`, `Bic`, `billows`, `boards`, `bottles`, `charred`, `checkered`, `Chicago`, `chilly`, `chops`, `clouds`, `coarse`, `coaster`, `combat`, `courts`, `creepy`, `crowded`, `cuffs`, `debris`, `den`, `dolls`, `downy`, `elastic`, `elevate`, `emblem`, `feelers`, `feline`, `flames`, `Ford`, `foreigner`, `furnace`, `goblet`, `Gulliver`, `hatred`, `herbs`, `hesitant`, `homely`, `immigrant`, `infantry`, `ire`, `jagged`, `jersey`, `John`, `Jonathan`, `landfill`, `latex`, `lethargic`, `listless`, `lovely`, `lungs`, `mane`, `measuring`, `metropolis`, `Mississippi`, `molehill`, `nostril`, `pendant`, `polo`, `raised`, `reek`, `reign`, `resilient`, `riders`, `ripe`, `robust`, `rocking`, `rubbish`, `rugged`, `salts`, `sauerkraut`, `scraps`, `sedan`, `sewage`, `sewing`, `shooter`, `shrill`, `slaw`, `sleeves`, `sluggish`, `soles`, `springy`, `stein`, `streets`, `subjects`, `supreme`, `sweeper`, `swivel`, `tamer`, `tarantula`, `United States`, `urban`, `vigor`, `vines`, `whiff`, `wing`, `wrath`

Missing directed pair occurrences:

- `Anger` Position 7: `ire` (studied word is not a normed USF cue)
- `Anger` Position 8: `wrath` (studied word is not a normed USF cue)
- `Anger` Position 11: `hatred` (studied word is not a normed USF cue)
- `Army` Position 3: `united states` (studied word is not a normed USF cue)
- `Army` Position 10: `infantry` (studied word is not a normed USF cue)
- `Army` Position 15: `combat` (studied word is not a normed USF cue)
- `Beautiful` Position 5: `homely` (studied word is not a normed USF cue)
- `Beautiful` Position 6: `lovely` (studied word is not a normed USF cue)
- `Bitter` Position 12: `almonds` (studied word is not a normed USF cue)
- `Bitter` Position 13: `herbs` (studied word is not a normed USF cue)
- `Black` Position 4: `charred` (studied word is not a normed USF cue)
- `Butterfly` Position 3: `wing` (studied word is not a normed USF cue)
- `Cabbage` Position 9: `sauerkraut` (studied word is not a normed USF cue)
- `Cabbage` Position 11: `slaw` (studied word is not a normed USF cue)
- `Car` Position 8: `ford` (studied word is not a normed USF cue)
- `Car` Position 13: `sedan` (studied word is not a normed USF cue)
- `Carpet` Position 5: `sweeper` (studied word is not a normed USF cue)
- `Chair` Position 11: `swivel` (studied word is not a normed USF cue)
- `Chair` Position 14: `rocking` (studied word is not a normed USF cue)
- `Citizen` Position 1: `united states` (studied word is not a normed USF cue)
- `Citizen` Position 6: `alien` (studied word is not a normed USF cue)
- `Citizen` Position 12: `foreigner` (studied word is not a normed USF cue)
- `Citizen` Position 14: `immigrant` (studied word is not a normed USF cue)
- `City` Position 2: `crowded` (studied word is not a normed USF cue)
- `City` Position 5: `streets` (studied word is not a normed USF cue)
- `City` Position 10: `metropolis` (studied word is not a normed USF cue)
- `City` Position 12: `chicago` (studied word is not a normed USF cue)
- `City` Position 15: `urban` (studied word is not a normed USF cue)
- `Cold` Position 8: `chilly` (studied word is not a normed USF cue)
- `Cottage` Position 10: `vines` (studied word is not a normed USF cue)
- `Cup` Position 4: `measuring` (studied word is not a normed USF cue)
- `Cup` Position 5: `coaster` (studied word is not a normed USF cue)
- `Cup` Position 10: `goblet` (studied word is not a normed USF cue)
- `Cup` Position 12: `stein` (studied word is not a normed USF cue)
- `Flag` Position 5: `anthem` (studied word is not a normed USF cue)
- `Flag` Position 9: `raised` (studied word is not a normed USF cue)
- `Flag` Position 11: `checkered` (studied word is not a normed USF cue)
- `Flag` Position 12: `emblem` (studied word is not a normed USF cue)
- `Flag` Position 15: `pendant` (studied word is not a normed USF cue)
- `Fruit` Position 6: `ripe` (studied word is not a normed USF cue)
- `Girl` Position 2: `dolls` (studied word is not a normed USF cue)
- `Health` Position 12: `vigor` (studied word is not a normed USF cue)
- `Health` Position 15: `robust` (studied word is not a normed USF cue)
- `High` Position 2: `clouds` (studied word is not a normed USF cue)
- `High` Position 15: `elevate` (studied word is not a normed USF cue)
- `Justice` Position 3: `courts` (studied word is not a normed USF cue)
- `Justice` Position 12: `supreme` (studied word is not a normed USF cue)
- `King` Position 11: `subjects` (studied word is not a normed USF cue)
- `King` Position 15: `reign` (studied word is not a normed USF cue)
- `Lion` Position 4: `tamer` (studied word is not a normed USF cue)
- `Lion` Position 5: `den` (studied word is not a normed USF cue)
- `Lion` Position 8: `mane` (studied word is not a normed USF cue)
- `Lion` Position 10: `feline` (studied word is not a normed USF cue)
- `Lion` Position 13: `bears` (studied word is not a normed USF cue)
- `Long` Position 4: `john` (studied word is not a normed USF cue)
- `Mountain` Position 6: `molehill` (studied word is not a normed USF cue)
- `Mutton` Position 4: `chops` (studied word is not a normed USF cue)
- `Needle` Position 4: `sewing` (studied word is not a normed USF cue)
- `Pen` Position 7: `bic` (studied word is not a normed USF cue)
- `River` Position 4: `mississippi` (studied word is not a normed USF cue)
- `River` Position 10: `barge` (studied word is not a normed USF cue)
- `Rough` Position 6: `jagged` (studied word is not a normed USF cue)
- `Rough` Position 8: `coarse` (studied word is not a normed USF cue)
- `Rough` Position 10: `riders` (studied word is not a normed USF cue)
- `Rough` Position 11: `rugged` (studied word is not a normed USF cue)
- `Rough` Position 13: `boards` (studied word is not a normed USF cue)
- `Rubber` Position 1: `elastic` (studied word is not a normed USF cue)
- `Rubber` Position 7: `springy` (studied word is not a normed USF cue)
- `Rubber` Position 10: `soles` (studied word is not a normed USF cue)
- `Rubber` Position 11: `latex` (studied word is not a normed USF cue)
- `Rubber` Position 14: `resilient` (studied word is not a normed USF cue)
- `Shirt` Position 2: `sleeves` (studied word is not a normed USF cue)
- `Shirt` Position 8: `polo` (studied word is not a normed USF cue)
- `Shirt` Position 12: `jersey` (studied word is not a normed USF cue)
- `Shirt` Position 15: `cuffs` (studied word is not a normed USF cue)
- `Slow` Position 2: `lethargic` (studied word is not a normed USF cue)
- `Slow` Position 4: `listless` (studied word is not a normed USF cue)
- `Slow` Position 10: `hesitant` (studied word is not a normed USF cue)
- `Slow` Position 13: `sluggish` (studied word is not a normed USF cue)
- `Smell` Position 7: `nostril` (studied word is not a normed USF cue)
- `Smell` Position 8: `whiff` (studied word is not a normed USF cue)
- `Smell` Position 10: `reek` (studied word is not a normed USF cue)
- `Smell` Position 14: `salts` (studied word is not a normed USF cue)
- `Smoke` Position 4: `billows` (studied word is not a normed USF cue)
- `Smoke` Position 13: `lungs` (studied word is not a normed USF cue)
- `Smoke` Position 14: `flames` (studied word is not a normed USF cue)
- `Soft` Position 12: `downy` (studied word is not a normed USF cue)
- `Spider` Position 6: `arachnid` (studied word is not a normed USF cue)
- `Spider` Position 8: `tarantula` (studied word is not a normed USF cue)
- `Spider` Position 11: `creepy` (studied word is not a normed USF cue)
- `Spider` Position 14: `feelers` (studied word is not a normed USF cue)
- `Stove` Position 15: `furnace` (studied word is not a normed USF cue)
- `Swift` Position 4: `jonathan` (studied word is not a normed USF cue)
- `Swift` Position 10: `gulliver` (studied word is not a normed USF cue)
- `Trash` Position 5: `sewage` (studied word is not a normed USF cue)
- `Trash` Position 8: `rubbish` (studied word is not a normed USF cue)
- `Trash` Position 10: `scraps` (studied word is not a normed USF cue)
- `Trash` Position 13: `landfill` (studied word is not a normed USF cue)
- `Trash` Position 14: `debris` (studied word is not a normed USF cue)
- `Trouble` Position 2: `shooter` (studied word is not a normed USF cue)
- `Whiskey` Position 6: `bottles` (studied word is not a normed USF cue)
- `Whistle` Position 10: `shrill` (studied word is not a normed USF cue)

A cache status of `implicit_zero` is scoreable because the studied word is a
normed USF cue that did not produce the lure; `unavailable_cue` is not treated
as zero. BAS missingness is directional and pair-specific: appearing elsewhere
in the norms does not establish the required cue -> target direction.

## LSA / documented count-based fallback

- Resource: `tasa_lsa_300d` (`data/lsa/required_vectors.npz`)
- Lookup policy: strip, Unicode casefold, collapse whitespace; no substitutions
- Required unique words: 779
- Covered unique words: 776
- Missing unique words: 3
- Unique-word coverage: 99.61%
- Required source rows: 880
- Covered source rows: 876
- Missing source rows: 4
- Required lure/list pairs: 825
- Covered lure/list pairs: 821
- Missing lure/list pairs: 4
- Pair coverage: 99.52%
- Missing unique words (all studied-word-only): `Air Force`, `New York`, `United States`

Missing pair occurrences:

- `Army` Position 3: `United States` (studied word is OOV)
- `Army` Position 5: `Air Force` (studied word is OOV)
- `Citizen` Position 1: `United States` (studied word is OOV)
- `City` Position 8: `New York` (studied word is OOV)

The implemented resource is pretrained TASA LSA, not a reconstructed fallback.
No missing multiword expression was split or composed.

## Static embeddings

- Resource: `glove.6B.300d` (`data/embeddings/required_vectors.npz`)
- Lookup policy: exact token first; otherwise Unicode casefold only
- Required unique words: 779
- Covered unique words: 776
- Missing unique words: 3
- Unique-word coverage: 99.61%
- Required source rows: 880
- Covered source rows: 876
- Missing source rows: 4
- Required lure/list pairs: 825
- Covered lure/list pairs: 821
- Missing lure/list pairs: 4
- Pair coverage: 99.52%
- Missing unique words (all studied-word-only): `Air Force`, `New York`, `United States`

Missing pair occurrences:

- `Army` Position 3: `United States` (studied word is OOV)
- `Army` Position 5: `Air Force` (studied word is OOV)
- `Citizen` Position 1: `United States` (studied word is OOV)
- `City` Position 8: `New York` (studied word is OOV)

Multiword expressions remain OOV because the frozen lookup policy neither
splits nor composes them. No spelling or phrase repair was attempted.

## Transformer embeddings

Space 4 uses `distilbert/distilbert-base-uncased at revision 12040accade4e8a0f71eabdb258fecc2e7e948be`. Bare-word embeddings are primary;
target-token embeddings from the single fixed neutral carrier phrase are a
prespecified robustness check. Both use final-hidden-layer target tokens only,
with arithmetic-mean pooling across multiple subtokens.

- Required unique vocabulary words: 779
- Bare represented words: 779
- Carrier represented words: 779
- Bare study rows: 825/825
- Carrier study rows: 825/825
- Bare critical lures: 55/55
- Carrier critical lures: 55/55
- Bare DRM pairs: 825/825
- Carrier DRM pairs: 825/825
- Bare tokenization failures: 0
- Carrier tokenization failures: 0

## Phonological

- Resource: CMUdict via cmudict 1.1.1 (`data/phonemes.csv`)
- Required unique words: 779
- Covered unique words: 775
- Missing unique words: 4
- Coverage: 99.49%
- Multiple-pronunciation words (all variants retained): 74
- Lookup-normalized words: 13
- Missing unique words: `Air Force`, `New York`, `springy`, `United States`

This section audits transcription availability for the implemented normalized
phoneme edit-distance space; no pronunciation is guessed.

## Cross-space summary

| Space | Unit | Required | Covered | Missing | Coverage |
| --- | --- | ---: | ---: | ---: | ---: |
| BAS | directed pairs | 825 | 723 | 102 | 87.64% |
| TASA LSA | unique words | 779 | 776 | 3 | 99.61% |
| TASA LSA | lure/list pairs | 825 | 821 | 4 | 99.52% |
| Static GloVe | unique words | 779 | 776 | 3 | 99.61% |
| Static GloVe | lure/list pairs | 825 | 821 | 4 | 99.52% |
| Transformer bare (primary) | unique words | 779 | 779 | 0 | 100.00% |
| Transformer bare (primary) | lure/list pairs | 825 | 825 | 0 | 100.00% |
| Transformer carrier (robustness) | unique words | 779 | 779 | 0 | 100.00% |
| Transformer carrier (robustness) | lure/list pairs | 825 | 825 | 0 | 100.00% |
| Phonological | unique words | 779 | 775 | 4 | 99.49% |

Across the five auditable spaces only:

- Missing in exactly one available space: `alien`, `almonds`, `anthem`, `arachnid`, `barge`, `bears`, `Bic`, `billows`, `boards`, `bottles`, `charred`, `checkered`, `Chicago`, `chilly`, `chops`, `clouds`, `coarse`, `coaster`, `combat`, `courts`, `creepy`, `crowded`, `cuffs`, `debris`, `den`, `dolls`, `downy`, `elastic`, `elevate`, `emblem`, `feelers`, `feline`, `flames`, `Ford`, `foreigner`, `furnace`, `goblet`, `Gulliver`, `hatred`, `herbs`, `hesitant`, `homely`, `immigrant`, `infantry`, `ire`, `jagged`, `jersey`, `John`, `Jonathan`, `landfill`, `latex`, `lethargic`, `listless`, `lovely`, `lungs`, `mane`, `measuring`, `metropolis`, `Mississippi`, `molehill`, `nostril`, `pendant`, `polo`, `raised`, `reek`, `reign`, `resilient`, `riders`, `ripe`, `robust`, `rocking`, `rubbish`, `rugged`, `salts`, `sauerkraut`, `scraps`, `sedan`, `sewage`, `sewing`, `shooter`, `shrill`, `slaw`, `sleeves`, `sluggish`, `soles`, `stein`, `streets`, `subjects`, `supreme`, `sweeper`, `swivel`, `tamer`, `tarantula`, `urban`, `vigor`, `vines`, `whiff`, `wing`, `wrath`
- Missing in multiple available spaces: `Air Force`, `New York`, `springy`, `United States`
- Missing in all available spaces: None

These categories cover all five currently audited spaces and must be
regenerated if another representation is added.

## Missing-word policy analysis

### A. Exclude pair

Omitting an unavailable pair would give low-coverage lists fewer terms in a
summed-familiarity calculation. Without an approved normalization for the
number of available comparisons, this can artificially lower echo intensity
and confound resource coverage with predicted false-memory strength. Adding
such a normalization would itself change the unresolved model specification.

### B. Impute floor

Assigning a space's minimum similarity keeps the number of contributions fixed,
but asserts that an unknown similarity is minimally similar. That is not
supported by an OOV lookup failure and can systematically penalize multiword
or otherwise out-of-vocabulary items. No floor is currently defined for all
five spaces.

### C. Exclude incomplete list/lure from that space

Complete-case evaluation avoids inventing pair values. Applied independently
by space, however, it creates different evaluation samples and weakens fair
head-to-head comparison. A shared complete-list intersection across all five
spaces would preserve a common sample, but may discard substantially more data
after the unavailable spaces are audited.

## Proposed policy — REQUIRES STUDENT/MENTOR APPROVAL

Do not adopt a final policy until the remaining prespecified resources are
selected and audited. On current evidence, pair exclusion is the
most directly confounded with the proposed summed model, and floor imputation
makes the strongest unsupported semantic assumption. The least biasing
provisional choice is a **shared complete-list evaluation set across all five
spaces**, formed from the union of lists with any unavailable required pair,
with both the retained sample and excluded lists reported.

LSA and GloVe each miss only 4/825 pairs (0.48%) across the same
3/55 lists (`Army`, `Citizen`, and `City`; 5.45%). BAS misses
102/825 pairs
(12.36%) across
43/55 lists
(78.18%), so BAS
missingness is consequential rather than negligible. Approval is required
after the remaining spaces are auditable; no policy is implemented by
this audit.
