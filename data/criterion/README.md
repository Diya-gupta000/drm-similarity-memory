# Published criterion datasets

This directory stores list-level human-memory criteria from published DRM
norming studies. It is separate from the immutable Roediger et al. (2001)
release in `data/v1.0/`.

## `chang_2025.csv`

The authoritative source is sheet `data` in
`55 DRM list-Supplementary Material-08-16-24.xlsx`, downloaded from the
authors' OSF project. The CSV contains one row for each of the 55 canonical
DRM lists and exactly these fields:

| Field | Source column | Meaning |
| --- | --- | --- |
| `source_set` | `set` | Authors' set label, preserved verbatim. The `king` row is labeled `A, B, C mean` in the source. |
| `critical_item` | `list` | Critical distractor/list identifier. |
| `false_recognition_raw` | `CD_Raw` | Raw acceptance rate for the critical distractor without prior recall. |
| `false_recognition_bias_corrected` | `CD_BiasCorrected` | Bias-corrected acceptance rate for the critical distractor without prior recall. |
| `mean_gist_strength` | `MGS` | Mean gist-strength rating on the authors' 1-7 scale. |

No numeric transformation was applied. The CSV stores the numeric cell values
from the source workbook. Identifiers were checked against
`data/verified/appendix_a.csv` using only surrounding-whitespace removal and
Unicode case-folding; all 55 matched.

The source workbook's `T1`-`T15` columns contain five spellings that differ
from the project's verified Roediger et al. lists:

| List | Position | Chang workbook | Verified project list |
| --- | ---: | --- | --- |
| `army` | 3 | `united sates` | `United States` |
| `flag` | 15 | `pennant` | `pendant` |
| `high` | 9 | `moon` | `noon` |
| `lion` | 4 | `tamber` | `tamer` |
| `rough` | 11 | `ragged` | `rugged` |

Neither source was changed. These studied-word discrepancies do not affect the
list-level fields imported here because those fields are copied directly from
the workbook by critical-item row rather than recalculated from `T1`-`T15`.

## `stadler_1999.csv`

The authoritative source is Stadler, Roediger, and McDermott (1999), Tables
1A, 1B, 2A, and 2B. Each of the 36 list rows contains every numerical entry
published in those tables: recall proportions at Positions 1-15, mean
veridical recall (`M`), false recall of the critical target (`T`), recognition
proportions at Positions 1, 8, and 10, mean veridical recognition (`M`), and
false recognition of the critical target (`T`). The two source-table columns
record which ranked half-table supplied each row.

The paper prints whole-number percentages. Each published integer was divided
by 100 to make an exact probability-format conversion consistent with the
project schema; no interpolation, graph reading, or secondary data was used.
For example, printed `65` is stored as `0.65`, and printed `100` as `1.00`.

All 36 critical-target names match canonical project list identifiers after
surrounding-whitespace removal and case-folding. There are no unmatched or
differently named Stadler lists. Source asterisks are footnote markers, not
part of the identifiers. In particular, the paper states that the printed
recognition value for BREAD Position 8 is the authors' estimate after `FLOUR`
was misspelled on the test; this repository preserves the published `44`
(`0.44`) and performs no new estimation. The printed Table 2B mean for
Position 8 (`66`) instead reflects the observed misspelling response (`1`), as
confirmed by the footnote: averaging the displayed list rows gives `68.5`,
whereas substituting the observed `1` gives `66.1`. Both the displayed row and
the authors' printed mean are therefore internally explainable without
altering either value; aggregate mean rows are not criterion-list observations
and are not included in the CSV.

## Validation

```text
.venv/bin/python tools/validate_criterion.py data/criterion/chang_2025.csv --dataset chang
.venv/bin/python tools/validate_criterion.py data/criterion/stadler_1999.csv --dataset stadler
.venv/bin/python tools/verify_checksums.py data/criterion/SHA256SUMS
```

`SHA256SUMS` covers this README and both CSV files. It excludes itself.
