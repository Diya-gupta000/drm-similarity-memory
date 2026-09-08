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

## Global-matching equation: unresolved confirmatory specification

The authoritative current plan requires one explicitly documented
global-matching equation to be held fixed across representations, but it does
not yet approve a particular aggregation or calibration rule. Those choices
must be resolved in an authoritative plan or preregistration before the
confirmatory modules are implemented.

The final equation, aggregation rule, calibration procedure,
parameter-fitting procedure, and cross-validation treatment must all be
approved and documented before confirmatory analysis begins. This skeleton
defines where that future specification will be implemented; it does not
select or implement it.

A summed-similarity activation has been discussed as a candidate. For list
\(l\), representation \(r\), critical lure \(c_l\), and studied words
\(w_{l1}, \ldots, w_{l15}\), that proposal would be

\[
A_{lr} = \sum_{i=1}^{15} s_r(c_l, w_{li}).
\]

This formula is proposed, not approved by the current authoritative plan. If
adopted, it would have to remain unchanged across representations. Any
similarity transformation, missing-value policy, and directionality rule would
also have to be frozen before confirmatory evaluation.

An affine mapping from activation to observed rate has also been discussed as
a possible calibration family:

\[
\widehat{y}_{lro} = \alpha_{ro} + \beta_{ro} A_{lr},
\]

where \(o\) is recall or recognition. This calibration, including the decision
to fit \(\alpha\) and \(\beta\), is unresolved and is not a settled part of the
confirmatory plan. If an authoritative plan adopts fitted calibration, fitting
and any data-dependent preprocessing must use training lists only and then be
applied unchanged to held-out lists. Recall and recognition would remain
separate. The preregistration must freeze the equation, calibration decision,
exact fold scheme, preprocessing, missing-value rules, and any prediction
bounds before confirmatory results are generated.

Once approved, holding the equation fixed means that the aggregation rule and
any calibration family stay identical; only the representation supplying
\(s_r\) changes.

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

Generated predictions, fitted parameters, figures, and statistical results are
out of scope for the present repository reorganization.
