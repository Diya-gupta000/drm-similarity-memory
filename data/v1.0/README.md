# Verified data release v1.0

Generated 2026-08-23. This directory is the immutable, checksum-verifiable
release of the project's completed Roediger et al. (2001) Appendix A and B
transcriptions. No incomplete Appendix B material is included.

## Files and dimensions

### `appendix_a.csv`

The 55 DRM study lists: 825 studied-word rows, exactly 15 positions per list,
and 55 unique list identifiers. The file is byte-for-byte identical to
`data/verified/appendix_a.csv` (SHA-256
`baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1`).

| Column | Definition |
| --- | --- |
| `list` | Identifier for the DRM list; maps one-to-one, ignoring case, to Appendix B's associated `critical_item`. |
| `position` | Published studied-word position, exactly 1 through 15 within each list. |
| `word` | Studied word at that list and position. |
| `bas` | Published backward associative strength from the studied word to the critical lure. |
| `fas` | Published forward associative strength from the critical lure to the studied word. |

### `appendix_b.csv`

The completed list-level data matrix: 55 rows and 55 unique critical lures,
one per Appendix A list. It is byte-for-byte identical to both independent
entries and `data/verified/appendix_b.csv` (SHA-256
`24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36`).

| Column | Definition |
| --- | --- |
| `critical_item` | Nonstudied critical item (critical lure) associated with the list. |
| `false_recall` | Probability of false recall of the critical item. |
| `false_recognition` | Probability of false recognition of the critical item. |
| `length` | Number of letters in the critical item, as published. |
| `log_frequency` | Published log-transformed printed frequency. |
| `concreteness` | Published concreteness rating; blank for `command`, printed as `n.a.`. |
| `mean_fas` | Mean forward associative strength from the critical item to studied words. |
| `mean_bas` | Mean backward associative strength from studied words to the critical item. |
| `connectivity` | Mean associative connections among studied words. |
| `veridical_recall` | Average probability of recalling studied words. |
| `raw_frequency` | Published critical-item frequency per million words. |
| `orthographic_distinctiveness` | Published orthographic-distinctiveness rating. |
| `coltheart_n` | Published orthographic-neighborhood size (Coltheart's N). |

`SHA256SUMS` covers both CSV files and this README. It excludes itself.

## Authoritative sources

The transcribed tables are Appendices A and B of:

Henry L. Roediger III, Jason M. Watson, Kathleen B. McDermott, and David A.
Gallo (2001), “Factors that determine false recall: A multiple regression
analysis,” *Psychonomic Bulletin & Review*, 8(3), 385-407.
[DOI](https://doi.org/10.3758/BF03196177). Appendix A appears on printed
pages 399-405 and Appendix B on printed page 406. The repository's detailed
source record is `data/SOURCES.md`.

The Appendix A BAS diagnostic also uses Douglas L. Nelson, Cathy L. McEvoy,
and Thomas A. Schreiber's University of South Florida Free Association Norms
(1998), [canonical project site](https://w3.usf.edu/FreeAssociation/) and
[Appendix A](https://w3.usf.edu/FreeAssociation/AppendixA/).

## Transcription, verification, and promotion

Appendix A Entry 1 (`data/entry1/appendixA.csv`) and Entry 2
(`data/entry2/appendix_a.csv`) were transcribed independently. The comparison
aligned rows by (`list`, `position`), validated both complete tables, and
compared all 4,125 cells. The entries were byte-identical, so the verified
copy required no adjudication or value change. See `data/qc/appendixA_diff.md`.

Appendix B Entry 1 (`data/entry1/appendixB.csv`) and Entry 2
(`data/entry2/appendixB.csv`) were committed by different authors on different
dates. The Entry 2 log states that Entry 1 was not inspected until after Entry
2 passed complete validation. All 715 cells matched and the files were
byte-identical. On 2026-08-23, a complete audit compared all 55 rows and 660
data values against the published Appendix B table, with zero discrepancies.
The verified file was then copied byte-for-byte from Entry 1. See
`data/qc/appendixB_diff.md`. Independence is supported by repository history
and the entry log; it was not externally observed.

Thus, source pages are the authority; Entry 1 and Entry 2 are independent
transcriptions; `data/verified/` contains promoted copies only after agreement;
and this directory contains byte-preserving release copies of those verified
files.

## Known discrepancies and provenance limitations

- A diagnostic comparison of five Appendix A lists with current USF raw norms
  found 58 exact BAS matches, 14 unavailable exact pairs, and three numerical
  discrepancies (`Anger`/`enrage`, `Sleep`/`tired`, and `Sleep`/`wake`). The
  published Appendix A values remain authoritative and unchanged. The current
  USF files do not provide version history explaining the three differences.
  See `data/qc/appendix_a_qc.csv` and
  `data/qc/appendixA_bas_crosscheck.md`.
- The authoritative local article PDF documented in `data/SOURCES.md` was not
  available during the 2026-08-23 Appendix B audit. A bibliographically
  identical public copy was used for the complete table audit; its SHA-256 is
  `c7e1f9c3572315428f4553dc614dc601f853a50247e415b6587779fdc56e5580`,
  which differs from the documented local artifact checksum.
- The Appendix A entry log notes that part of Entry 1 was transcribed with
  Codex assistance. Independent Entry 2 and exact comparison provide the
  double-entry check.

## Checksums

The manifest was generated with:

```text
.venv/bin/python tools/verify_checksums.py --write data/v1.0
```

The exact verification command is:

```text
.venv/bin/python tools/verify_checksums.py data/v1.0/SHA256SUMS
```

## Redistribution and licensing

The CSVs transcribe factual tables from a copyrighted journal article. The
repository does not contain an explicit license grant from the article's
publisher or authors for these transcriptions. They are preserved for
research reproducibility; downstream users are responsible for determining
whether their use and redistribution are permitted. The USF norms are used
only as a diagnostic source and are not redistributed in this versioned
directory.
