# Week 9 joined criterion table

`data/criterion.csv` is a tidy per-list integration of the frozen Roediger
et al. (2001) Appendix B and cleaned Chang et al. (2025) criteria. It contains
55 rows, 55 unique canonical list keys, and five numeric criterion columns.
It is stored outside `data/criterion/` because that source directory has a
frozen manifest covering both published CSVs and its README. No source file
or source manifest is modified by the join.

## Prespecified recognition choice

On 2026-09-18, Phoebe explicitly selected `CD_Raw` as the primary 2025
false-recognition criterion before construction of this table. The project
targets per-list false-recognition rate: `CD_Raw` is the direct critical-
distractor acceptance rate without prior recall, making it most directly
comparable to the 2001 false-recognition measure. This choice was not selected
by model performance or outcome-based tuning.

`CD_BiasCorrected` remains unchanged as `false_recognition_bias_corrected` in
`data/criterion/chang_2025.csv`. It is a secondary/robustness measure and is
not copied into the primary `false_recognition_2025` column. Neither measure
is recalculated or combined with the other. The two studies' criteria retain
their distinct study contexts; joining them does not assert identical protocols.

## Exact field mapping

| Output column | Source file | Source column | Meaning and operation |
| --- | --- | --- | --- |
| `list` | `data/v1.0/appendix_b.csv` | `critical_item` | Canonical list identity; trim surrounding whitespace and Unicode case-fold for keyed matching. |
| `false_recall_2001` | `data/v1.0/appendix_b.csv` | `false_recall` | Critical-lure false-recall probability, copied unchanged. |
| `false_recognition_2001` | `data/v1.0/appendix_b.csv` | `false_recognition` | Critical-lure false-recognition probability, copied unchanged. |
| `false_recognition_2025` | `data/criterion/chang_2025.csv` | `false_recognition_raw` (workbook `CD_Raw`) | Recall-unconfounded critical-distractor acceptance rate, copied unchanged. |
| `gist_rating_2025` | `data/criterion/chang_2025.csv` | `mean_gist_strength` (workbook `MGS`) | Mean gist-strength rating on the documented 1–7 scale, copied unchanged. |
| `veridical_recall_2001` | `data/v1.0/appendix_b.csv` | `veridical_recall` | Average probability of recalling studied words, copied unchanged. |

Column order is exactly the order above. Source definitions are documented in
[`data/schema.md`](../data/schema.md), the
[versioned release README](../data/v1.0/README.md), and the
[criterion-source README](../data/criterion/README.md).
The original Chang source is the `data` sheet of
`55 DRM list-Supplementary Material-08-16-24.xlsx`; acquisition provenance is
in [`data/SOURCES.md`](../data/SOURCES.md). The cleaned CSV is authoritative
for this integration; no raw-workbook or trial-level reanalysis is performed.

## List identities, order, and discrepancies

The join reuses the criterion validator's surrounding-whitespace removal and
Unicode case-folding rule. No punctuation removal, internal-space collapse,
alias substitution, spelling correction, stemming, or singular/plural change
is permitted. Both joined sources already have identical lowercase keys:
there are **zero key edits**, no unmatched lists, and no duplicate keys.
Appendix A has title-case labels; comparison to its 55-list set uses the same
normalization without modifying Appendix A. Output order follows frozen
Appendix B row order, not a new alphabetical sort or Chang row positions.

All 275 required criterion values are available and copied as exact source
text. This preserves `.490` and long decimal strings alike, without binary
float reformatting or additional rounding. Decimal parsing is used only for
numeric/range validation. All rates are in [0,1], and gist is in [1,7].
There are zero source-to-output value discrepancies. Different outcome
values across study years are separate criteria, not contradictions to reconcile.

The known Chang studied-word discrepancies remain unchanged: Army position 3
`united sates` / `United States`; Flag position 15 `pennant` / `pendant`;
High position 9 `moon` / `noon`; Lion position 4 `tamber` / `tamer`; Rough
position 11 `ragged` / `rugged` (Chang workbook / verified project list).
These are documented source stimulus discrepancies, not list-key mismatches.
Their underlying causes are not adjudicated here. They do not block copying
published list-level criteria and are not silently corrected.

Stadler's 36-list dataset was inspected but is not an input: the requested
columns draw from 2001 and 2025, and no existing roadmap/schema requires a
1999 field for this table. Its source data and provenance are unchanged.

## Reproduction and validation

```bash
.venv/bin/python -m tools.build_criterion_table
.venv/bin/python -m tools.build_criterion_table --check
.venv/bin/python -m pytest -q
```

The builder verifies the unchanged `data/v1.0/SHA256SUMS` and
`data/criterion/SHA256SUMS` manifests before reading sources. It invokes the
existing complete Appendix A/B and Chang validators, then enforces exact
output schema, 55 canonical unique lists in source order, numeric ranges,
and exact source-to-output equality for each field. `--check` is read-only.
`--output` supports a separate reproduction path but rejects the frozen
source directories. The builder does not import model-fitting code.

Focused tests independently assert the five field mappings; reject swapped
fields, the bias-corrected substitute, missing/duplicate/unknown keys, nulls,
invalid numbers/ranges, precision changes, and wrong row order; exercise
shuffled Chang input and trim/case-fold normalization; and verify byte-identical
reproduction and unchanged frozen-source hashes. No model fitting,
similarity changes, outcome-based tuning, or new estimates are part of this task.
