# Appendix B independent-entry reconciliation

## Inputs

- `data/entry1/appendixB.csv`
- `data/entry2/appendixB.csv`
- Source of truth for reconciliation: Roediger, Watson, McDermott, and Gallo (2001), Appendix B, printed page 406.

## Independence checkpoint

The second entry was completed and passed complete-table validation before `data/entry1/appendixB.csv` was inspected. Entry1 and prior Appendix B comparison material were not used during independent entry.

## Initial discrepancies

The initial exact file comparison found zero structural differences and zero cell-level disagreements. Consequently, there were no discrepant values to resolve against the PDF and neither entry required correction.

## Final checks

- `diff -u data/entry1/appendixB.csv data/entry2/appendixB.csv`: no output; files match exactly.
- `.venv/bin/python tools/validate.py data/entry1/appendixB.csv --appendix b --complete-tables`: passed.
- `.venv/bin/python tools/validate.py data/entry2/appendixB.csv --appendix b --complete-tables`: passed.

## Outcome

- Initial discrepancies: 0
- Resolved discrepancies: 0
- Unresolved discrepancies: 0
- Corrections to entry1: 0
- Corrections to entry2 after independent validation: 0
