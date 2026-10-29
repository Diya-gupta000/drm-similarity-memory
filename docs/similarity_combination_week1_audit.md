# Similarity-combination experiment: Week 1 audit

## Authoritative inputs

The authoritative stimulus release is `data/v1.0/`. Its checksum-verified
`appendix_a.csv` contains all 55 DRM lists with exactly 15 studied words per
list, and `appendix_b.csv` provides the one-to-one critical-lure mapping and the
published 2001 false-recall outcome. The release README identifies it as the
immutable verified v1.0 transcription of Roediger et al. (2001).

The authoritative 2025 outcome is
`data/criterion/chang_2025.csv:false_recognition_raw`, copied from Chang et al.'s
`CD_Raw` field. `data/criterion.csv:false_recognition_2025` is a verified joined
copy, not a different outcome. The analysis runners check exact source strings
before numeric conversion. The bias-corrected field and 2001 false recognition
are not inputs to this experiment.

The four representation inputs are:

| Representation | Authoritative scoring input | Repository implementation |
| --- | --- | --- |
| BAS | Published studied-word-to-lure BAS in `data/v1.0/appendix_a.csv` | `similarity/published_bas.py` |
| LSA | Fixed TASA vectors in `data/lsa/required_vectors.npz` | `similarity/lsa.py` |
| GloVe | Fixed vectors and metadata in `data/embeddings/` | `similarity/static_embeddings.py` |
| DistilBERT | Fixed bare-model vectors and metadata in `data/transformer/` | `similarity/transformer_embeddings.py` |

`models/support.py` derives complete common support without outcomes. Requiring
all 15 study-word/lure similarities in all five previously compared spaces
leaves 51 lists and excludes exactly Army, Citizen, City, and Rubber. This same
support is used for all four representations and both outcomes here. The saved
echo scores in `results/recall_cv/list_scores.csv` and
`results/recognition_cv/list_scores.csv` are byte-identical, but Week 1
regenerates them from the frozen inputs instead of treating saved scores as
scientific inputs.

## Existing prediction pipeline

`models/echo.py` implements the fixed signed cubic echo
`E = sum(similarity_i^3)` and rejects anything other than 15 finite terms.
`models/global_matching.py` fits an affine calibration with an unrestricted
intercept and slope constrained to be nonnegative. A negative unconstrained
slope, or a constant training echo, becomes slope zero with the training-outcome
mean as the prediction.

`eval/cross_validation.py` sorts the 51 list IDs, excludes one list, passes only
the other 50 echo/outcome pairs to calibration, and predicts the held-out echo.
It repeats this independently for every representation and outcome. Predictions
are not clipped. Tests perturb each held-out outcome and confirm that its own
prediction and coefficients do not change.

The committed authoritative out-of-fold artifacts are
`results/recall_cv/fold_predictions.csv` and
`results/recognition_cv/fold_predictions.csv`, produced by
`experiments/human_recall.py` and `experiments/human_recognition.py`. RMSE and
MAE are pooled over the held-out list predictions in `eval/metrics.py`.
`eval/bootstrap.py` implements the existing paired, fixed-prediction list
bootstrap; it is not run on hybrids during Week 1.

The older `results/single_space_baselines/` analysis is a full-sample linear
summed-similarity diagnostic, not the cubic out-of-fold baseline. The untracked
`within_study_comparison`, aggregation-sensitivity, Qwen/Ollama, and other
exploratory outputs present in the working tree are not authoritative inputs to
this Week 1 dataset.

## Baseline verification

Clean independent runs of the committed recall and recognition runners matched
their saved scientific CSVs and READMEs byte-for-byte. The saved provenance JSON
records generating commit `169431428f649ad46120eb154fca6b5ba5120758`; a newly
generated provenance file differs only because it records the current code
commit. The new Week 1 builder also reconstructs every fold from the other 50
rows and requires exact equality to the saved fold data.

| Representation | False-recall RMSE | False-recognition RMSE |
| --- | ---: | ---: |
| BAS | 0.1520683589 | 0.1114303764 |
| LSA | 0.1981661098 | 0.1215831185 |
| GloVe | 0.1912975674 | 0.1171790716 |
| DistilBERT | 0.1927456785 | 0.1112174922 |

These reproduce the supplied approximate verification targets without forcing
or hard-coding them. All eight baselines have 51 predictions, 50 training lists
per fold, nonnegative fitted slopes, no out-of-range predictions, and identical
sorted list alignment. None of the four requested representations has a
zero-slope fold for either outcome.

## Week 1 output and Week 2 readiness

`results/similarity_combination_week1/analysis_input.csv` is the reproducible
one-row-per-list input. It includes canonical list ID, critical lure, both
observed outcomes, and the eight requested out-of-fold prediction columns.
`baseline_verification.csv` records saved-versus-recomputed RMSE, MAE, and exact
fold matches. `provenance.json` records source, code, baseline, and output hashes
plus all validation results.

The data and prediction inputs are ready for Week 2. The only protocol gate is
team approval of the proposed 10,000 bootstrap resamples and seed 20261029 in
`docs/similarity_combination_protocol.md`. No hybrid prediction, hybrid metric,
bootstrap comparison, or hybrid ranking has been calculated in Week 1.
