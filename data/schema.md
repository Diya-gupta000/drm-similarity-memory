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

This schema defines structure and validation rules only. It does not contain
real DRM lists, words, association strengths, or an Appendix B schema.
