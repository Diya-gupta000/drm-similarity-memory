# Appendix B second-entry log

## Source and method

- Source: Roediger, Watson, McDermott, and Gallo (2001), Appendix B, printed page 406.
- All 55 rows and 13 fields were entered independently from the original PDF.
- `data/entry1/appendixB.csv` and prior Appendix B comparison material were not inspected during independent entry.
- The PDF's `n.a.` concreteness value for `command` is represented as an empty CSV field, as permitted by the repository schema for source-unavailable concreteness.

## Ambiguities

- None unresolved during independent entry.

## Independent validation

- `.venv/bin/python tools/validate.py data/entry2/appendixB.csv --appendix b --complete-tables`
- Result: passed before reconciliation.

## Reconciliation

- Entry1 was opened only after the independent entry had been completed and validated.
- Initial comparison found no structural or cell-level discrepancies.
- Both Appendix B files passed complete-table validation after comparison.
