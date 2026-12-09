# Proposed amendment decisions

We recommend retaining 60 planned baseline calls. These modules remain optional because the baseline question is limited to one-record lookup and rejection. All input estimates use the baseline prompt overhead of 101 tokens per call. They must be checked on each derivative before approval. Output numbers are reserved capacity and exclude retries.

| Module and disposition | Scientific benefit and limit | Extra calls, input tokens, and output reserve | Validation and compatibility |
| --- | --- | --- | --- |
| A. Defer role swap at 50% | Gives each label both roles in the same length/seed cell. Tests sensitivity to fixed roles at the midpoint, with label and code still traveling together. | 12, 3,841,212 input, 96 reserved output | Check role reversal, one correct record, absence of swapped-out label/code, exact midpoint, hashes and budget. Same template and scoring, new documents kept separate from the baseline. |
| B. Defer second record at 50% | Tests whether changing the query changes which visible code is selected. A midpoint-only contrast with competitor order varying across lengths within seed. | 12, 3,841,212 input, 96 reserved output | Check both unique mappings, original record offset, competitor order, lengths, prompt and answer budgets and both request hashes. Same answer format, different document task, separate results. |
| C. Defer matched distance | Compares 128K/70% with a new 512K placement near 92.5%, holding final-query distance fixed. Depth and preceding filler still differ. | 6, 3,072,606 input, 48 reserved output | Verify exact rendered distance to the first query-label token for both queries, original total length, hashes and label rules. Same template, separate off-grid cell. |
| D. Defer fourth independent block | Adds one replication per cell and broadens filler/identity coverage modestly. It still couples one pair of identities to a seed. | 20, 6,402,020 input, 160 reserved output | Check seed independence, screened labels/codes, all lengths, offsets, role pairing, hashes and budgets. Same factorial layout and scoring. Show original three blocks and the four-block result separately. |

Use the [amendment](../proposed_amendment_2026-11-18.md) for implementation details. No derivative module was generated or approved for collection.
