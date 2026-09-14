# MINERVA-2-style echo-intensity specification

Status: scientifically approved specification; executable implementation is pending
separate approval. This document is authoritative for the cubic MINERVA-2-style
analysis, not for the completed linear descriptive baselines. Repository convention
places it in `models/SPEC.md`; no parallel `model/` directory is needed.

## Probe, traces, and similarity

For DRM list l, the critical lure c_l is the retrieval probe. Each studied word
w_li is one memory trace, with exactly 15 trace contributions per complete list.
Each position contributes once, including repeated word occurrences. No learned
trace-specific weights are permitted.

For representation r, define S_lri = s_r(c_l, w_li). Use the frozen representations:

- Published Roediger Appendix A BAS: unchanged `bas` in immutable
  `data/v1.0/appendix_a.csv`, through `similarity/published_bas.py`.
- TASA LSA: existing `similarity/lsa.py` implementation.
- GloVe static embeddings: existing `similarity/static_embeddings.py` implementation.
- DistilBERT bare: primary variant in `similarity/transformer_embeddings.py`.
- Phonological similarity: existing `similarity/phonological.py` implementation.

For BAS, s_BAS(c_l, w_li) = BAS(w_li -> c_l). Mathematical argument order does
not reverse the existing studied-word-first API. External-USF reconstruction
remains provenance/QC material, not the BAS input for this comparison.
Representation construction, caches, lookup rules, and native similarity values
remain unchanged; outcomes do not enter their construction or selection.

## Trace activation and echo intensity

A_lri = (S_lri)^3

E_lr = sum_{i=1}^{15} A_lri = sum_{i=1}^{15} [s_r(c_l, w_li)]^3

The structural exponent is exactly p = 3, fixed once across every representation,
outcome, and fold. It is not fitted, cross-validated, or selected after examining
performance. Cube each similarity before summation; do not cube the summed score.
Activation preserves sign: (-x)^3 = -(x^3). Retain negative cosine similarities.
No clipping, absolute values, rectification, or additional rescaling, z-scoring,
or normalization before cubing is permitted in this analysis. A separately
approved normalized analysis would require its own explicit specification.

This specification adopts MINERVA-2's cubic activation and summed echo intensity
with the project's frozen similarity inputs. It is not a claim to implement every
component of the original feature-level memory simulation. No additional trace
encoding, learning, decay, or retrieval mechanisms are introduced here.

## Fixed components and allowed variation

Probe and trace definitions, 15 contributions, p = 3, sign preservation,
summation, support policy, outcome definitions, calibration family, and metrics
are shared across all five spaces. Each representation retains its already
frozen similarity definition. Once approved, the CV design must also be shared.

Only the underlying similarity representation varies in the single-space
comparison; its numerical similarities differ, but the mechanism is identical.
Calibration coefficients may differ only as the nuisance fits specified below.
Later representation weights may vary only under a separately approved nested-CV
protocol; that protocol must preserve this structural equation. It is not
specified or implemented by this document.

Prohibited during the five-space comparison:

- Changing or tuning the exponent or trace activation function.
- Changing the number or definition of traces or adding learned trace weights.
- Changing aggregation or using representation-specific model equations.
- Representation-specific clipping, transformations, or hyperparameter tuning.
- Outcome-dependent memory mechanisms.
- Test-fold-derived normalization or calibration.
- Selecting structural parameters after viewing outcome performance.

## Outcomes and complete support

Use immutable `data/v1.0/appendix_a.csv` for stimuli and
`data/v1.0/appendix_b.csv` columns `false_recall` and `false_recognition` as
separate continuous outcomes. Preserve source data and hashes.

A list is complete for a space only if all 15 similarities are available. No
missing-value imputation, partial sums, or 15/k adjustment is allowed. Compute
primary support dynamically as the complete-list intersection across all five
spaces, independent of outcomes. The audited current intersection is 51 lists,
excluding Army, Citizen, City, and Rubber; these are verification expectations,
not hard-coded selection rules. Space-specific complete support is allowed only
as a separately labeled sensitivity analysis and is not an identical-sample
comparison. All compared held-out models must use identical test observations.

## Observation model and cross-validation boundary

y_hat = a + b E

The calibration form is globally fixed: least squares with unrestricted intercept
a, slope b >= 0, no prediction clipping to [0,1], and no nonlinear terms or
representation-specific alternative calibration family. Retain the existing
constrained affine fitting rule: a negative unconstrained slope gives b = 0 and
a = training outcome mean; constant training intensity has the same fallback.

“One calibration mapping per space” means one fitted mapping for each
space × outcome × training fold. Recall and recognition have separate fits.
Coefficients are nuisance parameters, not changes to the memory mechanism.
Fit a and b using training observations only, then apply them unchanged to the
held-out intensities. Test outcomes must never influence fitting. Never report
full-dataset fitted calibration as held-out performance. Later weighted models
must use the same calibration rule and identical outer test observations.

The exact CV split design remains to be approved before held-out implementation:
this document selects no fold count, repetition scheme, or seed. It authorizes
neither nested CV nor weight/alpha selection. Once frozen, splits and procedures
must be identical across the five spaces.

Retain RMSE and MAE for calibrated predictions and Pearson r and Spearman rho
between uncalibrated intensity E and observed outcome, separately for recall and
recognition. Report support, exclusions, calibration parameters, undefined
correlations, and out-of-range predictions without clipping. Any later CV
reporting/aggregation protocol must be specified before generating its results.

## Relationship to the completed linear baseline

The existing A_lr = sum_i s_r(c_l, w_li) model is a separate descriptive linear
summed-similarity baseline. Its full-sample calibrated results are in-sample,
not held-out. Preserve its implementation, documentation, and results unchanged.
See [the linear baseline documentation](../docs/single_space_baselines.md) and
[its frozen project-plan section](../docs/project_plan.md).

The new E_lr = sum_i [s_r(c_l, w_li)]^3 specification must be labeled separately.
No existing linear results become MINERVA-2 results through relabeling. This
specification-only task changes no executable code and generates no results.

## Source and rationale

Canonical MINERVA-2 activates each trace by cubing its probe similarity and sums
trace activations to obtain echo intensity. Fixing p = 3 follows that theoretical
specification, not optimization on these behavioral outcomes.

- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory.
  Behavior Research Methods, Instruments, & Computers, 16, 96–101.
  https://doi.org/10.3758/BF03202365
- Explicit mathematical description of sign-preserving cubing and summation:
  “Specifying a relationship between semantic and episodic memory in the
  computation of a feature-based familiarity signal using MINERVA 2.”
  https://doi.org/10.3758/s13421-021-01234-6
