# Independent replay of the original scores

We opened the SQLite archive read-only and applied a separate implementation of the frozen scoring rules to the raw text. The original score table was used only to check agreement. We verified the 60 distinct planned IDs, their first-dispatch order, the SHA-256 of every exact serialized request, the document hashes extracted from those requests, and both probe payload hashes. We also checked returned model IDs, server/local prompt-token agreement, the eight-token maximum, and the archived truncation and reasoning fields. There were 63 attempts including both probes and one identical retry following a timeout, and no quarantined replies. All 60 terminal experimental responses were HTTP 200. Both archived technical probes passed.

| Metric | Replayed result |
| --- | ---: |
| Planned slots / archived terminal experimental replies | 60 / 60 |
| Output-limit stops | 27 |
| Technically valid replies | 33 |
| Exact present-code success among valid present calls | 11/21 |
| Exact absent rejection among valid absent calls | 5/12 |
| Absent false alarms among valid absent calls | 7/12 |
| Wrong code among valid present calls | 10/21 |
| Exact successes across all planned slots | 16/60 |

All 60 per-slot scored outcomes matched the original score table. A length stop remained a technical exclusion regardless of visible text. There were no empty or malformed normal replies. The frozen eight-token analysis and its denominators remain unchanged. [Executable replay](audit_archive.py) · [Machine-readable receipt](audit_receipt.json)
