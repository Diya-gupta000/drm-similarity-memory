# DRM similarity and human memory

This ASI/ISEF project asks which representation of similarity best predicts
published human false-recall and false-recognition rates across the 55
Deese-Roediger-McDermott (DRM) lists when the memory equation is held fixed.

## Current scientific scope

The analyses use verified Roediger et al. (2001) stimuli in
`data/v1.0/`, 2001 recall, and the approved Chang et al. (2025) CD_Raw
criterion for the new held-out recognition experiment. Each representation supplies 15 similarity values between a
list's nonstudied critical lure and its 15 studied words. The completed linear
baseline uses A_lr = sum_i s_r(c_l, w_li) with nonnegative-slope affine
calibration. Its results are descriptive/in-sample, not held-out. Primary linear
baselines use shared complete-list support; secondary linear baselines use
representation-specific complete support.

The authoritative MINERVA-2 model for subsequent held-out representation
comparison and weighting analyses is specified in
[`models/SPEC.md`](models/SPEC.md): E_lr = sum_i [s_r(c_l, w_li)]^3.
The five-space cubic false-recall comparison is implemented with shared
leave-one-list-out CV; see [the pre-specified design](docs/recall_cv_design.md)
and [results](results/recall_cv/README.md). Recall and recognition remain separate continuous outcomes,
evaluated with RMSE, MAE, Pearson correlation, and Spearman correlation.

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
human-memory question, and neither is implemented here. The behavioral Qwen
study is specified in the [transformer protocol](docs/transformer_protocol.md),
and its connection to the completed human arm is traced in the
[human-model audit](docs/human_model_audit.md). Future weighting analyses must
preserve the MINERVA-2 mechanism in `models/SPEC.md`.

See [`docs/project_plan.md`](docs/project_plan.md) for the analysis boundary
and the completed linear baseline specification, and [`docs/repository_structure.md`](docs/repository_structure.md)
for module responsibilities and implementation status.

## Regenerate all final results

After installing `requirements.txt` in the repository's virtual environment,
run `python run_all.py`. The command validates all scientific dependencies,
regenerates every finalized figure and table in dependency order, and confirms
that `data/v1.0` remains unchanged. See the complete input, output, seed, and
interpretation inventory in [`results/README.md`](results/README.md).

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

Regenerate the completed linear descriptive/in-sample baselines with:
` .venv/bin/python -m experiments.single_space_baselines `
See `docs/single_space_baselines.md`.

## Validate the repository

From the repository root:

```bash
.venv/bin/python -m pytest -q
.venv/bin/python tools/verify_checksums.py data/v1.0/SHA256SUMS
```

## Week 11 false-recall comparison

Run `.venv/bin/python -m experiments.human_recall`. This regenerates cubic
echo scores, training-only LOOCV predictions, pooled metrics, paired bootstrap
intervals and the results note in `results/recall_cv/`. Use `--output-dir PATH`
for a clean comparison run. RMSE is the primary ranking metric. Recognition
is outside this runner. The Week 11 design finalizes the previously open CV
procedure in SPEC without changing its model or similarity definitions.

## 2025 false-recognition comparison

Run `.venv/bin/python -m experiments.human_recognition`, optionally with
`--output-dir PATH`. It reuses Week 11 support, fixed cubic echoes, training-only
LOOCV and paired bootstrap with prespecified recognition seed 12001.
The criterion is `false_recognition_2025 <- false_recognition_raw <- CD_Raw`;
the historical 2001 baseline and CD_BiasCorrected are not used.
See [design](docs/recognition_cv_design.md),
[results](results/recognition_cv/README.md), and
[reproducibility](results/recognition_cv/reproducibility.md).

## List-level residual diagnostics

Run `.venv/bin/python -m experiments.residual_analysis` to validate and analyze
the saved recall and recognition held-out predictions on their shared 51-list
support. The runner writes `results/item_level.csv` and `notes/residuals.md`,
including deterministic worst-error ranks, training-mean comparisons, verified
2025 gist ratings, and exploratory list-bootstrap intervals. These are
list-level diagnostics for discussion, not participant-level predictions or a
new confirmatory model comparison.
