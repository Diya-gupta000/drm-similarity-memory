# Phoneme Preparation QC

## Vocabulary

- Studied-word rows: 825
- Unique studied words: 743
- Critical-lure rows: 55
- Unique critical lures: 55
- Study/lure overlap: 19
- Unique canonical words: 779

The roadmap's 880 count is the 825 studied row occurrences plus 55 lure row
occurrences. Repeated studied words and cross-role overlap reduce this to 779
unique orthographic forms.

## Pronunciation source

- Dictionary: CMU Pronouncing Dictionary, distributed by the Python `cmudict`
  package version 1.1.1
- Notation: ARPAbet, with lexical stress digits 0/1/2 in the raw form
- Primary selection rule: first pronunciation in CMUdict's published order
- Alternate rule: retain every pronunciation in `pronunciation_variants` and
  flag the row as `multiple_pronunciations`
- Lookup normalization: trim surrounding whitespace, collapse whitespace, and
  Unicode-casefold only; no stemming, spelling repair, splitting, or substitution

Full URL, access date, release, and license provenance are in `data/SOURCES.md`.

## Coverage

- Canonical words: 779
- Words with a usable dictionary pronunciation: 775
- Coverage: 99.49%
- Exact single-pronunciation entries: 688
- Words with multiple pronunciations: 74
- Words requiring lookup normalization: 13
- Missing words: 4

## Missing words

| word | is_study_word | is_critical_lure | lookup_form | status |
| --- | --- | --- | --- | --- |
| Air Force | true | false | air force | missing |
| New York | true | false | new york | missing |
| springy | true | false | springy | missing |
| United States | true | false | united states | missing |

No pronunciation has been guessed or generated for these entries.

## Multiple-pronunciation words

| word | pronunciation | pronunciation_variants |
| --- | --- | --- |
| Africa | AE1 F R AH0 K AA0 | AE1 F R AH0 K AA0 \| AE1 F R IH0 K AH0 \| AE1 F ER0 K AH0 |
| American | AH0 M EH1 R AH0 K AH0 N | AH0 M EH1 R AH0 K AH0 N \| AH0 M EH1 R IH0 K AH0 N |
| arachnid | AH0 R AE1 K N AH0 D | AH0 R AE1 K N AH0 D \| ER0 AE1 K N IH0 D |
| Arctic | AA1 R K T IH0 K | AA1 R K T IH0 K \| AA1 R T IH0 K |
| ashes | AE1 SH AH0 Z | AE1 SH AH0 Z \| AE1 SH IH0 Z |
| aunt | AE1 N T | AE1 N T \| AO1 N T |
| automobile | AO1 T AH0 M OW0 B IY2 L | AO1 T AH0 M OW0 B IY2 L \| AO2 T AH0 M OW0 B IY1 L |
| blanket | B L AE1 NG K AH0 T | B L AE1 NG K AH0 T \| B L AE1 NG K IH0 T |
| cabbage | K AE1 B AH0 JH | K AE1 B AH0 JH \| K AE1 B IH0 JH |
| calm | K AA1 M | K AA1 M \| K AA1 L M |
| can | K AE1 N | K AE1 N \| K AH0 N |
| capital | K AE1 P AH0 T AH0 L | K AE1 P AH0 T AH0 L \| K AE1 P IH0 T AH0 L |
| carrots | K AE1 R AH0 T S | K AE1 R AH0 T S \| K EH1 R AH0 T S |
| center | S EH1 N T ER0 | S EH1 N T ER0 \| S EH1 N ER0 |
| citizen | S IH1 T AH0 Z AH0 N | S IH1 T AH0 Z AH0 N \| S IH1 T IH0 Z AH0 N |
| coffee | K AA1 F IY0 | K AA1 F IY0 \| K AO1 F IY0 |
| color | K AH1 L ER0 | K AH1 L ER0 \| K AO1 L ER0 |
| combat | K AA1 M B AE0 T | K AA1 M B AE0 T \| K AH0 M B AE1 T |
| concert | K AA1 N S ER0 T | K AA1 N S ER0 T \| K AH0 N S ER1 T |
| cottage | K AA1 T AH0 JH | K AA1 T AH0 JH \| K AA1 T IH0 JH |
| cotton | K AA1 T AH0 N | K AA1 T AH0 N \| K AO1 T AH0 N |
| county | K AW1 N T IY0 | K AW1 N T IY0 \| K AW1 N IY0 |
| crowded | K R AW1 D AH0 D | K R AW1 D AH0 D \| K R AW1 D IH0 D |
| current | K ER1 AH0 N T | K ER1 AH0 N T \| K ER1 N T \| K AA1 R AH0 N T |
| dentist | D EH1 N T AH0 S T | D EH1 N T AH0 S T \| D EH1 N T IH0 S T \| D EH1 N IH0 S T |
| dictator | D IH0 K T EY1 T ER0 | D IH0 K T EY1 T ER0 \| D IH1 K T EY0 T ER0 |
| difficulty | D IH1 F AH0 K AH0 L T IY0 | D IH1 F AH0 K AH0 L T IY0 \| D IH1 F IH0 K AH2 L T IY0 |
| doctor | D AA1 K T ER0 | D AA1 K T ER0 \| D AO1 K T ER0 |
| emotion | IH0 M OW1 SH AH0 N | IH0 M OW1 SH AH0 N \| IY1 M OW2 SH AH0 N |
| eraser | IH0 R EY1 S ER0 | IH0 R EY1 S ER0 \| IY0 R EY1 S ER0 |
| fire | F AY1 ER0 | F AY1 ER0 \| F AY1 R |
| flour | F L AW1 ER0 | F L AW1 ER0 \| F L AW1 R |
| for | F AO1 R | F AO1 R \| F ER0 \| F R ER0 |
| foreigner | F AO1 R AH0 N ER0 | F AO1 R AH0 N ER0 \| F AA1 R AH0 N ER0 \| F AO1 R N ER0 \| F AA1 R N ER0 |
| galoshes | G AH0 L AA1 SH AH0 Z | G AH0 L AA1 SH AH0 Z \| G AH0 L AA1 SH IH0 Z |
| general | JH EH1 N ER0 AH0 L | JH EH1 N ER0 AH0 L \| JH EH1 N R AH0 L |
| get | G EH1 T | G EH1 T \| G IH1 T |
| good | G UH1 D | G UH1 D \| G IH0 D |
| government | G AH1 V ER0 M AH0 N T | G AH1 V ER0 M AH0 N T \| G AH1 V ER0 N M AH0 N T |
| justice | JH AH1 S T AH0 S | JH AH1 S T AH0 S \| JH AH1 S T IH0 S |
| law | L AO1 | L AO1 \| L AA1 |
| lawyer | L AO1 Y ER0 | L AO1 Y ER0 \| L OY1 ER0 |
| military | M IH1 L AH0 T EH2 R IY0 | M IH1 L AH0 T EH2 R IY0 \| M IH1 L IH0 T EH2 R IY0 |
| narrow | N EH1 R OW0 | N EH1 R OW0 \| N AE1 R OW0 |
| national | N AE1 SH AH0 N AH0 L | N AE1 SH AH0 N AH0 L \| N AE1 SH N AH0 L |
| nice | N AY1 S | N AY1 S \| N IY1 S |
| officer | AO1 F AH0 S ER0 | AO1 F AH0 S ER0 \| AO1 F IH0 S ER0 |
| on | AA1 N | AA1 N \| AO1 N |
| orange | AO1 R AH0 N JH | AO1 R AH0 N JH \| AO1 R IH0 N JH |
| piano | P IY0 AE1 N OW0 | P IY0 AE1 N OW0 \| P IY0 AE1 N AH0 |
| rapid | R AE1 P AH0 D | R AE1 P AH0 D \| R AE1 P IH0 D |
| read | R EH1 D | R EH1 D \| R IY1 D |
| refuse | R AH0 F Y UW1 Z | R AH0 F Y UW1 Z \| R EH1 F Y UW2 Z \| R IH0 F Y UW1 Z |
| sandwich | S AE1 N D W IH0 CH | S AE1 N D W IH0 CH \| S AE1 N W IH0 CH \| S AE1 M W IH0 CH |
| service | S ER1 V AH0 S | S ER1 V AH0 S \| S ER1 V IH0 S |
| sewage | S UW1 AH0 JH | S UW1 AH0 JH \| S UW1 IH0 JH |
| soft | S AA1 F T | S AA1 F T \| S AO1 F T |
| sour | S AW1 ER0 | S AW1 ER0 \| S AW1 R |
| subjects | S AH1 B JH IH0 K T S | S AH1 B JH IH0 K T S \| S AH0 B JH EH1 K T S \| S AH0 B JH EH1 K S |
| summit | S AH1 M AH0 T | S AH1 M AH0 T \| S AH1 M IH0 T |
| supreme | S AH0 P R IY1 M | S AH0 P R IY1 M \| S ER0 P R IY1 M |
| surgeon | S ER1 JH AH0 N | S ER1 JH AH0 N \| S ER1 JH IH0 N |
| syringe | S ER0 IH1 N JH | S ER0 IH1 N JH \| S IH1 R IH0 N JH |
| tarantula | T AH0 R AE1 N CH UW0 L AH0 | T AH0 R AE1 N CH UW0 L AH0 \| T AH0 R AE1 N CH AH0 L AH0 |
| top | T AA1 P | T AA1 P \| T AO1 P |
| trial | T R AY1 AH0 L | T R AY1 AH0 L \| T R AY1 L |
| vehicle | V IY1 HH IH0 K AH0 L | V IY1 HH IH0 K AH0 L \| V IY1 IH0 K AH0 L |
| village | V IH1 L AH0 JH | V IH1 L AH0 JH \| V IH1 L IH0 JH |
| walk | W AO1 K | W AO1 K \| W AA1 K |
| want | W AA1 N T | W AA1 N T \| W AO1 N T |
| whiff | W IH1 F | W IH1 F \| HH W IH1 F |
| whiskey | W IH1 S K IY0 | W IH1 S K IY0 \| HH W IH1 S K IY0 |
| whistle | W IH1 S AH0 L | W IH1 S AH0 L \| HH W IH1 S AH0 L |
| white | W AY1 T | W AY1 T \| HH W AY1 T |

The first listed CMUdict form is stored as the proposed primary pronunciation.
This convention is audit-visible and should be approved before final modeling.

## Normalization exceptions

| word | lookup_form | pronunciation |
| --- | --- | --- |
| Bic | bic | B IH1 K |
| Chicago | chicago | SH AH0 K AA1 G OW2 |
| Cross | cross | K R AO1 S |
| England | england | IH1 NG G L AH0 N D |
| Ford | ford | F AO1 R D |
| France | france | F R AE1 N S |
| George | george | JH AO1 R JH |
| Gulliver | gulliver | G AH1 L IH0 V ER0 |
| John | john | JH AA1 N |
| Jonathan | jonathan | JH AA1 N AH0 TH AH0 N |
| Marines | marines | M ER0 IY1 N Z |
| Mississippi | mississippi | M IH2 S IH0 S IH1 P IY0 |
| Navy | navy | N EY1 V IY0 |

## Stress representation

`pronunciation` and `pronunciation_variants` preserve CMUdict stress digits.
`phonemes_no_stress` removes only terminal ARPAbet stress digits from the
selected primary form. Both are stored so the later similarity model can make
an explicit, prespecified choice; this preparation step does not choose whether
stress contributes to edit distance.

## 30-word manual spot check

An AI-assisted independent dictionary reference check was recorded for
30 words: 25 primary-pronunciation matches and
5 flagged mismatches (83.33% primary
agreement). References were Merriam-Webster (23 rows) and Cambridge Dictionary
(7 rows). This round does **not** establish completion of the roadmap's human
verification requirement; human verification remains pending.

The sample was selected reproducibly with seed 20260906. It stratifies
multi-pronunciation entries, lookup-normalized forms, critical lures, long and
short pronunciations, and seeded random ordinary words; it is not simply the
first 30 words alphabetically.

The five flagged primary mismatches are `Africa`, `Chicago`, `cabbage`,
`cottage`, and `village`:

| Word | Current primary | All stored CMUdict variants | Independent reference | Alternate resolves? | Status |
| --- | --- | --- | --- | --- | --- |
| Africa | `AE1 F R AH0 K AA0` | `AE1 F R AH0 K AA0`; `AE1 F R IH0 K AH0`; `AE1 F ER0 K AH0` | Cambridge `/ˈæf.rɪ.kə/` | Yes: variant 2 | Legitimate retained alternate |
| Chicago | `SH AH0 K AA1 G OW2` | `SH AH0 K AA1 G OW2` | Cambridge `/ʃɪˈkɑː.ɡoʊ/` | No alternate exists | Unresolved cross-dictionary vowel difference; not established as a CMUdict error |
| cabbage | `K AE1 B AH0 JH` | `K AE1 B AH0 JH`; `K AE1 B IH0 JH` | Cambridge `/ˈkæb.ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate |
| cottage | `K AA1 T AH0 JH` | `K AA1 T AH0 JH`; `K AA1 T IH0 JH` | Cambridge `/ˈkɑː.t̬ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate; Cambridge also marks phonetic flapping |
| village | `V IH1 L AH0 JH` | `V IH1 L AH0 JH`; `V IH1 L IH0 JH` | Cambridge `/ˈvɪl.ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate |

Thus, stored alternates resolve four of the five primary mismatches. `Chicago`
remains unresolved because the pinned CMUdict provides only a schwa in the
first syllable while Cambridge gives /ɪ/. The primary selection rule and
`data/phonemes.csv` are unchanged.
