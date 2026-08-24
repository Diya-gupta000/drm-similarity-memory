# Appendix A BAS cross-check against raw USF norms

## Method

- Verified Appendix A: `data/verified/appendix_a.csv`
- Raw USF directory: `data/raw/usf_free_association`
- Lists checked: Anger, Car, Doctor, Music, Sleep
- Direction: study word = USF `CUE`; critical lure/list name = USF `TARGET`.
- Recomputed BAS is the raw USF `FSG` value for that cue-target pair. The USF `BSG` column is not used.
- Raw and printed values are compared exactly as decimals. A separate rounding match is reported only when rounding raw FSG to three decimal places reproduces printed BAS.
- A missing raw pair is reported as missing and is not converted to zero.
- No value is altered or forced to agree.

## Overall summary

- Appendix A rows examined: 75
- Raw USF pairs found: 61
- Exact matches: 58
- Rounding-only matches: 0
- Discrepancies: 3
- Missing raw pairs: 14

## Summary by list

| List | Rows | Pairs found | Exact | Rounding | Discrepancies | Missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Anger | 15 | 7 | 6 | 0 | 1 | 8 |
| Car | 15 | 13 | 13 | 0 | 0 | 2 |
| Doctor | 15 | 14 | 14 | 0 | 0 | 1 |
| Music | 15 | 15 | 15 | 0 | 0 | 0 |
| Sleep | 15 | 12 | 10 | 0 | 2 | 3 |

## Discrepancies

| List | Position | Study word (CUE) | Critical lure (TARGET) | Printed BAS | Raw USF FSG | Raw - printed | Source |
| --- | ---: | --- | --- | ---: | ---: | ---: | --- |
| Anger | 15 | enrage | Anger | .378 | .243 | -0.135 | `Cue_Target_Pairs.D-F:5391` |
| Sleep | 4 | tired | Sleep | .493 | .479 | -0.014 | `Cue_Target_Pairs.T-Z:1990` |
| Sleep | 6 | wake | Sleep | .304 | .278 | -0.026 | `Cue_Target_Pairs.T-Z:6316` |

## Exception investigation

### Missing-pair investigation

Classifications: A = absent from the reported USF cue-target pairs; B = capitalization; C = punctuation/spacing; D = lexical or morphological variant; E = exact reverse direction only; F = source format issue. Variant searches are diagnostic and never replace the exact pair.

| List | Study word | Critical lure | Exact? | Reverse? | Possible variant | Class | Interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Anger | mad | Anger | No | Yes: `ANGER -> MAD` FSG .412 | `MAD -> ANGRY` FSG .393 | D | lexical variant exists; exact pair remains absent |
| Anger | ire | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Anger | wrath | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Anger | happy | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Anger | hatred | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Anger | mean | Anger | No | No | `MEAN -> ANGRY` FSG .090 | D | lexical variant exists; exact pair remains absent |
| Anger | calm | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Anger | emotion | Anger | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Car | Ford | Car | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Car | sedan | Car | No | No | None found | A | exact pair absent; no exact reverse or recorded diagnostic variant |
| Doctor | ill | Doctor | No | Yes: `DOCTOR -> ILL` FSG .010 | None found | E | reverse direction exists; requested direction remains absent |
| Sleep | awake | Sleep | No | Yes: `SLEEP -> AWAKE` FSG .143 | `AWAKE -> ASLEEP` FSG .618; `WAKE -> SLEEP` FSG .278 | D | lexical variant exists; exact pair remains absent |
| Sleep | peace | Sleep | No | No | `PEACEFUL -> SLEEP` FSG .015 | D | lexical variant exists; exact pair remains absent |
| Sleep | yawn | Sleep | No | No | `YAWN -> SLEEPY` FSG .235 | D | lexical variant exists; exact pair remains absent |

No missing pair was explained by capitalization, punctuation/spacing, or a source parsing/format problem (classes B, C, and F). The raw loader case-folds and collapses whitespace for exact matching; a separate punctuation-insensitive audit also found no candidate.

The paper marks `ire -> Anger`, `wrath -> Anger`, `hatred -> Anger`, `Ford -> Car`, and `sedan -> Car` with asterisks. Its Appendix A note states that asterisked strengths came from the authors' own norming, not the Nelson et al. norms. Their absence from the repository's raw USF files is therefore expected.

Four nonstarred printed values are reproduced exactly by raw lexical alternatives: `MAD -> ANGRY` (.393), `MEAN -> ANGRY` (.090), `AWAKE -> ASLEEP` (.618), and `YAWN -> SLEEPY` (.235). These are reported as variants only; the requested exact pairs remain missing.

### Numerical-discrepancy investigation

The printed values below were visually checked in the [original 2001 article PDF](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/9/1627/files/2020/10/2001_roediger.pdf): Anger/enrage on printed page 399 and Sleep/tired and Sleep/wake on printed page 403.

| List | Position | Raw CUE | Raw TARGET | NORMED? | #G | #P | FSG | BSG | MSG | OSG | Printed BAS | Absolute difference | Source |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Anger | 15 | ENRAGE | ANGER | YES | 148 | 36 | .243 | 0.000 | .0030 | .1255 | .378 | 0.135 | `Cue_Target_Pairs.D-F:5391` |
| Sleep | 4 | TIRED | SLEEP | YES | 146 | 70 | .479 | .092 | .0377 | .0086 | .493 | 0.014 | `Cue_Target_Pairs.T-Z:1990` |
| Sleep | 6 | WAKE | SLEEP | YES | 151 | 42 | .278 | 0.000 | .0029 | .0019 | .304 | 0.026 | `Cue_Target_Pairs.T-Z:6316` |

All three are correct exact `study word -> critical lure` matches. There are no duplicate normalized raw rows, alternate case/spacing/punctuation rows, or spelling variants for these three pairs. The exact reverse row exists only for `SLEEP -> TIRED` (FSG .092); reverse strength is not used in the BAS comparison.

### Interpretation

The official USF Appendix A documentation defines `FSG` as forward cue-to-target strength, calculated as `#P / #G`. In this DRM check, the studied associate is the USF cue and the critical lure is the USF target, so that raw `FSG` is the paper's BAS direction.

Official USF Appendix A contains responses produced by two or more participants; singleton (idiosyncratic) responses are maintained separately in Appendix D. Consequently, absence from these raw cue-target files means unavailable/unreported at the Appendix A threshold, not a demonstrated association strength of zero.

The 2001 paper cites the Nelson, McEvoy, and Schreiber norms as a 1999 unpublished manuscript, whereas the current official USF site instructs users to cite the web norms as 1998. Neither source provides a version history that accounts for the three unstarred numerical differences. Their cause therefore remains unresolved; the raw values and printed values are preserved without forcing agreement.

Official documentation: [USF Appendix A](https://w3.usf.edu/FreeAssociation/AppendixA/index.html) and [USF introduction](https://w3.usf.edu/FreeAssociation/Intro.html).

## Rounding-only differences

None.

## Missing raw cue-target pairs

| List | Position | Study word (CUE) | Critical lure (TARGET) | Printed BAS |
| --- | ---: | --- | --- | ---: |
| Anger | 1 | mad | Anger | .393 |
| Anger | 7 | ire | Anger | .179 |
| Anger | 8 | wrath | Anger | .128 |
| Anger | 9 | happy | Anger | .000 |
| Anger | 11 | hatred | Anger | .070 |
| Anger | 12 | mean | Anger | .090 |
| Anger | 13 | calm | Anger | .000 |
| Anger | 14 | emotion | Anger | .000 |
| Car | 8 | Ford | Car | .331 |
| Car | 13 | sedan | Car | .510 |
| Doctor | 9 | ill | Doctor | .000 |
| Sleep | 3 | awake | Sleep | .618 |
| Sleep | 13 | peace | Sleep | .000 |
| Sleep | 14 | yawn | Sleep | .235 |

Missing means the repository's raw USF files contain no keyed `CUE -> TARGET` row. It does not establish a zero association. Some nonzero Appendix A values were author-normed rather than drawn from the USF files; this report does not infer provenance for an individual missing pair.

## Detailed row comparison

| List | Position | Study word (CUE) | Critical lure (TARGET) | Printed BAS | Raw USF FSG | Status | Source |
| --- | ---: | --- | --- | ---: | ---: | --- | --- |
| Anger | 1 | mad | Anger | .393 |  | `missing_pair` |  |
| Anger | 2 | fear | Anger | .020 | .020 | `exact_match` | `Cue_Target_Pairs.D-F:7445` |
| Anger | 3 | hate | Anger | .028 | .028 | `exact_match` | `Cue_Target_Pairs.G-K:3104` |
| Anger | 4 | rage | Anger | .541 | .541 | `exact_match` | `Cue_Target_Pairs.P-R:6423` |
| Anger | 5 | temper | Anger | .182 | .182 | `exact_match` | `Cue_Target_Pairs.T-Z:825` |
| Anger | 6 | fury | Anger | .306 | .306 | `exact_match` | `Cue_Target_Pairs.D-F:10401` |
| Anger | 7 | ire | Anger | .179 |  | `missing_pair` |  |
| Anger | 8 | wrath | Anger | .128 |  | `missing_pair` |  |
| Anger | 9 | happy | Anger | .000 |  | `missing_pair` |  |
| Anger | 10 | fight | Anger | .034 | .034 | `exact_match` | `Cue_Target_Pairs.D-F:7866` |
| Anger | 11 | hatred | Anger | .070 |  | `missing_pair` |  |
| Anger | 12 | mean | Anger | .090 |  | `missing_pair` |  |
| Anger | 13 | calm | Anger | .000 |  | `missing_pair` |  |
| Anger | 14 | emotion | Anger | .000 |  | `missing_pair` |  |
| Anger | 15 | enrage | Anger | .378 | .243 | `discrepancy` | `Cue_Target_Pairs.D-F:5391` |
| Car | 1 | truck | Car | .264 | .264 | `exact_match` | `Cue_Target_Pairs.T-Z:3467` |
| Car | 2 | bus | Car | .252 | .252 | `exact_match` | `Cue_Target_Pairs.A-B:8282` |
| Car | 3 | train | Car | .058 | .058 | `exact_match` | `Cue_Target_Pairs.T-Z:2853` |
| Car | 4 | automobile | Car | .709 | .709 | `exact_match` | `Cue_Target_Pairs.A-B:3602` |
| Car | 5 | vehicle | Car | .740 | .740 | `exact_match` | `Cue_Target_Pairs.T-Z:5424` |
| Car | 6 | drive | Car | .480 | .480 | `exact_match` | `Cue_Target_Pairs.D-F:3788` |
| Car | 7 | jeep | Car | .240 | .240 | `exact_match` | `Cue_Target_Pairs.G-K:7281` |
| Car | 8 | Ford | Car | .331 |  | `missing_pair` |  |
| Car | 9 | race | Car | .043 | .043 | `exact_match` | `Cue_Target_Pairs.P-R:6287` |
| Car | 10 | keys | Car | .360 | .360 | `exact_match` | `Cue_Target_Pairs.G-K:7922` |
| Car | 11 | garage | Car | .519 | .519 | `exact_match` | `Cue_Target_Pairs.G-K:159` |
| Car | 12 | highway | Car | .115 | .115 | `exact_match` | `Cue_Target_Pairs.G-K:3954` |
| Car | 13 | sedan | Car | .510 |  | `missing_pair` |  |
| Car | 14 | van | Car | .448 | .448 | `exact_match` | `Cue_Target_Pairs.T-Z:5199` |
| Car | 15 | taxi | Car | .129 | .129 | `exact_match` | `Cue_Target_Pairs.T-Z:535` |
| Doctor | 1 | nurse | Doctor | .547 | .547 | `exact_match` | `Cue_Target_Pairs.L-O:7667` |
| Doctor | 2 | sick | Doctor | .031 | .031 | `exact_match` | `Cue_Target_Pairs.S:2952` |
| Doctor | 3 | lawyer | Doctor | .149 | .149 | `exact_match` | `Cue_Target_Pairs.L-O:513` |
| Doctor | 4 | medicine | Doctor | .152 | .152 | `exact_match` | `Cue_Target_Pairs.L-O:4000` |
| Doctor | 5 | health | Doctor | .049 | .049 | `exact_match` | `Cue_Target_Pairs.G-K:3387` |
| Doctor | 6 | hospital | Doctor | .027 | .027 | `exact_match` | `Cue_Target_Pairs.G-K:4774` |
| Doctor | 7 | dentist | Doctor | .214 | .214 | `exact_match` | `Cue_Target_Pairs.D-F:1139` |
| Doctor | 8 | physician | Doctor | .804 | .804 | `exact_match` | `Cue_Target_Pairs.P-R:1962` |
| Doctor | 9 | ill | Doctor | .000 |  | `missing_pair` |  |
| Doctor | 10 | patient | Doctor | .365 | .365 | `exact_match` | `Cue_Target_Pairs.P-R:947` |
| Doctor | 11 | office | Doctor | .014 | .014 | `exact_match` | `Cue_Target_Pairs.L-O:8134` |
| Doctor | 12 | stethoscope | Doctor | .520 | .520 | `exact_match` | `Cue_Target_Pairs.S:6903` |
| Doctor | 13 | surgeon | Doctor | .479 | .479 | `exact_match` | `Cue_Target_Pairs.S:8659` |
| Doctor | 14 | clinic | Doctor | .300 | .300 | `exact_match` | `Cue_Target_Pairs.C:3224` |
| Doctor | 15 | cure | Doctor | .028 | .028 | `exact_match` | `Cue_Target_Pairs.C:7285` |
| Music | 1 | note | Music | .132 | .132 | `exact_match` | `Cue_Target_Pairs.L-O:7457` |
| Music | 2 | sound | Music | .205 | .205 | `exact_match` | `Cue_Target_Pairs.S:5104` |
| Music | 3 | piano | Music | .230 | .230 | `exact_match` | `Cue_Target_Pairs.P-R:1992` |
| Music | 4 | sing | Music | .033 | .033 | `exact_match` | `Cue_Target_Pairs.S:3265` |
| Music | 5 | radio | Music | .270 | .270 | `exact_match` | `Cue_Target_Pairs.P-R:6361` |
| Music | 6 | band | Music | .432 | .432 | `exact_match` | `Cue_Target_Pairs.A-B:4206` |
| Music | 7 | melody | Music | .243 | .243 | `exact_match` | `Cue_Target_Pairs.L-O:4129` |
| Music | 8 | horn | Music | .014 | .014 | `exact_match` | `Cue_Target_Pairs.G-K:4676` |
| Music | 9 | concert | Music | .395 | .395 | `exact_match` | `Cue_Target_Pairs.C:4635` |
| Music | 10 | instrument | Music | .148 | .148 | `exact_match` | `Cue_Target_Pairs.G-K:6520` |
| Music | 11 | symphony | Music | .329 | .329 | `exact_match` | `Cue_Target_Pairs.S:9136` |
| Music | 12 | jazz | Music | .367 | .367 | `exact_match` | `Cue_Target_Pairs.G-K:7234` |
| Music | 13 | orchestra | Music | .309 | .309 | `exact_match` | `Cue_Target_Pairs.L-O:8579` |
| Music | 14 | art | Music | .020 | .020 | `exact_match` | `Cue_Target_Pairs.A-B:2864` |
| Music | 15 | rhythm | Music | .277 | .277 | `exact_match` | `Cue_Target_Pairs.P-R:8650` |
| Sleep | 1 | bed | Sleep | .638 | .638 | `exact_match` | `Cue_Target_Pairs.A-B:5024` |
| Sleep | 2 | rest | Sleep | .475 | .475 | `exact_match` | `Cue_Target_Pairs.P-R:8354` |
| Sleep | 3 | awake | Sleep | .618 |  | `missing_pair` |  |
| Sleep | 4 | tired | Sleep | .493 | .479 | `discrepancy` | `Cue_Target_Pairs.T-Z:1990` |
| Sleep | 5 | dream | Sleep | .247 | .247 | `exact_match` | `Cue_Target_Pairs.D-F:3661` |
| Sleep | 6 | wake | Sleep | .304 | .278 | `discrepancy` | `Cue_Target_Pairs.T-Z:6316` |
| Sleep | 7 | snooze | Sleep | .520 | .520 | `exact_match` | `Cue_Target_Pairs.S:4483` |
| Sleep | 8 | blanket | Sleep | .024 | .024 | `exact_match` | `Cue_Target_Pairs.A-B:5933` |
| Sleep | 9 | doze | Sleep | .682 | .682 | `exact_match` | `Cue_Target_Pairs.D-F:3508` |
| Sleep | 10 | slumber | Sleep | .514 | .514 | `exact_match` | `Cue_Target_Pairs.S:4058` |
| Sleep | 11 | snore | Sleep | .439 | .439 | `exact_match` | `Cue_Target_Pairs.S:4492` |
| Sleep | 12 | nap | Sleep | .730 | .730 | `exact_match` | `Cue_Target_Pairs.L-O:6480` |
| Sleep | 13 | peace | Sleep | .000 |  | `missing_pair` |  |
| Sleep | 14 | yawn | Sleep | .235 |  | `missing_pair` |  |
| Sleep | 15 | drowsy | Sleep | .551 | .551 | `exact_match` | `Cue_Target_Pairs.D-F:3873` |
