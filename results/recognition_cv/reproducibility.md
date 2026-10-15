# 2025 false-recognition reproducibility verification

Recognition design was fixed before result inspection in docs/recognition_cv_design.md.
The implementation remains uncommitted; exact working-code and design hashes
are recorded in provenance.json alongside the base HEAD.

## Environment and commands

- HEAD: 7c0353ef22ae8448309693daea742f32d9747c84
- Python: 3.9.6 (default, May 22 2026, 11:13:45)
[Clang 21.0.0 (clang-2100.1.1.101)]
- Platform: macOS-26.6.2-arm64-arm-64bit
- Packages: {'numpy': '1.26.4', 'pandas': '2.2.3', 'pytest': '8.4.2', 'scipy': '1.13.1'}
- Dependency source: requirements.txt

```sh
.venv/bin/python -m experiments.human_recognition
.venv/bin/python -m experiments.human_recognition --output-dir CLEAN_DIRECTORY_A
.venv/bin/python -m experiments.human_recognition --output-dir CLEAN_DIRECTORY_B
.venv/bin/python -m pytest -q --disable-warnings
.venv/bin/python -m tools.verify_checksums data/v1.0/SHA256SUMS
.venv/bin/python -m tools.verify_checksums data/criterion/SHA256SUMS
.venv/bin/python -m tools.validate data/v1.0/appendix_a.csv --appendix-b-file data/v1.0/appendix_b.csv --complete-tables
.venv/bin/python -m tools.validate_criterion data/criterion/chang_2025.csv --dataset chang
.venv/bin/python -m tools.validate_criterion data/criterion/stadler_1999.csv --dataset stadler
.venv/bin/python -m tools.build_criterion_table --check
git diff --check
```

Two new empty temporary directories were used; directory names are not embedded
in generated artifacts. Each run recomputed support, echoes, training-only
calibration, predictions, pooled metrics, and paired uncertainty from inputs.
No saved predictions, historical baseline results, recall outcomes, or 2001
recognition outcomes were read by recognition computation.

## Exact comparison

| Artifact | Comparison | SHA-256 |
| --- | --- | --- |
| README.md | byte-identical across both clean runs and canonical output | 44565d5bda856e4fc2d213f6b0acdf299a8a8a9ac2c575011cbc3a332bee0932 |
| bootstrap_intervals.csv | byte-identical across both clean runs and canonical output | c3f3a8b03d032d51521d588a5ba855a13ef8432814b28ed3cfc8989871e4744d |
| fold_predictions.csv | byte-identical across both clean runs and canonical output | c3d3514ffa645c90785195563a3308bd7a0c4d0106e810b55d30a3d5d3f31f88 |
| list_scores.csv | byte-identical across both clean runs and canonical output | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 |
| metrics.csv | byte-identical across both clean runs and canonical output | 9c80f5a32a5f17d9e8b454ab3db9f5bc811ac86ab0837d4b451f22dd4f8d6052 |
| pairwise_rmse_differences.csv | byte-identical across both clean runs and canonical output | 33185277d8134163220e313de21e8dd77baa9e847877e625b43a67f241bad52b |
| provenance.json | byte-identical across both clean runs and canonical output | c22e2965ec4c6a86dae18d8f3a3c712addb87106af8b7710dc881b7cf1b87ff3 |
| support.csv | byte-identical across both clean runs and canonical output | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac |

All eight generated artifacts were byte-identical across the two clean runs
and canonical files, including provenance. Numeric values therefore match
exactly. There were no benign provenance-only differences or true discrepancies
for recognition. This audit note is written afterward and is not a generated
analysis artifact.

The shared CV schema extension was also checked by a fresh recall run: all six
recall scientific CSVs and its README remained byte-identical to the validated
Week 11 artifacts. Regenerated recall provenance necessarily reflects the
current HEAD and extended working-code hashes; historical recall provenance
and its reproducibility record were preserved unchanged.

## Support and uncertainty

Support N=51; excluded: Army, Citizen, City, Rubber.
Shared sorted LOOCV: 255 predictions, 50 training observations per fold.
Seed=12001; resamples=10000; confidence=0.95;
NumPy PCG64, paired lists, percentile intervals with linear quantiles, no refitting.
Supported lists: Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.

## Validation and scientific boundaries

The full suite passed 278 tests (18 new recognition cases), with 244 existing
Matplotlib/Pyparsing warnings. Both three-file frozen manifests, complete Appendix
A/B tables, both criterion-source validators, and all 275 joined criterion values
passed validation. A before/after SHA-256 inventory confirmed that every local
file under data/, models/, similarity/, and results/recall_cv/ remained unchanged.
The runner also verifies fixed representation cache hashes.

Tests reject the 2001 and bias-corrected criterion substitutions, rounding,
missing/duplicate/unknown keys, and invalid values. They independently verify
51-list shared support and folds, 255 predictions, metrics and calibration,
training-only access, held-out perturbation invariance, manual paired bootstrap
indices, deterministic output bytes, protected output paths, stale-result
independence, and forbidden outcome reads. All source keys and recognition value
strings match exactly before numeric conversion.

No exponent, representation, support policy, model, calibration constraint,
criterion value, or bootstrap setting was tuned. CD_Raw remains the sole primary
criterion; CD_BiasCorrected remains unchanged as a secondary source field.
No commits or pushes were performed for this recognition task. Reproduction
is on this environment, not a claim of independent-analyst replication.
