# Appendix B independent-entry reconciliation

## Inputs and comparison rules

- Entry 1: `data/entry1/appendixB.csv`
- Entry 2: `data/entry2/appendixB.csv`
- Source: Roediger, Watson, McDermott, and Gallo (2001), Appendix B,
  printed page 406.
- Rows align on `critical_item`; identifiers are compared after trimming and
  case-folding. Every original cell string is then compared field by field.
- Both inputs must pass complete Appendix B validation before promotion.

## Independence evidence

Repository history records Entry 1 in commit `989dc40` (author Diya Gupta,
2026-08-19) and Entry 2 in commit `ca27ef2` (author Phoebe Lee,
2026-08-21). The Entry 2 log states that all 55 rows and 13 fields were entered
from the original PDF without inspecting Entry 1, and that complete-table
validation passed before reconciliation. This is documentary evidence of
independence; it is not an externally observed data-entry audit.

## Comparison results

- Rows in Entry 1: 55
- Rows in Entry 2: 55
- Unique critical items in each entry: 55
- Rows aligned: 55
- Data fields compared per row: 13 (including `critical_item`)
- Total cell comparisons: 715
- Structural discrepancies: 0
- Cell-level discrepancies: 0
- Missing or duplicate records: 0
- Validation failures: 0

The files are byte-identical (SHA-256
`24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36`).
No reconciliation corrections were required.

## Complete source audit

On 2026-08-23, all 55 rows and all 12 data values following each critical
item (660 values) were compared with the published Appendix B table. Numeric
values were compared exactly as decimals. The source's `n.a.` concreteness
value for `command` was compared with the schema-permitted empty CSV cell.
No discrepancy was found. A rendered image of the page was also inspected to
confirm the table layout and extraction.

The audit used the public article copy at
https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/9/1627/files/2020/10/2001_roediger.pdf
(downloaded SHA-256
`c7e1f9c3572315428f4553dc614dc601f853a50247e415b6587779fdc56e5580`).
This public copy is bibliographically identical but bytewise different from
the previously documented local authoritative PDF, which was unavailable at
audit time. Because the full published table and every value were legible,
this does not limit the value audit; it does limit confirmation that the
unavailable local PDF is the exact same digital artifact.

## Appendix A relationship and promotion

After trimming and case-folding, the 55 `critical_item` values form exactly
the same set as the 55 `list` identifiers in verified Appendix A. The mapping
is one-to-one with no collisions or unmatched identifiers. The published
heading calls this column “Critical Item,” and the table title describes the
rows as lists and their associated critical items; it is therefore the
authoritative lure field.

With all gates passed, `data/verified/appendix_b.csv` was copied byte-for-byte
from Entry 1. Entry 2 would produce the same verified file.
