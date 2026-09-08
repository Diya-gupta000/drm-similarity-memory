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
    transformer/          Space 4 bare/carrier vectors and provenance
    qc/                   reconciliation and quality-control evidence
    entry1/, entry2/      independent transcriptions
    raw/                  ignored local source material

similarity/
    common.py             shared interface and DRM coverage reports
    association.py        implemented USF BAS representation
    lsa.py                implemented pretrained TASA LSA representation
    static_embeddings.py  GloVe/static-vector similarity
    transformer_embeddings.py  implemented Space 4 bare/carrier cache
    phonological.py        normalized phoneme edit-distance similarity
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

The common similarity contract, USF BAS, pretrained TASA LSA, GloVe 6B 300d,
and DistilBERT Space 4 and normalized phonological representations are
implemented. Orthographic, model, evaluation, and experiment files remain
importable documentation stubs. The implemented transformer representation
supplies similarity geometry; `experiments/transformer_comparison.py`
separately reserves a future transformer/LLM behavioral experiment.
Similarity implementations calculate only representation scores and coverage;
they do not fit the memory model, generate predictions, or inspect outcomes.

The former `classifier/` and generic `encoders/` skeleton is retired. The
project predicts continuous rates, while its representations calculate
specific lure-to-studied-word similarities rather than arbitrary text
embeddings. The former monolithic `eval/predict_drm.py` is split so data
representation, memory modeling, evaluation, and experiment orchestration
cannot be silently conflated.
