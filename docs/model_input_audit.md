# BAS Model Input Audit

## Purpose

Week 10 provenance and SPEC-compliance audit, 2026-09-22. Repository facts below
come from inspected code, runtime tests, input hashes, and reproduced outputs;
literature interpretation belongs separately in
[the background draft](../writeup/background_gist_neuroscience.md).
Inspection began with a clean working tree on
`phoebe/model-input-audit-and-grounding`, HEAD
`c964755c437013a3f7fb28869bfbfd647ca6f179`. No scientific inputs were edited.

## Model entry point

`.venv/bin/python -m experiments.bas_echo` calls `experiments.bas_echo.run()`.
The only CLI override is the output directory. Runtime order is frozen-manifest
verification, BAS trace construction, cubic aggregation and dynamic support,
false-recall join, correlations, and output/provenance writing.

This is an uncalibrated cubic BAS readout, not a fitted or held-out model.
The older `.venv/bin/python -m experiments.single_space_baselines` is a separate
linear, full-sample calibrated descriptive analysis; it is preserved unchanged.

## Scientific inputs

All paths are repository-relative, resolved from the checkout root. The eight
paths below are explicit in `models/support.py:SUPPORT_INPUT_PATHS` and hashed
in the regenerated `results/bas_echo/provenance.json`.

| Input | Path | Source fields / arrays | Classification | Transformation and validation |
|---|---|---|---|---|
| Studied words, lists, positions, BAS | `data/v1.0/appendix_a.csv` | `list`, `position`, `word`, `bas` | Frozen primary input: published Roediger Appendix A | Validate 55 lists × 15 positions; normalize identity keys; use unchanged studied-word → lure BAS through `PublishedBASSpace`; cube each occurrence separately, then sum. Manifest verified. |
| Lures and false-recall criterion | `data/v1.0/appendix_b.csv` | `critical_item`; later `false_recall` | Frozen primary input: published Roediger Appendix B | Read lure identity only during traces/support; one-to-one normalized join of recall only after echoes/support exist. No criterion transformation. Manifest verified. |
| LSA pair availability | `data/lsa/required_vectors.npz` | `tokens`, `vectors` | Derived project cache from fixed external TASA resource | Existing normalization and cosine; missing token makes a pair unavailable. Loader checks finite nonzero vectors; historical hash matches. |
| GloVe pair availability | `data/embeddings/required_vectors.npz` | `tokens`, `vectors` | Derived project cache from fixed external GloVe 6B 300d | Existing exact/casefold lookup and cosine; finite, nonzero, 300-dimensional vectors and cache checksum validated. |
| GloVe resource identity | `data/embeddings/metadata.json` | `model`, `dimensions`, `cache.sha256` | Derived validation metadata | Validates model/dimensions and cache hash; no outcome values used. |
| Transformer pair availability | `data/transformer/required_vectors.npz` | `vocabulary`, `bare_tokens`, `bare_vectors` | Derived project cache from fixed DistilBERT resource | Existing bare variant and cosine; no carrier substitution; finite nonzero 768-dimensional vectors and checksum validated. |
| Transformer resource identity | `data/transformer/metadata.json` | `model.identifier`, `model.revision`, `extraction.dimensions`, `cache.sha256` | Derived validation metadata | Fixed revision `12040accade4e8a0f71eabdb258fecc2e7e948be`; model/dimensions/cache hash checked. |
| Phonological pair availability | `data/phonemes.csv` | `word`, `phonemes_no_stress`, `status` | Derived project artifact from the documented pronunciation pipeline | Existing primary stress-free phoneme forms and normalized edit similarity; missing transcription makes pair unavailable; historical hash matches. |

The non-BAS scores determine availability only: they are not added to BAS echo.
These caches are deterministically consumed; this audit did not recreate their
external training resources or independently reproduce cache construction.
Their provenance is documented in the representation READMEs/metadata and
`docs/similarity_spaces.md`. External resources are fixed upstream dependencies,
not files read by this BAS run. No external download occurs.

`data/criterion.csv` is a deterministically built, validated derived table from
frozen Appendix B and `data/criterion/chang_2025.csv`, but is **not consumed** by
this entry point. Neither Chang gist ratings nor recognition rates are features.
No calibration observations exist in this run because no calibration is fitted.
The fixed exponent 3 and trace count 15 come from unchanged `models/echo.py`
and `models/SPEC.md` (configuration/code, not observations).

The checksum preflight additionally reads `data/v1.0/SHA256SUMS` and its covered
README and CSV files for integrity, not as additional features. Provenance hashes
also read the listed code/SPEC files. Python/package resources, plotting fonts,
and Git HEAD are execution metadata, not scientific observations.

## Support computation and historical comparison

`models.support.compute_primary_support()` loads current approved representations,
uses identifier-only `load_pairs`, scores all 825 pairs, validates positions 1–15,
and requires all 15 finite scores per list per space. Only explicitly unscoreable
pairs become missing; other loader/scoring errors propagate. There is no
imputation, partial sum, or coverage adjustment. The intersection of the five
complete-list sets is computed without behavioral values. `primary_list_set()`
returns the canonical included set for subsequent comparisons.

The original saved mask was generated by
`experiments/single_space_baselines.py:complete_support` from those same five
representations. Its provenance records commit
`29242db0988f7e2b19a1cb0a94b2811f6a13eb8e` plus working-file hashes.
Before editing, all 18 recorded `data/` hashes, all nine recorded similarity-module
hashes, and the baseline runner and pair-scoring helper hashes matched current
files. Direct runtime recomputation matched the saved mask exactly. It was a
correct historical mask with a stale-data risk, not evidence of an already stale
or incorrect sample.

| Space | Currently complete lists |
|---|---:|
| Published BAS | 55 |
| TASA LSA | 52 |
| GloVe | 52 |
| DistilBERT bare | 55 |
| Phonology | 51 |
| Five-space intersection | 51 |

Old-only lists: none. New-only lists: none. Both included sets are:

Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair,
Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High,
Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen,
River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet,
Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.

Army, Citizen, and City lack pairs in LSA, GloVe, and phonology; Rubber lacks a
phonological pair. These names and 51 are audit expectations only, not runtime
selection rules. Tests demonstrate that a new missing pair in each individual
space changes support to 50 and is accepted by the BAS summary.

The saved predictions CSV no longer controls or is read by BAS. The historical
linear implementation remains unchanged as required by SPEC; a regression test
checks its support reducer against the reusable cubic support reducer. The
current recall/recognition modules refer to that shared linear runner; other
future model/CV modules are stubs. No unimplemented downstream comparison is
claimed validated. Future cubic comparisons must reuse the new support function
and identical test observations; the CV design remains unapproved.

## Disallowed inputs checked

Runtime read guards allow only the eight scientific paths above plus frozen
manifest bookkeeping under `data/` and `results/`. Two entry-point tests simulate
the old results CSV being deleted or corrupted; the run still succeeds with the
same support. The tests also verify no data writes and hash all data before/after.
Outcome-column projection is separately tested with an identity-only Appendix B.

No entry1/entry2, raw/manual working file, temporary scientific input, test fixture,
old criterion table, USF BAS cache/raw norm, or saved results support is read in
the production path. Paths derive from the repository root. A historical absolute
creation-command string in GloVe metadata is descriptive only; it is never opened
or executed. Missing approved resources fail rather than invoking a fallback.

## SPEC compliance

The support-selection mismatch is resolved. Echo remains the sum of 15 native
BAS values cubed individually, with repeated positions retained, no clipping,
scaling, weighting, or parameter selection. Sign-preserving activation remains
unchanged and tested. All BAS echoes and common support are constructed before
false recall is joined. Recognition, veridical recall, gist ratings, and outcomes
from other publications do not enter support or echo construction. No leakage or
BAS-specific tuning was found in this path.

Calibration remains absent because training-only CV is not approved; raw Pearson
and Spearman correlations are descriptive, not held-out performance. The SPEC's
old introductory statement that executable implementation is pending is a status
note predating the existing runner; this task does not alter the scientific SPEC.

## Frozen-data checksum verification and validation

Both `data/v1.0/SHA256SUMS` and `data/criterion/SHA256SUMS` passed before and after
the work (three covered files each). Appendix hashes remain:

- A: `baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1`
- B: `24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36`

A separate whole-`data/` before/after SHA-256 comparison of all 55 files verifies unchanged
Appendix entries/verified copies, raw sources, criterion sources/table, BAS
sources, and representation artifacts. No manifest was regenerated.

Validation commands:

```sh
.venv/bin/python -m pytest -q tests/test_model_support.py tests/test_bas_echo.py
.venv/bin/python -m pytest -q --disable-warnings
.venv/bin/python -m experiments.bas_echo
.venv/bin/python tools/verify_checksums.py data/v1.0/SHA256SUMS
.venv/bin/python tools/verify_checksums.py data/criterion/SHA256SUMS
.venv/bin/python tools/validate.py data/v1.0/appendix_a.csv --appendix-b-file data/v1.0/appendix_b.csv --complete-tables
.venv/bin/python tools/validate_criterion.py data/criterion/chang_2025.csv --dataset chang
.venv/bin/python tools/validate_criterion.py data/criterion/stadler_1999.csv --dataset stadler
.venv/bin/python -m tools.build_criterion_table --check
git diff --check
```

Focused tests: 14 passed, including 10 new support cases. Full suite: 248 passed
(244 third-party plotting/parser deprecation warnings). Appendix and criterion
validators passed; all 275 joined criterion values match source text exactly.
The CLI run was first reproduced outside the repository and compared with the
old outputs: all four scientific CSVs and both plots were byte-identical. The
default run preserves these bytes and updates only provenance to name/hash the
actual support inputs and code.

## Conclusion

The BAS run now complies with the dynamic-support requirement and preserves the
current scientific results. It consumes frozen Appendix A/B **plus documented
representation artifacts for support**, not literally only `data/v1.0`.
No unexpected scientific path was observed. Saved-mask staleness is eliminated;
this is not a guarantee against all future cache changes. GloVe/transformer loaders
validate their metadata hashes; LSA and phoneme identity were checked in this
audit and are recorded in output provenance, but lack equivalent runtime hash
pinning. Future resource changes require provenance review. No similarity,
equation, criterion, structural parameter, or frozen input changed; no tuning,
commit, or push occurred.

## Current-status clarification (2026-10-16)

The pending CV statements above describe the state at that historical audit.
The five-space cubic recall and 2025 CD_Raw recognition comparisons are now
completed under `docs/recall_cv_design.md` and `docs/recognition_cv_design.md`.
Their finalized outputs, Task D, and residual diagnostics are independently
checked in `docs/human_arm_audit.md`. The preserved model specification's old
implementation-status wording does not add a missing experiment or a sixth
representation. Its frozen equation and model constraints remain unchanged.
