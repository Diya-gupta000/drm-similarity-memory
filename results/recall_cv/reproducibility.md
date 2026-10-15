# Week 11 reproducibility verification

## Environment

- Branch: diya/recall-cross-validation
- Base commit: ef6eb617827878c5631e9edfa5752defb5ffbc26; implementation remains uncommitted.
- Python: 3.9.6 (default, May 22 2026, 11:13:45)  [Clang 21.0.0 (clang-2100.1.1.101)]
- Platform: macOS-26.6.2-arm64-arm-64bit
- Runtime packages: {'numpy': '1.26.4', 'pandas': '2.2.3', 'pytest': '8.4.2', 'scipy': '1.13.1'}
- Dependency source: requirements.txt (pinned versions).
- Exact executable code, design and scientific input hashes: provenance.json.

## Commands

From the repository root:

```sh
.venv/bin/python -m experiments.human_recall
.venv/bin/python -m experiments.human_recall --output-dir /tmp/diya-recall-reproduction.rn04Bf
.venv/bin/python -m pytest -q --disable-warnings
.venv/bin/python tools/verify_checksums.py data/v1.0/SHA256SUMS
.venv/bin/python tools/verify_checksums.py data/criterion/SHA256SUMS
```

The canonical results directory was absent before initial generation. Following
addition of calibration diagnostics, final canonical artifacts were regenerated
and compared with a full second analysis in the fresh mktemp directory above.
No representation cache or raw/source data was removed. Both runs recomputed
support, native pair scores, cubic echoes, every calibration fold, metrics and
paired bootstrap intervals. The temporary directory is local verification
material; use any empty --output-dir on another machine.

## Inputs verified

Both frozen manifests passed (three files each). LSA, GloVe and DistilBERT caches
matched their provenance SHA-256 values. The joined false_recall_2001 field
matched frozen Appendix B false_recall exactly, using recall-only column reads.
All 16 runtime scientific input paths recorded in provenance.json are Git-tracked.
All 55 files under data/ retained exactly their pre-task hashes, including raw
and frozen material. Model and similarity implementation files remain unchanged.

## Outputs compared

Reference: results/recall_cv/. Regenerated: the clean temporary directory above.
All comparisons used complete bytes and SHA-256, not rounded displayed values.

| Artifact | Match type | SHA-256 of both copies |
| --- | --- | --- |
| README.md | byte-identical | 497a34729451946c02b09b340837d1e9e0bfad7373e173d5e92c9189163abe8e |
| bootstrap_intervals.csv | byte-identical | 1b55cd02781f776938e3c7acc1b94029433727bfaf38b39bd9f18c534e12c074 |
| fold_predictions.csv | byte-identical | b8cfb1bd181df08a15618e4537aa4e74bc9e940255e757d1422e461811221d41 |
| list_scores.csv | byte-identical | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 |
| metrics.csv | byte-identical | 3a9560d9614493cc9413aa7619704e9b38945ce71f9b932a117e4cf1907e0816 |
| pairwise_rmse_differences.csv | byte-identical | 627b81bc441638c66098df747bd19073e5e414ccf50057c8d992e0c01368e68c |
| provenance.json | byte-identical | 649e4acef1389508b8d2aa092444260120d9cb65bb2c1d8407e478072ef94d42 |
| support.csv | byte-identical | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac |

No numeric-only matches or discrepancies. This log itself is a post-run audit
record, not a generated analysis artifact, and is excluded from the comparison.

## Support and design

N=51; identical support and sorted LOOCV folds in all five
spaces, yielding 255 predictions and 50 training observations per fold.
Excluded: Army, Citizen, City, Rubber.
Supported: Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.
Bootstrap seed=11001, resamples=10000, confidence=95%.

## Guardrails and tests

260 tests passed, including 12 new Week 11 cases. The suite emitted 244 existing
Matplotlib/Pyparsing deprecation warnings, with no failures. New tests cover
training-only array access and held-out-outcome perturbations; complete common
support and folds; malformed-fold failure; formula checks for RMSE, MAE and
correlations; derived rankings; matched bootstrap indices; zero-slope training
means; deterministic bytes; recall-only reads; stale-output independence; and
unchanged scientific data. Existing support tests exercise missing representation
pairs dynamically without using saved predictions as support.

The optional historical in-sample table is accessed only after CV to generate a
labeled QC paragraph. A test removes it and corrupts stale output while asserting
all six scientific CSVs remain byte-identical. No failed folds were dropped and
no predictions were clipped. All 255 predictions happened to fall within [0,1].

## Result

The final Week 11 analysis fully reproduced in the second clean-output run on
this environment. This verifies deterministic regeneration on this machine;
it is not a claim of a separate-machine or independent-analyst replication.
No post-hoc metric selection, parameter tuning, model changes, similarity changes,
criterion changes, commits or pushes occurred.
