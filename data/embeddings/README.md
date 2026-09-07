# Static embeddings: GloVe 6B 300d

This directory contains the deterministic coverage report and compact vector
subset required by data v1.0. It does not contain the full pretrained model.

## Precisely selected model

- Model: `glove.6B.300d` (the `glove.6B.300d.txt` member of `glove.6B.zip`)
- Dimensions: 300
- Training data described by the publisher: Wikipedia 2014 + Gigaword 5,
  6 billion tokens, 400,000-token uncased vocabulary
- Official page: https://nlp.stanford.edu/projects/glove/
- Official archive URL: https://nlp.stanford.edu/data/glove.6B.zip
- Download date: 2026-08-23
- Archive SHA-256 observed after download:
  `617afb2fe6cbd085c235baf7a465b96f4112bd7f7ccb2b2cbd649fed9cbcf2fb`
- Extracted `glove.6B.300d.txt` SHA-256:
  `91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed`
- Terms: Stanford makes the pretrained vectors available under the Open Data
  Commons [Public Domain Dedication and License 1.0](https://opendatacommons.org/licenses/pddl/1.0/).

This model is the single primary static word-embedding space. It was selected
as a fixed, widely used pretrained distributional semantic baseline with one
context-independent vector per token and the same 300-dimensional scale as the
LSA comparison. The choice was made independently of false-recall and
false-recognition performance. Outcome values are not used for embedding
selection, vocabulary construction, normalization, vector preparation,
similarity scoring, or coverage decisions.

Stanford does not publish an authoritative checksum next to this archive.
Therefore the initial download cannot be checked against an independently
published digest. The downloader records the locally observed, non-publisher-
issued SHA-256, accepts an `--expected-sha256` value, and enforces it on later
or independently supplied copies. This provenance limitation is explicit
rather than presenting a community-known or self-computed checksum as
authoritative.

## Reproduction

The full archive and extracted text file live under `data/embeddings/.cache/`,
which is gitignored. The downloader skips an existing archive, extracts only
the selected 300-dimensional member when needed, and validates a supplied
archive digest:

```text
.venv/bin/python tools/download_embeddings.py \
  --expected-sha256 617afb2fe6cbd085c235baf7a465b96f4112bd7f7ccb2b2cbd649fed9cbcf2fb
```

Generate the committed subset and reports with:

```text
.venv/bin/python tools/cache_embeddings.py
```

The cache command reads only the `list`, `position`, and `word` columns from
`data/v1.0/appendix_a.csv` and only the `critical_item` column from
`data/v1.0/appendix_b.csv`. It requires exactly 825 studied-word rows, 55 lure
rows, and a one-to-one relationship between the 55 lures and 55 Appendix A
list IDs. Complete source-data validation, including validation of outcome
columns, is an independent repository step and is not part of GloVe vocabulary
construction.

## Token policy and coverage

The explicit minimal lookup policy is: try the source token byte-for-byte;
if absent, try Unicode `casefold()` only. Whitespace, punctuation, morphology,
and multiword expressions are not changed or split. No vector is synthesized,
averaged, substituted, or imputed for an OOV token.

An **exact match** means the source token itself is a cache key. A
**normalized match** means the source token is absent but its Unicode-casefolded
form is a cache key. **Unavailable/OOV** means neither key exists. These
categories are mutually exclusive, and a normalized match is never counted as
exact. A zero-norm vector is invalid cache data rather than a usable or imputed
representation.

`coverage.csv` retains each source row's type, list, studied-word position,
original token, selected lookup token, and match type. Repeated spellings keep
separate rows and their original list/position identity.

Coverage for the release model is:

- Rows: 876/880 covered (859 exact, 17 normalized, 4 OOV)
- Unique source tokens: 776/779 covered (760 exact, 16 normalized, 3 OOV)
- OOV row tokens: `United States` twice, `Air Force`, and `New York`
- Unique OOV tokens: `United States`, `Air Force`, and `New York`

The 17 normalized rows are capitalization-only matches: `Navy`, `Marines`,
`Ford`, `American` (two rows), `France`, `Chicago`, `Arctic`, `England`,
`George`, `Africa`, `John`, `Bic`, `Cross`, `Mississippi`, `Jonathan`, and
`Gulliver`.

## Compact cache

`required_vectors.npz` stores 776 unique lookup tokens and a float32 matrix of
shape `(776, 300)`. Every element was parsed as numeric and checked finite.
This small derived subset is committed because the publisher explicitly makes
the pretrained vectors available under PDDL 1.0. `metadata.json` records the
model and file digest, dimensionality, normalization policy, both source-data
checksums, creation date and command, coverage counts, cache shape and dtype,
and the finite-value check.

The committed cache SHA-256 is
`9188e4f4063d2274c37cb834b4796ec4dec02113ca456e80afc80ee70da2022c`;
the committed coverage CSV SHA-256 is
`8d0995922a214c43bb9691568b00a8e8712281a01e67c4d1eef975dd81f03514`.
