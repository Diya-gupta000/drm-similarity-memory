# NVIDIA Nemotron 3.5 Lightning v0.1.1 analysis

This report analyzes the December 8 snapshot of the frozen v0.1.1 study. The archive contains 4,261 validated trials out of 4,284 planned, including eight approved replacements. Twenty-three slots remain unresolved, and every planned slot was attempted. The frozen complete-roster requirement remains open.

- [Statistical results](statistical_results.md) gives the observed estimates, trend tests, missing-data bounds, and cross-arm associations.
- [Plain-English interpretation](interpretation.md), [poster Results](poster_results.md), and [limitations](limitations.md) are separate deliverables.
- [Trial scores](output/trial_scores.csv) contain one row per planned slot. Filter `validated == True` for the 4,261 observed outcomes. Unresolved rows have blank scored numerators and denominators.
- [Master summary](output/master_summary.csv), [long-format summary](output/summary_by_length_task.csv), [list-level cells](output/list_level.csv), and [paired lure excess](output/lure_specific_excess.csv) supply the plotting inputs.
- [Unresolved slots](output/unresolved_slots.csv), [cell denominators](output/denominators_by_list_length_seed_task.csv), and [response audit flags](output/response_audit.csv) document coverage and response handling.
- [Trend tests](output/trend_tests.csv), [matched human/NVIDIA lists](output/human_nvidia_matches.csv), and [cross-arm tests](output/human_nvidia_associations.csv) supply the inferential results.
- [Audit receipt](output/audit.json) records the verified snapshot hashes, counts, and library versions. The frozen scorer's original-format outputs are under [frozen_scoring](output/frozen_scoring). Its original figure helper was not used.

## Figure files

| Figure | PNG | PDF |
|---|---|---|
| Correct recall | [PNG](output/figures/recall.png) | [PDF](output/figures/recall.pdf) |
| Critical-lure false recognition | [PNG](output/figures/critical_lure.png) | [PDF](output/figures/critical_lure.pdf) |
| Unrelated-foil false recognition | [PNG](output/figures/unrelated_foil.png) | [PDF](output/figures/unrelated_foil.pdf) |
| Studied-word recognition | [PNG](output/figures/studied_word.png) | [PDF](output/figures/studied_word.pdf) |
| Critical-lure and unrelated-foil YES rates | [PNG](output/figures/lure_and_foil.png) | [PDF](output/figures/lure_and_foil.pdf) |
| Critical-lure minus unrelated-foil YES rate | [PNG](output/figures/lure_minus_foil.png) | [PDF](output/figures/lure_minus_foil.pdf) |
| Four-outcome list × length heatmap | [PNG](output/figures/list_context_heatmap.png) | [PDF](output/figures/list_context_heatmap.pdf) |

## Reproduce the numerical outputs

Run from the repository root with the versions recorded in `output/audit.json`.
The checked-in `validated_receipts.json` and its SHA-256 support reproducible
scoring, statistics, and figures without credentials or live inference.
Omit `--receipts` only to replay the owner-local operational archive, which
requires the original authorization files and credential binding.

```sh
.venv/bin/python -m pip install --target /private/tmp/asi-analysis-v011-deps Jinja2==3.1.6 tokenizers==0.22.2
MPLCONFIGDIR=/private/tmp/asi-lightning-mpl PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=/private/tmp/asi-analysis-v011-deps \
  .venv/bin/python results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/analyze_snapshot.py \
  results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/reproduced-output \
  --receipts results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/validated_receipts.json
```

The output path must be new. The scorer verifies the release checksums, receipt hash and unique slot bindings, then scores validated response text using the frozen parent parser. Owner-local replay also verifies the underlying attempt archive with a disabled transport. Raw responses, provider transport records, and authorization files stay in their original locations. The frozen analysis helper writes its historical-format exports, then the new script produces observation-level summaries, list-level estimates, inference, sensitivity bounds, and figures.

Independently validate counts, CSV denominators, and figure file formats after reproduction.

```sh
.venv/bin/python results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/validate_outputs.py \
  results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/reproduced-output
```
