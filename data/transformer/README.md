# Space 4: frozen DistilBERT embeddings

This directory contains the minimal offline artifact for the fourth DRM
similarity space. It contains no pretrained model weights.

## Model and extraction provenance

No approved transformer model was present in the repository before Space 4 was
implemented. The selected implementation model is
`distilbert/distilbert-base-uncased`, pinned to Hugging Face repository revision
`12040accade4e8a0f71eabdb258fecc2e7e948be`. This reasonable public model choice
is not scientifically confirmed and was not selected using DRM outcomes.
Generation used `transformers==4.57.6` and `torch==2.8.0`.

For every canonical normalized word, the frozen model's final hidden layer is
used. Bare input is only the word (`sleep`). Carrier input uses the single fixed
template `The word is {normalized_word}.` (`The word is sleep.`). The target is
recovered from fast-tokenizer offset mappings by intersection with its known
character span. Special tokens are excluded. Only target tokens are retained;
carrier-token and sentence-level pooling are never used. Multiple target
WordPieces—including those produced by multiword entries—are combined by their
arithmetic mean. The resulting 768-dimensional vector is stored as float32 and
L2-normalized when loaded, making similarity the normalized dot product.

The same rule applies to studied words and critical lures. Bare and carrier
vectors are stored separately. There is no combination, representation
weighting, carrier optimization, fitting, imputation, or outcome-dependent
choice.

## Primary and robustness roles

Bare words are fixed as the primary representation because the experimental
stimuli are isolated words and bare encoding introduces the fewest extra
semantic assumptions. The neutral carrier is a prespecified robustness check.
This designation cannot change based on RMSE, false-recall or
false-recognition correlations, or other performance results.

The DistilBERT model, final-hidden-layer extraction, and equal arithmetic-mean
pooling across target subtokens are fixed reproducible implementation choices
made independently of false-recall and false-recognition outcomes. They are
reasonable, but are not claimed to be uniquely scientifically privileged. The
single prespecified carrier phrase prevents post-hoc template optimization; it
does not establish robustness to every possible contextual framing.

## Reproduction and outcome isolation

Install the generation-only dependencies and run:

```bash
.venv/bin/python -m pip install -r requirements-transformer.txt
.venv/bin/python -m tools.cache_transformer_embeddings
```

The pinned model snapshot is downloaded to gitignored
`data/transformer/.cache/`. The generator reads only `list`, `position`, and
`word` from `data/v1.0/appendix_a.csv`, and only `critical_item` from
`data/v1.0/appendix_b.csv`. It never reads false recall, false recognition, or
any other outcome for vocabulary, extraction, normalization, failure handling,
coverage, variant comparison, or primary selection. Full source validation is
an independent step.

`required_vectors.npz` stores the sorted 779-word vocabulary and separate bare
and carrier float32 matrices, each shape `(779, 768)`. It is 4,452,882 bytes and
has SHA-256 `85f451acddc935b4a81a42d2cfb75bad7ffc66e922f1a6dd869c6349f5e48be1`.
`coverage.csv` records every source row's original identity, normalized word,
variant status, target-token count, and any explicit tokenization error. Its
SHA-256 is `00ed938408f29a3215d2a175eb282eb1d76b90de91191f066e9a5889981b6913`.
`agreement.csv` reports the bare/carrier cosine for each of the 779 words; its
SHA-256 is `ec82fda3e010e36fc5380aebb4995805616fe6e4ddc80319fa8043de900ce0a9`.
The loader validates the vector cache against `metadata.json`.

## Coverage and context comparison

Both variants represent all 779 unique vocabulary items, all 825 study rows,
all 55 critical lures, and all 825 canonical study-word/lure pairs. Neither has
a tokenization failure.

The outcome-free within-word bare/carrier cosine distribution over 779 words
has mean 0.688985, median 0.690163, population SD 0.082687, minimum 0.345878,
and maximum 0.941850. Pearson correlation between the two complete sets of 825
DRM pairwise similarities is 0.720513.
