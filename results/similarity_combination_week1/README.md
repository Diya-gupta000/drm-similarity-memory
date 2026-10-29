# Similarity-combination experiment: Week 1 inputs

This directory contains only verified single-representation inputs. No hybrid
prediction, hybrid metric, hybrid bootstrap, or hybrid ranking is calculated.

`analysis_input.csv` has one row for each of the 51 common-support DRM lists.
It contains the approved 2025 CD_Raw false-recognition outcome, the 2001 false-
recall outcome, and independently calibrated leave-one-list-out predictions for
BAS, DistilBERT, GloVe, and LSA. `list_id` preserves the canonical title-cased
Appendix A identifier; `critical_lure` preserves Appendix B's source token.

`baseline_verification.csv` records exact comparison with the committed recall
and recognition fold files. Every saved prediction, observed outcome, raw echo,
fold coefficient, fold number, training count, and range flag matched.

| outcome | representation | n_lists | RMSE | MAE |
| --- | --- | ---: | ---: | ---: |
| false_recall_2001 | BAS | 51 | 0.152068 | 0.129245 |
| false_recall_2001 | DistilBERT | 51 | 0.192746 | 0.161473 |
| false_recall_2001 | GloVe | 51 | 0.191298 | 0.162486 |
| false_recall_2001 | LSA | 51 | 0.198166 | 0.165909 |
| false_recognition_2025 | BAS | 51 | 0.111430 | 0.093756 |
| false_recognition_2025 | DistilBERT | 51 | 0.111217 | 0.093373 |
| false_recognition_2025 | GloVe | 51 | 0.117179 | 0.095562 |
| false_recognition_2025 | LSA | 51 | 0.121583 | 0.103984 |

The authoritative source audit and Week 2 readiness notes are in
`../../docs/similarity_combination_week1_audit.md`. The protocol is in
`../../docs/similarity_combination_protocol.md`; its bootstrap count and seed
remain proposed pending team approval.

Reproduce with:

```text
.venv/bin/python -m experiments.similarity_combination_week1
```
