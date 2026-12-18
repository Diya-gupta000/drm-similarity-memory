# DRM similarity and human memory

This ASI/ISEF project asks which representation of similarity best predicts
published human false-recall and false-recognition rates across the 55
Deese-Roediger-McDermott (DRM) source lists when the memory equation is held fixed.
The primary comparison uses their 51-list complete intersection across all five spaces.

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
and [results](results/recall_cv/README.md). The completed 2025 recognition
comparison uses the same fixed mechanism and shared support; see its section
below. Recall and recognition remain separate continuous outcomes,
evaluated with RMSE, MAE, Pearson correlation, and Spearman correlation.

The project uses exactly five representations: USF backward associative
strength (BAS), TASA LSA, GloVe, bare DistilBERT, and phonological similarity.
Primary BAS scores are the frozen published Appendix A values, including
source-specific norming entries; the acquired raw-USF lookup is separate QC,
not an interchangeable replacement. Orthographic similarity is outside the
approved project scope. A neutral-carrier DistilBERT variant is retained as
resource/QC material, not a sixth primary representation. See
[`docs/similarity_spaces.md`](docs/similarity_spaces.md) for definitions,
coverage, and provenance.
This is a continuous prediction project, not a classification task. An MLP is
not part of the confirmatory model.

The fixed 50/50 similarity-combination study is a completed exploratory
extension using frozen calibrated held-out predictions; see its
[protocol](docs/similarity_combination_protocol.md) and
[final report](results/similarity_combination_week4/final_scientific_report.md).
Learned or optimized weighting remains unimplemented and would require a
separately approved design that preserves the MINERVA-2 mechanism in
`models/SPEC.md`.

The context-length study uses NVIDIA Nemotron 3.5 Lightning (protocol v0.1.1):
51 DRM lists presented in long filler documents of seven lengths (16K to 768K
tokens), with one recall and three recognition probes per document. The
December 8 snapshot has 4,261 validated trials out of 4,284 planned; 23 slots
remain unresolved. Read the
[analysis README](results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/README.md)
and the frozen [v0.1.1 protocol](docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/README.md)
for results and caveats. The analysis reproduces offline from the checked-in
validated receipts, without credentials or live inference:

```sh
.venv/bin/python -m pip install --target /private/tmp/asi-analysis-v011-deps Jinja2==3.1.6 tokenizers==0.22.2
MPLCONFIGDIR=/private/tmp/asi-lightning-mpl PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=/private/tmp/asi-analysis-v011-deps \
  .venv/bin/python results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/analyze_snapshot.py \
  results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/reproduced-output \
  --receipts results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/validated_receipts.json
```

See [`docs/project_plan.md`](docs/project_plan.md) for the analysis boundary
and the completed linear baseline specification, and [`docs/repository_structure.md`](docs/repository_structure.md)
for module responsibilities and implementation status.

## Regenerate the original five-representation release

After installing `requirements.txt` in the repository's virtual environment,
run `python run_all.py`. The command validates the original five-representation
human-release dependencies, regenerates that release's figures and tables in
dependency order, and confirms that `data/v1.0` remains unchanged. It does not
rewrite or validate the later Week 1–4 similarity-combination package. See the
original-release input, output, seed, and interpretation inventory in
[`results/INVENTORY.md`](results/INVENTORY.md), the generated Week 13 summary in
[`results/README.md`](results/README.md), and the separate combination
reproduction instructions in
[`results/similarity_combination_week4/README.md`](results/similarity_combination_week4/README.md).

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

## Completed Task D: list ranking and closed-set lure identification

See [Task D results](results/task_d/TASK_D.md). Run
`.venv/bin/python -m experiments.lure_ranking --output-dir PATH` for an isolated
reproduction. Across-list ranking predicts which lists have higher published
false-recall rates. Closed-set identification instead selects a known published
lure from a fixed candidate vocabulary; it does not predict unrestricted human
intrusions. BAS identification is unavailable because cross-candidate association
scores are missing. Phonological negative held-out correlations primarily reflect
a training-mean fallback, not meaningful inverse prediction.

The [human-arm audit](docs/human_arm_audit.md) records independent reproduction,
source discrepancies, five-space completion status, and limitations. Neither
optional Stadler robustness, representation weighting, nor an LLM behavioral
experiment is a missing required component of the completed human comparison.

## Week 13 headline comparison

Run `.venv/bin/python run_all.py --headline-only` after installing the pinned
requirements to preserve the isolated Week 13 workflow from `origin/main`.
That compatibility path recomputes both finalized CV analyses into the ignored
`.week13-derived/` directory, checks their scientific CSVs and READMEs against
the approved outputs, and regenerates `results/headline_comparison.csv`,
`results/headline_qc.csv`, `results/headline_audit.json`, `results/README.md`,
and `figs/headline_comparison.png`. It preserves both historical CV directories.
`--output-root PATH` and `--work-dir PATH` support isolated headline reproduction.
The standalone presentation command is
`.venv/bin/python -m tools.build_headline_figure`.

See [headline results and reusable paragraph](results/README.md) and
[Week 13 validation](docs/week13_validation.md). Exact PNG reproduction is
verified in the recorded environment with pinned Matplotlib and its bundled
DejaVu Sans font; other library/font versions require a new rendering check.
The optional acquired Stadler dataset is documented but its robustness analysis
has not been run.

## Complete human-arm release reproduction

Run the complete required human-memory package from the repository root:

```bash
.venv/bin/python run_all.py
```

By default, `run_all.py` validates dependencies and regenerates the complete
final inventory in dependency order: representation QC, BAS diagnostics, linear
baselines, recall, recognition, the Week 13 headline, Task D, residual/gist
diagnostics, and the dissociation figure/memo. The established standalone
commands remain available for isolated reproduction:

```bash
.venv/bin/python -m experiments.lure_ranking --output-dir /tmp/task-d-reproduction
.venv/bin/python -m experiments.residual_analysis --item-output /tmp/residual-reproduction/item_level.csv --note-output /tmp/residual-reproduction/residuals.md
.venv/bin/python -m tools.build_dissociation_figure --output-root /tmp/dissociation-reproduction
```

For a one-command isolated check, run
`.venv/bin/python run_all.py --headline-only --compare-supplementary`. This
regenerates **recall, recognition, and Week 13 headline outputs**, then
independently runs **Task D, residual/gist diagnostics, and the dissociation
figure/memo** in the ignored `.week13-derived/supplementary/` directory. It
checks the regenerated scientific artifacts against the approved canonical
files byte-for-byte. Existing generators and frozen scientific methods are
unchanged; Task D's commit-dependent provenance file is retained in the
temporary destination rather than compared as a scientific artifact.

The residual runner reads the previously validated, canonical held-out CV
predictions by design; its saved-prediction provenance and arithmetic checks
are retained. The supplementary commands execute after the core CV
regeneration and headline verification. The canonical supplementary outputs
are **not overwritten**.

Use `--core-only` (an alias of `--headline-only`) to reproduce just the
original recall, recognition and headline package. `--work-dir PATH` changes
the isolated working directory; `--output-root PATH` changes where the Week 13
headline package is written; `--check-only` validates the required inputs and
existing final outputs without regenerating.
For a clean-checkout verification, install the pinned dependencies and run
the complete command above, then run `.venv/bin/python -m pytest -q`.
Byte-identical plot rendering depends on the recorded plotting environment.

See the original dated integrated-release addendum in
[`docs/human_arm_audit.md`](docs/human_arm_audit.md) and its machine-readable
evidence for the verified combined state. The one-command isolated comparison
(`--headline-only --compare-supplementary`) requires its own clean-checkout
execution and verification before being marked validated. Optional Stadler
robustness and other exploratory extensions are not performed by these
commands.

## Completed similarity-combination study

Weeks 1–4 evaluate four prespecified equal-weight averages of calibrated
out-of-fold predictions on the same 51-list support. The study averages
predictions—not raw similarities—and does not tune weights or refit models in
the Week 2 bootstrap. The primary outcome is Chang et al. (2025) `CD_Raw` false
recognition and the secondary outcome is Roediger et al. (2001) false recall.

Start with the [frozen protocol](docs/similarity_combination_protocol.md), the
[Week 1 audit](docs/similarity_combination_week1_audit.md), and the
[Week 4 final report](results/similarity_combination_week4/final_scientific_report.md).
The complete report package, figures, validation table, provenance, and
targeted reproduction command are documented in
[`results/similarity_combination_week4/README.md`](results/similarity_combination_week4/README.md).
This package is intentionally separate from the original `run_all.py` release
and from the NVIDIA context-length study.

## Week 6 approved foil release

The [frozen 51-foil manifest](data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json) and [completion report](data/qc/week6_2026-10-19/final_release_2026-10-21/README.md) preserve joint approval and the revised 9,180-call schedule. After installing the ordinary requirements, run `python tools/verify_week6_release.py` to verify the manifest, approved screening scores, signed source snapshots and unchanged main-branch human files without external search caches or model calls. See the [GitHub submission notes](data/qc/week6_2026-10-19/github_submission_2026-10-21/README.md) for tests and historical replay limitations. This freezes the foils, not final experimental prompts or outcomes.
