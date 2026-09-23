# BAS cubic echo validation

Run `.venv/bin/python -m experiments.bas_echo` from the repository root. The
analysis verifies the immutable release checksums before calculating results.

This is a narrowly scoped implementation of the frozen equation in
[`models/SPEC.md`](../models/SPEC.md): each of the 15 published Appendix A BAS
values is cubed separately and the trace activations are summed. BAS direction
is studied word to critical lure. There is no normalization, weighting,
parameter tuning, missing-value adjustment, or use of an outcome during echo
construction.

The primary analysis recomputes common support at runtime through
`models/support.py`: all 15 pairs must be available in each of published BAS,
TASA LSA, GloVe, bare DistilBERT, and phonology. It reads the approved representation
caches directly, without outcome columns or saved baseline predictions. Current
support remains 51 lists, excluding Army, Citizen, City, and Rubber; this is a
verification result, not a hard-coded selection rule. Published BAS itself is
complete for all 55 lists. See [the input audit](model_input_audit.md).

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
