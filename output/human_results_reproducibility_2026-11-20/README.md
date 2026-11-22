# Human-results reproducibility package

This package was generated from the pinned human-memory inputs by
`tools/reproduce_human_results.py`. The approved recall and recognition runners
were executed into `fresh/`; the canonical `results/recall_cv` and
`results/recognition_cv` directories were read only as reference outputs.

`tables/reference_comparison.csv` records byte and numerical comparisons,
`tables/fold_audit.csv` records the independent reconstruction of every fit,
`tables/headline_comparison_with_benchmark.csv` is the exact plotted source,
and `tables/model_vs_training_mean.csv` contains paired model-minus-benchmark
RMSE comparisons. The final PNG and SVG are in `figures/`.

The RMSE intervals are 95% paired-list percentile bootstrap intervals,
conditional on the completed out-of-fold predictions; calibration is not
refitted within bootstrap samples. The training-mean comparator is recomputed
inside each leave-one-list-out fold from its 50 training outcomes only.
