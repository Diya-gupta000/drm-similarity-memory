# Similarity-combination experiment: Week 4 final report

This directory is the reporting-only endpoint for the four-combination study.
It preserves the frozen Weeks 1–3 methods and results; it does not refit a
model, change a weight, remove a list, add a comparison, or collect new human
data.

## Contents

- `final_scientific_report.md`: manuscript-ready Methods, Results, Discussion,
  limitations, and complete metric and paired-bootstrap tables.
- `research_summary.md`: 150–250 word abstract, hypothesis-versus-findings
  summary, defensible conclusions, limitations, and a science-fair explanation.
- `figures/`: four presentation figures in 300-dpi PNG and editable SVG.
- `figure_manifest.csv`: figure roles, sources, units, and calculations.
- `validation_summary.csv`: Weeks 1–3 hash, metric, and diagnostic checks.
- `provenance.json`: source, code, and output hashes plus frozen design facts.

Figures 1–3 are byte-identical copies of the verified Week 3 figures. Figure 4
is generated from the frozen Whiskey-list row as an explicitly diagnostic
teaching illustration. Its selection does not change the 51-list analysis and
is not evidence of general or statistically supported superiority.

## Reproduction

From the repository root, using the same environment as Weeks 1–3:

```text
.venv/bin/python -m experiments.similarity_combination_week1
.venv/bin/python -m experiments.similarity_combination_week2
.venv/bin/python -m experiments.similarity_combination_week3
.venv/bin/python -m experiments.similarity_combination_week4
.venv/bin/python -m pytest -q \
  tests/test_similarity_combination_week1.py \
  tests/test_similarity_combination_week2.py \
  tests/test_similarity_combination_week3.py \
  tests/test_similarity_combination_week4.py \
  tests/test_recall_cv.py tests/test_recognition_cv.py
```

The Week 4 command verifies recorded Week 1–3 hashes, reproduces Week 2 metrics
and Week 3 diagnostics in memory, preserves the three reused figure files
byte-for-byte, regenerates Figure 4, and refreshes the Week 4 validation and
provenance records.
