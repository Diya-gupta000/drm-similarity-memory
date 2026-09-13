# Frozen single-space baselines

Run `.venv/bin/python -m experiments.single_space_baselines` from the repository
root. No caches or protected inputs are regenerated. The versioned source
manifest is verified before execution. Run `.venv/bin/python -m pytest -q`.

The approved equation and calibration are frozen in `docs/project_plan.md`.
One shared 15-term sum retains native similarities. BAS is the published
Appendix A value in studied-word-to-lure direction. Full-sample least squares
fits an unrestricted intercept and nonnegative slope independently for each
space, support, and outcome; constant activations yield the outcome mean.
No prediction clipping occurs. RMSE/MAE are descriptive/in-sample calibrated
baselines. Correlations use raw activation, not calibrated prediction.

Primary results share complete lists across all five representations. Secondary
results use each representation's complete lists; their metrics do not compare
identical samples. Support is calculated from pair availability, without outcomes.
No coverage adjustment, missing-value imputation, weighting, or CV is performed.
Later CV must reuse fit_calibration on training data and Calibration.predict on
test activations, using identical outer test observations for all compared models.

Outputs in `results/single_space_baselines/`:

- `primary_common_metrics.csv` and `secondary_space_specific_metrics.csv`: counts,
  exclusions, calibration, errors, raw correlations, and out-of-range counts.
- `list_predictions.csv`: all 1,100 support/space/outcome/list combinations,
  including excluded rows. Residual = prediction minus observed. Excluded rows
  have no prediction; activation is retained if that space is complete.
- `missing_pairs.csv`: missing representation, list, position, stimulus and reason.
  Combined with record-level exclusions this explains shared-support exclusions.
- `pair_similarities.csv`: the five native input scores for every canonical pair.
- `provenance.json`: source/code hashes, revision, settings, packages and support.

NA correlations mean constant inputs or fewer than two lists, as specified by
correlation_status. CSV floats use 17 significant digits; consumers needing exact
binary round trips should use pandas float_precision='round_trip'. Outputs are
byte-deterministic for unchanged code, inputs and software. No timestamp is used.
