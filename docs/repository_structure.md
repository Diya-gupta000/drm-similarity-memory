# Repository structure and implementation status

The repository separates protected research data, similarity definitions, the
boundary for the future fixed memory model, evaluation machinery, and
experiment entry points.

```text
data/
    v1.0/                 immutable analysis release
    criterion/            additional published list-level criteria
    verified/             promoted verified tables
    embeddings/           versioned embedding subset and provenance
    qc/                   reconciliation and quality-control evidence
    entry1/, entry2/      independent transcriptions
    raw/                  ignored local source material

similarity/
    common.py             shared lure-to-15-words contract
    association.py        published BAS/FAS representations
    static_embeddings.py  GloVe/static-vector similarity
    transformer_embeddings.py
    phonological.py
    orthographic.py

models/
    global_matching.py    confirmatory memory-equation boundary
    weighting.py          exploratory-only weighting boundary

eval/
    metrics.py            continuous metric definitions
    cross_validation.py   leakage-safe held-out evaluation
    bootstrap.py          uncertainty estimation
    error_analysis.py     list-level diagnostics

experiments/
    human_recall.py       confirmatory recall entry point
    human_recognition.py  confirmatory recognition entry point
    weighting_feasibility.py   exploratory, unimplemented
    transformer_comparison.py  exploratory, unimplemented

tests/                    data and architecture tests
tools/                    data acquisition, validation, and QC utilities
docs/                     current plan and architecture documentation
```

The Python files in `similarity/`, `models/`, `eval/`, and `experiments/` are
deliberately importable documentation stubs. They define ownership and
scientific boundaries without calculating similarity, fitting models,
generating predictions, or producing results. Implementations should be added
incrementally only after the relevant choices are frozen in a preregistration.

The former `classifier/` and generic `encoders/` skeleton is retired. The
project predicts continuous rates, while its representations calculate
specific lure-to-studied-word similarities rather than arbitrary text
embeddings. The former monolithic `eval/predict_drm.py` is split so data
representation, memory modeling, evaluation, and experiment orchestration
cannot be silently conflated.
