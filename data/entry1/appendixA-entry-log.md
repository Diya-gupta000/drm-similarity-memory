# Appendix A first-pass entry log

Source: Roediger, Watson, McDermott, and Gallo (2001), Appendix A, PDF pages
15-21 (printed journal pages 399-405). The authoritative local source and its
checksum are documented in `data/SOURCES.md`.

## Completion status

The Appendix A first pass is complete: 55 DRM lists and 825 studied-word rows,
with exactly 15 positions per list.

The first 20 lists were recorded during the initial entry stage. The remaining
35 lists were transcribed with Codex assistance directly from the verified
Roediger et al. (2001) PDF under project-owner instructions. This log describes
a first-pass transcription and does not imply that a human manually keyed all
825 rows. An independent second entry has not yet been created.

## Transcription notes

- No unresolved source ambiguities remained when the first pass was completed.
- Some BAS values have an asterisk printed immediately after the three-decimal
  value. Because the repository schema defines `bas` as a number, the numeric
  value was entered without the annotation marker (for example, printed
  `.179*` was entered as `.179`). No numerical value was altered.
- Printed `Mean` rows were not entered because the schema defines one row for
  each of the 15 studied-word positions only.

## Validation

- The repository-local pinned Python environment is working, and
  `.venv/bin/python tools/validate.py data/entry1/appendixA.csv` ran
  successfully.
- The repository validator reported:
  `Appendix A validation passed: data/entry1/appendixA.csv`.
- An independent check of the same schema rules found 55 lists, 825 rows,
  exactly 15 unique positions (1-15) per list, numeric BAS/FAS values in
  `[0, 1]`, and no missing list or word fields.
- Five of the newly entered lists were spot-checked across all 15 rows against
  the verified PDF after completion, with no discrepancies found.
