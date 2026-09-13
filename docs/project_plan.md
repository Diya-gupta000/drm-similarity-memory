# Current scientific project plan

## Primary question

Which representation of similarity best predicts published human false-recall
and false-recognition rates across the 55 DRM lists when the memory equation is
held fixed?

The unit of analysis is one DRM list. The input for a representation is the
similarity between that list's critical lure and each of its 15 studied words.
The outcomes are the continuous published `false_recall` and
`false_recognition` rates in `data/v1.0/appendix_b.csv`.

## Confirmatory representation comparison

The planned comparison includes:

1. published association strength (BAS, with FAS handled only as specified in
   the eventual preregistration);
2. pretrained TASA latent semantic analysis (LSA);
3. GloVe/static word embeddings;
4. a prespecified transformer embedding representation;
5. a prespecified phonological similarity measure; and
6. a prespecified orthographic similarity measure.

Every method must produce one lure-to-studied-word similarity for each of the
15 positions. Representation-specific substitutes such as studied-word-to-
studied-word cohesion or human gist ratings are not interchangeable with this
contract.

## Frozen global-matching specification

Approved single-space descriptive analysis: published Roediger Appendix A BAS,
TASA LSA, GloVe, DistilBERT bare, and phonological similarity.

Activation is A_lr = sum_{i=1}^{15} s_r(c_l, w_li). For BAS,
s_BAS(c_l, w_li) = BAS(w_li -> c_l), taken unchanged from versioned Appendix A.
Every position contributes once. Native scores, including negative cosines, are
unchanged. No imputation, scaling, truncation, or coverage adjustment is allowed.
External-USF BAS remains a separate provenance/QC implementation.

Primary support is the dynamically computed intersection of complete 15-pair
lists across all five spaces. Secondary analyses use each space's own complete
support and must not be compared as identical samples.

The observation model is y_hat = a + b A, fit separately for recall and
recognition by least squares with unrestricted intercept and b >= 0. A negative
unconstrained slope becomes zero; constant activation also gives b=0 and
intercept=mean(y). Predictions are never clipped. This task fits on the full
analysis sample: descriptive/in-sample calibrated baseline, not held-out or
cross-validated performance. Pearson and Spearman compare raw activation to y.

Later held-out uses must fit calibration on training observations only and
apply it unchanged to test activation. The same rule applies to single and
weighted models on identical outer test observations. No CV or weighting is
implemented in this task.

## Outcomes and evaluation

The primary outcomes are continuous, never thresholded into classes. The
prespecified metrics are:

- RMSE;
- MAE;
- Pearson correlation; and
- Spearman correlation.

`eval/cross_validation.py` will own leakage-safe split and out-of-fold
prediction logic. `eval/bootstrap.py` will own uncertainty estimation, and
`eval/error_analysis.py` will own list-level diagnostics. These modules are
currently architectural stubs, not completed analyses.

False recall and false recognition are separate confirmatory experiments so
that neither outcome is used to tune or redefine the other.

## Confirmatory/exploratory boundary

Confirmatory work consists of the single-representation human recall and human
recognition comparisons under the fixed equation and prespecified evaluation.

Exploratory work may examine mixtures of representations or feasibility of
learned weights. Such work must use nested training-only selection, must report
single-representation baselines, and must not be presented as the primary
comparison. `models/weighting.py` and `experiments/weighting_feasibility.py`
reserve this scope; no weighting model is implemented.

A transformer/LLM behavioral false-memory experiment is also exploratory. It is
distinct from using transformer embeddings as a similarity representation for
the primary human analysis. `experiments/transformer_comparison.py` reserves
that extension and must not replace, tune, or contaminate the human outcomes.

An MLP is neither required nor planned for the confirmatory analysis. If a
future authoritative plan introduces one, it must be labeled exploratory and
implemented outside the fixed confirmatory model.

## Reproducibility and data authority

Analysis must read the immutable `data/v1.0/` release and verify its manifest.
`data/verified/` is the promoted source for that release; entry, raw, and QC
directories document provenance and are not to be rewritten by analysis code.
Precomputed embedding artifacts must retain model, source-data, normalization,
coverage, and checksum metadata.

The approved descriptive single-space outputs are stored in results/single_space_baselines/.
