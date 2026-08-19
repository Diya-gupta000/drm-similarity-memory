# Data schema

No scientific data is stored in this repository yet.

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

The `length` field must be a positive integer, but it is not checked against
the spelling of `critical_item`. The `raw_frequency`, `connectivity`, and
`coltheart_n` fields must be numeric and nonnegative. `concreteness` may be
missing when the source reports it as unavailable, although its column is
still required. No additional value rules are imposed on `log_frequency`,
`concreteness`, or `orthographic_distinctiveness`. In particular,
`connectivity` is an average number of connections rather than a probability
and may be greater than 1.

This schema defines structure and validation rules only. It contains no real
DRM lists, words, association strengths, recall measurements, or recognition
measurements.

## Cross-table rules

List identifiers are compared after removing surrounding whitespace and
ignoring letter case. Every list entered in Appendix B must have a matching
list in Appendix A. During staged data entry, Appendix A may contain complete
15-word lists that have not yet been entered in Appendix B. Once both tables
are declared complete, every Appendix A list must also appear exactly once in
Appendix B.
