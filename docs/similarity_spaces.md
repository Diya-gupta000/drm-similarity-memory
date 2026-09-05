# Similarity spaces

`similarity/` is the repository's common similarity-space layer. Every space
implements `SimilaritySpace` and exposes:

```python
similarity(word_a, word_b)
coverage_report()
```

For a directional representation, the common argument order is
`similarity(cue, response)`. DRM BAS therefore uses
`similarity(studied_word, critical_lure)`. Symmetric spaces such as LSA cosine
are unaffected by argument order. Spaces remain independent; this layer does
not aggregate scores, fit weights, inspect memory outcomes, or call the
global-matching model.

Normalization is limited to trimming, Unicode case-folding, and collapsing
internal whitespace. There is no stemming, phrase composition, synonym
substitution, supervised learning, or missing-value imputation.

## Space 1: USF BAS

`BASSpace` uses the acquired University of South Florida Free Association
Norms. It looks up the directional USF forward strength
`studied_word -> critical_lure`; that value is the DRM list's backward
associative strength (BAS). It does not reverse, average, or symmetrize the
association.

USF records list responses produced for a normed cue. Therefore an absent
cue-target record is zero only when the studied word is present as a normed
cue. A studied word absent from the cue vocabulary is unscoreable. No published
Appendix A value is overwritten, and Appendix A is used only to select the
canonical DRM pairs and their order.

The committed cache was derived by:

```bash
.venv/bin/python -m tools.cache_bas_space
```

Its canonical coverage is 723/825 studied-word rows and 55/55 critical lures:
416 exact cue-target records, 307 implicit zeros from normed cues, and 102
unavailable cues. Exact source checksums and the missing-pair policy are in
`data/bas/metadata.json`.

## Space 2: TASA LSA (300 dimensions)

`LSASpace` uses the legitimate public pretrained TASA English LSA space made
available by Fritz Günther and described in Günther, Dudschig, and Kaup (2015),
“LSAfun—An R package for computations based on Latent Semantic Analysis,”
*Behavior Research Methods*, 47, 930–944,
https://doi.org/10.3758/s13428-014-0529-0.

The provider describes this as a 300-dimensional LSA space built from 37,651
TASA documents with vectors for 92,393 words. Similarity is cosine similarity
between the original pretrained word vectors. This is actual pretrained LSA;
the predetermined “LSA-family stand-in” fallback was not used.

The provider warns that calculations in this TASA space do not necessarily
reproduce values from the historical LSA website because different parameter
settings were used to construct the space.

The original `TASA.rda` is downloaded into ignored cache storage, checksum
verified, and reduced only to the canonical DRM vocabulary:

```bash
.venv/bin/python -m tools.download_lsa
.venv/bin/python -m tools.cache_lsa_space
```

Coverage is 821/825 studied-word rows and 55/55 lures. The unavailable rows are
`United States` in the Army and Citizen lists, `Air Force` in Army, and
`New York` in City. The implementation does not synthesize phrase vectors.

## Space 3: GloVe 6B 300d

`GloVeSpace` is the single primary static word-embedding representation. It
uses Stanford's `glove.6B.300d.txt` release (Wikipedia 2014 + Gigaword 5) and
computes cosine similarity between the original fixed, context-independent
word vectors. It does not aggregate across list positions.

Lookup tries the source token exactly and then Unicode `casefold()` only.
Exact, normalized, and unavailable matches remain distinct. Missing tokens
raise `UnscorablePairError`; zero-norm or non-finite cached vectors invalidate
the cache. No phrase composition, zero/random vectors, cross-model fallback,
or other imputation is used.

The full archive remains in ignored cache storage. The implementation verifies
the SHA-256 of the committed 776-token DRM subset against its metadata. Source
URLs, source-artifact checksums, extraction details, cache checksums, and the
vocabulary procedure are recorded in `data/embeddings/README.md` and
`data/embeddings/metadata.json`.

GloVe was selected in advance as a widely used pretrained static distributional
baseline with the same dimensionality as the LSA comparison. This
choice was independent of false-recall and false-recognition performance; the
outcome values are not used for embedding selection, vocabulary construction,
normalization, vector preparation, similarity scoring, or coverage decisions.
Independent source-data validation still validates the complete Appendix B
table, including its outcome columns.

Canonical coverage is 821/825 studied-word rows and 55/55 critical lures. The
four unavailable rows are `United States` (Army position 3 and Citizen position
1), `Air Force` (Army position 5), and `New York` (City position 8).

## Coverage command

Run any implemented space or all of them without invoking the memory model:

```bash
.venv/bin/python -m tools.report_space_coverage all
```

The JSON report names every unavailable studied-word row and critical lure.

## Pretrained-LSA resource search (2026-08-28)

The search checked resources explicitly advertised as LSA rather than treating
generic embeddings as interchangeable:

- Günther's downloadable semantic spaces: the public TASA 300d LSA artifact
  was directly obtainable and selected.
- The LSAfun package/paper: documents construction and use, while the separate
  TASA artifact supplies the pretrained vectors.
- Indra: advertises hosted prebuilt LSA models, but is a service rather than a
  frozen vector artifact selected for this repository.
- Psychometrica conText: its pretrained semantic-space files require a paid
  redistribution license and were excluded.
- The `lsa` R and `latent-semantic-analysis` Python packages: provide training
  implementations, not an appropriate public pretrained English vector set.

Because the public TASA artifact was both downloadable and documented, the
fallback corpus construction was neither needed nor implemented.
