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

## Approved project scope and primary BAS provenance

Exactly five representations enter the primary human comparison: BAS, TASA LSA,
GloVe, bare DistilBERT, and phonological similarity. Orthographic similarity is
not part of the project. The primary runners use `PublishedBASSpace`, reading
unchanged studied-word-to-lure `bas` from `data/v1.0/appendix_a.csv`.
The `BASSpace` raw-USF implementation below is retained for provenance and QC;
its available exact pairs do not reproduce every published value or cover all
publisher-specific norming entries. These resources must not be conflated or
silently exchanged. See `data/qc/appendixA_bas_crosscheck.md`.

## Space 1: USF BAS audit resource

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

## Space 4: DistilBERT contextual embeddings

Space 4 measures **transformer-derived representational geometry only**. It is
not a test of an LLM's behavioral false memories and remains separate from the
future behavioral arm in `experiments/transformer_comparison.py`.

No transformer was previously approved in the repository. The implementation
therefore fixes the reproducible open-source model
`distilbert/distilbert-base-uncased` at Hugging Face Git revision
`12040accade4e8a0f71eabdb258fecc2e7e948be`. This is an implementation choice,
not a claim that the model is scientifically confirmed or superior. Cache
generation used Transformers 4.57.6 and PyTorch 2.8.0. The model is put in
evaluation mode, gradients are disabled, and no weights are trained or fitted.

The two variants use one extraction rule:

- Primary bare input: the canonical normalized word alone, e.g. `sleep`.
- Prespecified carrier robustness input: exactly `The word is sleep.` using the
  sole fixed template `The word is {normalized_word}.`.
- Representation: final transformer-layer hidden states for only the target
  word tokens. Fast-tokenizer character offsets and the predetermined target
  character span recover those tokens deterministically. Carrier words and
  sentence-level pooling are excluded.
- If a word or multiword item yields multiple WordPiece tokens, their target
  vectors are averaged arithmetically. `[CLS]`, `[SEP]`, padding, punctuation
  outside the target, and every other special/non-target token are excluded.
- Each 768-dimensional pooled float32 vector is L2-normalized at cache load.
  Similarity is the cosine (normalized dot product) of two vectors from the
  same variant. Bare and carrier vectors are stored separately and are never
  averaged, weighted, tuned, or combined.

Bare encoding is permanently the primary Space 4 representation because the
experimental stimuli are isolated words and it adds the fewest semantic
assumptions. The carrier representation is a prespecified robustness analysis.
This designation is not selected or changed using RMSE, human-memory
correlations, false recall, false recognition, or any other outcome.

The DistilBERT model, final-hidden-layer extraction, and equal arithmetic-mean
pooling across target subtokens are fixed reproducible implementation choices
made independently of false-recall and false-recognition outcomes. They are
reasonable choices, but none is claimed to be uniquely scientifically
privileged. Using one prespecified neutral carrier prevents post-hoc template
optimization; it does not establish robustness to every possible contextual
framing.

Canonical coverage is complete in both variants: 779/779 unique vocabulary
items, 825/825 study rows, 55/55 critical lures, and 825/825 DRM study-word/lure
pairs; there are no tokenization failures. Across the 779 within-word
bare/carrier comparisons, cosine similarity has mean 0.688985, median 0.690163,
population SD 0.082687, minimum 0.345878, and maximum 0.941850. Across all 825
canonical DRM pairs, bare and carrier similarity scores have Pearson
correlation 0.720513. These comparison statistics use no recall or recognition
outcomes.

The committed 4,452,882-byte cache contains only the 779 required words in two
`(779, 768)` matrices, not model weights. Its SHA-256 and full extraction
metadata are verified by the loader. Regeneration downloads the pinned model
only into ignored storage and reads only `list`, `position`, and `word` from
Appendix A and `critical_item` from Appendix B:

```bash
.venv/bin/python -m pip install -r requirements-transformer.txt
.venv/bin/python -m tools.cache_transformer_embeddings
```

The authoritative commands and unabridged provenance are in
`data/transformer/README.md` and `data/transformer/metadata.json`. Source-data
validation may inspect outcomes independently; representation construction,
normalization, model/template selection, missing-value handling, coverage, and
primary designation do not.

## Space 5: normalized phoneme edit distance

`PhonologicalSpace` represents each word with the stress-stripped primary
ARPAbet sequence in `data/phonemes.csv`. It computes unit-cost, token-level
Levenshtein distance and maps it to similarity as `1 - d/max(n, m)`, where
`n` and `m` are the two phoneme-sequence lengths. The score is symmetric and
bounded from zero to one. Alternate pronunciations remain recorded in the
source file but are not selected post hoc; the first CMUdict pronunciation is
the prespecified primary form. Missing transcriptions are unscoreable and are
not guessed, composed, or imputed.

Canonical coverage is 820/825 studied-word rows and 55/55 critical lures. The
five unavailable row occurrences are `United States` twice and `Air Force`,
`New York`, and `springy` once each. The reproducible 10-probe nearest-neighbor
face-validity check is logged in `data/qc/phonological_neighbors.md`.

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

## Published BAS for the approved memory baselines

`similarity/published_bas.py:PublishedBASSpace` reads versioned Appendix A `bas`
unchanged, with studied-word -> lure direction. It is labeled Published Roediger
Appendix A BAS and replaces external-USF BAS only in the baseline runner. The
external-USF implementation and existing geometry/QC outputs remain intact.
Its implicit-zero assumption is disputed in `notes/sanity_memo.md`; those
external-USF scores are not inputs to the approved primary baselines.
