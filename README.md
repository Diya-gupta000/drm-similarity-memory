# DRM similarity and human memory

This ASI/ISEF project asks which representation of similarity best predicts
published human false-recall and false-recognition rates across the 55
Deese-Roediger-McDermott (DRM) lists when the memory equation is held fixed.

## Current scientific scope

The confirmatory analysis uses the verified Roediger et al. (2001) data in
`data/v1.0/`. Each representation supplies 15 similarity values between a
list's nonstudied critical lure and its 15 studied words. The frozen model sums all 15 native similarities and uses a nonnegative-slope
affine calibration. Primary descriptive baselines use shared complete-list
support; secondary baselines use representation-specific complete support. Recall and recognition remain
separate continuous outcomes, evaluated with prespecified RMSE, MAE, Pearson
correlation, and Spearman correlation.

The common representation layer and its first four independently callable
spaces are implemented: USF backward associative strength (BAS), a public
pretrained 300-dimensional TASA LSA space, and GloVe 6B 300d as the primary
static word-embedding space, plus bare and neutral-carrier target-token
DistilBERT embeddings for Space 4. See
[`docs/similarity_spaces.md`](docs/similarity_spaces.md) for directionality,
coverage, provenance, and usage. Later representation stubs remain separate.
This is a continuous prediction project, not a classification task. An MLP is
not part of the confirmatory model.

Similarity weighting and a transformer/LLM behavioral false-memory experiment
are separate exploratory extensions. Neither changes the primary
human-memory question or its fixed equation, and neither is implemented here.

See [`docs/project_plan.md`](docs/project_plan.md) for the analysis boundary
and fixed equation, and [`docs/repository_structure.md`](docs/repository_structure.md)
for module responsibilities and implementation status.

## Data status

- `data/v1.0/` is the immutable, checksum-verifiable release used by analysis.
- `data/criterion/` contains published Chang et al. (2025) and Stadler et al.
  (1999) list-level criterion datasets and their checksum manifest.
- `data/verified/` contains the promoted verified copies.
- `data/embeddings/` contains the compact GloVe artifact and its provenance and
  coverage records.
- `data/transformer/` contains the compact two-variant Space 4 artifact,
  provenance, coverage, and outcome-free geometry comparison.
- `data/bas/` and `data/lsa/` contain compact, provenance-recorded artifacts
  for the implemented BAS and TASA LSA spaces.
- `data/qc/` contains reconciliation and quality-control evidence.
- `data/entry1/`, `data/entry2/`, and `data/raw/` preserve provenance and source
  material; they are not alternate analysis targets.

Regenerate approved descriptive baselines with:
` .venv/bin/python -m experiments.single_space_baselines `
See `docs/single_space_baselines.md`.

## Validate the repository

From the repository root:

```bash
.venv/bin/python -m pytest -q
.venv/bin/python tools/verify_checksums.py data/v1.0/SHA256SUMS
```
