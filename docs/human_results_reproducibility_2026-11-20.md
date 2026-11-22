# Human-results reproducibility and figure audit — 2026-11-20

## Status

**PASS.** The approved five-representation leave-one-list-out analyses reproduced
for Roediger et al. (2001) immediate false recall and Chang et al. (2025)
recall-unconfounded false recognition. The final benchmark-inclusive PNG and SVG
were regenerated from their serialized source table, visually checked, and
reproduced exactly in an isolated detached worktree. Historical result directories
were not used as destinations and were not changed.

## Exact reproduction command

From `/Users/diyagupta/Documents/ASI/drm-similarity-memory`:

```bash
.venv/bin/python -m tools.reproduce_human_results \
  --output-root output/human_results_reproducibility_2026-11-20
```

The destination must not already exist. The driver runs the existing
`experiments.human_recall` and `experiments.human_recognition` entry points into
`fresh/`, invokes the existing deep-trace headline audit, independently rebuilds
every fold fit, compares approved artifacts, and builds the final figure.

## Sources and specification

- Research plan and fixed model: `docs/project_plan.md`, `models/SPEC.md`.
- Prespecified analyses: `docs/recall_cv_design.md`,
  `docs/recognition_cv_design.md`.
- Stimuli and outcomes: `data/v1.0/appendix_a.csv`,
  `data/v1.0/appendix_b.csv`, `data/criterion.csv`, and
  `data/criterion/chang_2025.csv`. Recall is frozen Appendix B `false_recall`;
  recognition is Chang `false_recognition_raw` (`CD_Raw`), copied exactly to
  `false_recognition_2025`.
- Representations: published Appendix A studied-word-to-lure BAS;
  pretrained 300-dimensional TASA LSA; `glove.6B.300d`; bare
  `distilbert/distilbert-base-uncased` at revision
  `12040accade4e8a0f71eabdb258fecc2e7e948be` using mean final-layer target
  subword vectors; and CMUdict phonemes with normalized unit-cost phoneme
  Levenshtein similarity. The versioned metadata and compact vector caches under
  `data/lsa/`, `data/embeddings/`, and `data/transformer/`, plus
  `data/phonemes.csv`, passed the runners' checksum checks.
- Reference outputs: `results/recall_cv/` and `results/recognition_cv/`.

All five spaces used the same signed cubic echo, `E = sum_i s_i^3`, over exactly
15 positions and the same dynamically derived 51-list complete intersection.
Army, Citizen, City, and Rubber were excluded because at least one representation
was incomplete; no outcome determined support.

## Reproduction and leakage checks

Each outcome produced 255 rows: 51 sorted held-out lists × five spaces. Every
list was held out once per space, every fold used the other 50 lists, and all
510 rows across the two outcomes were independently refitted from source scores
and outcomes. Intercepts, nonnegative slopes, and predictions agreed within
`rtol = 0`, `atol = 1e-15`; the largest recorded absolute difference was no
greater than that tolerance. The independent fold-specific benchmark was the
mean of the same 50 training outcomes, never the held-out outcome.

The regenerated fold predictions, model metrics, bootstrap intervals, paired
comparisons, support tables, list scores, and generated READMEs were all
byte-identical to their approved references: **14/14 artifacts**, with maximum
numeric difference zero. The current-run provenance JSON files correctly differ
from their historical counterparts in commit and code-hash inventory only; the
canonical provenance was created at an older commit, whereas this run records
`def6870a28dd2d49d9830af0671465d3455cd2fa` and current tools. This expected
provenance difference does not alter any scientific table.

Recall used 10,000 paired list resamples with seed 11001; recognition used seed
12001. All intervals are 95% percentile intervals conditional on completed
out-of-fold predictions, with no calibration refitting.

## Five-representation results

| Outcome | Rank order by pooled held-out RMSE (lower is better) | Best estimate (95% CI) | LOO training-mean RMSE (95% CI) |
| --- | --- | --- | --- |
| 2001 false recall | BAS, phonological, GloVe, bare DistilBERT, TASA LSA | BAS: 0.152068 [0.128217, 0.175464] | 0.190783 [0.165469, 0.214072] |
| 2025 false recognition | bare DistilBERT, BAS, GloVe, TASA LSA, phonological | DistilBERT: 0.111217 [0.091922, 0.131171] | 0.121743 [0.102947, 0.140788] |

For recall, BAS was 0.039202–0.046098 RMSE lower than each other
representation, and all four paired intervals excluded zero. BAS also beat the
training-mean benchmark by 0.038714, 95% CI [0.011870, 0.065091] after reversing
the sign for readability, and had smaller absolute error on 30/51 lists.
Phonological calibration equaled the training mean in 50/51 folds, so its
second-place point RMSE is a fallback artifact rather than useful list-level
prediction.

For recognition, bare DistilBERT and BAS were nearly tied: BAS minus DistilBERT
was 0.000213, 95% CI [−0.015470, 0.016523]. Nine of ten representation-pair
intervals included zero; only DistilBERT minus phonological excluded zero
(−0.010525 [−0.021042, −0.000530]). The same value is the
DistilBERT-minus-training-mean contrast because phonological calibration equaled
the training mean in all 51 folds. BAS minus the benchmark was −0.010313
[−0.021439, 0.001710]. These are descriptive paired intervals without
multiplicity adjustment.

No primary-result discrepancy was found in older project reports. Values that
look different trace to explicitly different analyses: the linear/in-sample
single-space baseline, the historical 2001 recognition criterion, or the later
equal-weight similarity-combination study. None replaces the documented primary
five-space cubic LOOCV comparison.

## Final artifacts and validation

- Fresh recall tables: `output/human_results_reproducibility_2026-11-20/fresh/recall_cv/`
- Fresh recognition tables: `output/human_results_reproducibility_2026-11-20/fresh/recognition_cv/`
- Exact reference comparison: `output/human_results_reproducibility_2026-11-20/tables/reference_comparison.csv`
- Independent 510-row fold audit: `output/human_results_reproducibility_2026-11-20/tables/fold_audit.csv`
- Plotted source table: `output/human_results_reproducibility_2026-11-20/tables/headline_comparison_with_benchmark.csv`
- Model-versus-benchmark table: `output/human_results_reproducibility_2026-11-20/tables/model_vs_training_mean.csv`
- Rankings: `output/human_results_reproducibility_2026-11-20/tables/model_rankings.csv`
- Final figures: `output/human_results_reproducibility_2026-11-20/figures/human_primary_loocv_with_benchmark.png`
  and `.svg`
- Machine-readable audit: `output/human_results_reproducibility_2026-11-20/audit.json`

Focused validation:

```bash
.venv/bin/python -m pytest -q \
  tests/test_human_results_reproducibility.py --disable-warnings

.venv/bin/python -m pytest -q \
  tests/test_human_results_reproducibility.py \
  tests/test_recall_cv.py tests/test_recognition_cv.py tests/test_headline.py \
  --disable-warnings
```

Results: **5/5 focused tests passed** and **56/56 combined human CV/headline
tests passed** (14 warnings). The initial package attempt stopped before
comparison or plotting because the new comparator attempted arithmetic on
Boolean columns; the comparator was corrected to cast numeric columns
explicitly, and the final run and tests passed. No scientific file or result
changed.

For the isolated replay, a detached worktree at the same HEAD was clean before
the new driver was overlaid. Using the pinned environment, the replay produced
SHA-256-identical copies of all seven new tables/figures and all 14 scientific
artifacts. The worktree and its duplicate output were then removed from the
active workspace. Visual inspection confirmed readable labels, shared scaling,
the lower-is-better metric label, and explicit interval definitions.

## Remaining issues

None blocks the human-results package. The intervals condition on completed
LOOCV predictions and do not include calibration-refitting uncertainty; folds
overlap, the unit is a DRM list, and paired comparisons are unadjusted. These are
design limitations, not reproducibility failures.
