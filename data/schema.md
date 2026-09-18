# Data schema

The repository contains independently entered, reconciled, and verified
transcriptions of Appendices A and B. The authoritative project copies are
`data/verified/appendix_a.csv` and `data/verified/appendix_b.csv`.

## Appendix A

Appendix A contains exactly these fields:

| Field | Type | Missing allowed? | Description |
| --- | --- | --- | --- |
| `list` | text | No | Name that identifies the DRM list. |
| `position` | integer | No | Studied-word position; exactly 1 through 15 within each list. |
| `word` | text | No | Studied word at this position. |
| `bas` | number | No | Backward associative strength, from 0 through 1 inclusive. |
| `fas` | number | No | Forward associative strength, from 0 through 1 inclusive. |

Each DRM list must contain exactly 15 studied words. Positions must be unique
within a list and must be exactly the integers 1 through 15.

Ordinary validation permits a staged subset of complete 15-word lists. When
complete-table validation is requested, Appendix A must contain exactly 55
unique DRM lists and 825 studied-word rows.

## Appendix B

Appendix B contains exactly these fields, normalized from the data matrix in
Roediger, Watson, McDermott, and Gallo (2001):

| Field | Source meaning |
| --- | --- |
| `critical_item` | Nonstudied critical item that identifies the DRM list. |
| `false_recall` | Probability of false recall of the critical item. |
| `false_recognition` | Probability of false recognition of the critical item. |
| `length` | Number of letters in the critical item. |
| `log_frequency` | Log-transformed printed frequency of the critical item. |
| `concreteness` | Source concreteness rating for the critical item. |
| `mean_fas` | Mean forward associative strength from the critical item to its studied words. |
| `mean_bas` | Mean backward associative strength from the studied words to the critical item. |
| `connectivity` | Mean number of associative connections among studied words. |
| `veridical_recall` | Average probability of recalling the studied words. |
| `raw_frequency` | Printed frequency of the critical item per million words. |
| `orthographic_distinctiveness` | Source rating of the critical item's orthographic distinctiveness. |
| `coltheart_n` | Orthographic neighborhood size, also called Coltheart's N. |

`critical_item` must contain nonblank text and must occur only once. The
probability-valued fields are `false_recall`, `false_recognition`, `mean_fas`,
`mean_bas`, and `veridical_recall`; each must be numeric and between 0 and 1
inclusive. In addition, `false_recall` must be between 0.01 and 0.65 inclusive,
matching the published range for the 55 lists.

Every Appendix B field other than `critical_item` is numeric. A populated
numeric field must parse as a number. `concreteness` alone may be missing when
the source reports the rating as unavailable.

The `length` field must be a positive integer, but it is not checked against
the spelling of `critical_item`. The `raw_frequency`, `connectivity`, and
`coltheart_n` fields must be numeric and nonnegative. `concreteness` may be
missing when the source reports it as unavailable, although its column is
still required. No additional value rules are imposed on `log_frequency`,
`concreteness`, or `orthographic_distinctiveness`. In particular,
`connectivity` is an average number of connections rather than a probability
and may be greater than 1.

Ordinary validation permits a staged subset of critical-item rows. When
complete-table validation is requested, Appendix B must contain exactly 55
unique critical-item rows.

This document defines structure and validation rules; the research observations
themselves are stored in the appendix CSV files.

## Published criterion datasets

Additional list-level outcomes used for robustness analyses are stored in
`data/criterion/`. They do not modify or replace the immutable Roediger et al.
(2001) release in `data/v1.0/`.

### Chang et al. (2025)

`data/criterion/chang_2025.csv` has exactly 55 rows and these fields:

| Field | Type and rule |
| --- | --- |
| `source_set` | Nonblank source label: `A`, `B`, `C`, or the source's `A, B, C mean`. |
| `critical_item` | Unique nonblank identifier; must map one-to-one to all 55 verified Appendix A lists after trim/case-fold normalization. |
| `false_recognition_raw` | Nonmissing number from 0 through 1. |
| `false_recognition_bias_corrected` | Nonmissing number from 0 through 1. |
| `mean_gist_strength` | Nonmissing number from 1 through 7. |

The recognition fields are distinct measures and must not be combined.

### Stadler et al. (1999)

`data/criterion/stadler_1999.csv` has exactly 36 unique critical-item rows.
`recall_source_table` identifies Table 1A or 1B and
`recognition_source_table` identifies Table 2A or 2B, with 18 rows from each
half-table. The remaining fields are nonmissing probabilities from 0 through
1: `recall_position_1` through `recall_position_15`, `veridical_recall`,
`false_recall`, `recognition_position_1`, `recognition_position_8`,
`recognition_position_10`, `veridical_recognition`, and `false_recognition`.
All identifiers must be a subset of the verified Appendix A list identifiers
after trim/case-fold normalization.

## Cross-table rules

The Week 9 integrated per-list table is `data/criterion.csv`. Its exact
six-column schema, source mappings, and validation are documented in
[`docs/criterion_table.md`](../docs/criterion_table.md). The primary 2025
recognition column copies Chang `false_recognition_raw` (`CD_Raw`), explicitly
selected by Phoebe on 2026-09-18. Bias-corrected recognition remains a separate
secondary/robustness measure in the unchanged source CSV.

List identifiers are compared after removing surrounding whitespace and
ignoring letter case. Every list entered in Appendix B must have a matching
list in Appendix A. During staged data entry, Appendix A may contain complete
15-word lists that have not yet been entered in Appendix B. Once both tables
are declared complete, every Appendix A list must also appear exactly once in
Appendix B.
