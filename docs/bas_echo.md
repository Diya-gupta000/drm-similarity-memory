# BAS cubic echo validation

Run `.venv/bin/python -m experiments.bas_echo` from the repository root. The
analysis verifies the immutable release checksums before calculating results.

This is a narrowly scoped implementation of the frozen equation in
[`models/SPEC.md`](../models/SPEC.md): each of the 15 published Appendix A BAS
values is cubed separately and the trace activations are summed. BAS direction
is studied word to critical lure. There is no normalization, weighting,
parameter tuning, missing-value adjustment, or use of an outcome during echo
construction.

The primary analysis uses the already audited 51-list common support from the
completed single-space baseline outputs. Reading that support does not rerun or
score another representation. Published BAS itself is complete for all 55
lists; Army, Citizen, City, and Rubber are excluded only because at least one
other frozen space is incomplete, as recorded in `list_echoes.csv`.

False recall is joined only after all BAS echo values are constructed. Pearson
and Spearman correlations compare raw echo with observed false recall. No
calibration is fitted: the model specification requires calibration to be
training-only, while the cross-validation design is not yet approved. The
scatter plot consequently contains no fitted line.

Outputs in `results/bas_echo/`:

- `trace_activations.csv`: all 825 studied-word traces, native BAS values,
  cubic activations, and primary-support status.
- `list_echoes.csv`: one echo for each of 55 BAS-complete lists, false recall,
  support status, and exact exclusion reason.
- `false_recall_comparison.csv`: the 51 retained primary comparisons.
- `summary_statistics.csv`: support count, exclusions, raw correlations, and
  echo distribution.
- `bas_echo_false_recall.svg` and `.png`: raw-echo scatter plots.
- `provenance.json`: equation, sources, hashes, software, command, and support
  information.
