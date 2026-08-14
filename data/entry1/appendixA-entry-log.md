# Appendix A first-pass entry log

Source: Roediger, Watson, McDermott, and Gallo (2001), Appendix A, printed
pages 399-401. This is first-pass entry only.

## Completed lists

Anger, Army, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet,
Chair, Citizen, City, Cold, Command, Cottage, Cup, Doctor, Flag, and Foot.

## Transcription notes

- No values in these 20 lists remained visually ambiguous after checking the
  rendered PDF pages.
- Some BAS values have an asterisk printed immediately after the three-decimal
  value. Because the repository schema defines `bas` as a number, the numeric
  value was entered without the annotation marker (for example, printed
  `.179*` was entered as `.179`). No numerical value was altered.
- Printed `Mean` rows were not entered because the schema defines one row for
  each of the 15 studied-word positions only.

## Validation

- The local Python environment is working, and
  `python3 tools/validate.py data/entry1/appendixA.csv` ran successfully.
- The repository validator reported:
  `Appendix A validation passed: data/entry1/appendixA.csv`.
- An independent check of the same schema rules found 20 lists, 300 rows,
  exactly 15 unique positions (1-15) per list, numeric BAS/FAS values in
  `[0, 1]`, and no missing list or word fields.
- As a transcription consistency check, the computed BAS and FAS means for
  every entered list round to the corresponding `Mean` values printed in
  Appendix A.
