# Appendix A independent-entry comparison

## Comparison rules

- Rows align on the schema-defined composite key (`list`, `position`).
- Surrounding whitespace is stripped from text for comparison; all other text differences, including case and punctuation, are significant.
- Numeric fields are compared by exact numeric value without an approximate tolerance.
- Reported disagreeing values preserve the original CSV text and are shown as JSON strings.
- Missing/extra rows and duplicate keys are structural discrepancies, not cell-level disagreements.
- Rows with duplicate keys are not compared automatically.
- Both inputs must pass complete Appendix A validation before the files can be declared a match.

## Inputs

- Entry 1: `data/entry1/appendixA.csv`
- Entry 2: `data/entry2/appendix_a.csv`

## Summary

- Total rows in entry1: 825
- Total rows in entry2: 825
- Rows compared by (`list`, `position`): 825
- Total field comparisons: 4125
- Cell-level disagreements: 0
  - Word/spelling differences: 0
  - BAS differences: 0
  - FAS differences: 0
- Structural discrepancies: 0
  - Missing or extra rows: 0
  - Rows missing from entry1: 0
  - Rows missing from entry2: 0
  - Duplicate keys in entry1: 0
  - Duplicate keys in entry2: 0
- Input validation failures: 0

**Result: The files match exactly under the comparison rules.**

## Input validation

Both inputs passed complete Appendix A validation.

## Provenance

- Entry 1 and Entry 2 were transcribed independently.
- Entry 2 was completed without consulting Entry 1.
- Each entry contains 55 lists x 15 study words (825 rows).
- All five schema fields were compared for every aligned row (4,125 field comparisons).
- Zero discrepancies were found, so no reconciliation corrections were necessary.
- The verified dataset was created only after the independent comparison was complete.

## Structural discrepancies

None.

## Cell-level disagreements

None.

## PDF adjudication and resolution

None required: the independent entries contain no cell-level disagreements.
