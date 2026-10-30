# Repository structure and implementation status

The repository separates protected research data, similarity definitions, the
implemented linear baseline, the specified MINERVA-2 model, evaluation machinery, and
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
    association.py        external USF BAS, retained for QC
    published_bas.py      approved published Appendix A BAS
    lsa.py                implemented pretrained TASA LSA representation
    static_embeddings.py  GloVe/static-vector similarity
    transformer_embeddings.py  implemented Space 4 bare/carrier cache
    phonological.py        normalized phoneme edit-distance similarity
    orthographic.py       unused legacy placeholder; outside project scope

models/
    SPEC.md               authoritative cubic MINERVA-2 specification
    echo.py               fixed cubic trace activation and summed echo
    support.py            outcome-independent five-space common support
    global_matching.py    linear 15-term sum and constrained affine calibration
    weighting.py          exploratory-only weighting boundary

eval/
    metrics.py            continuous metric definitions
    cross_validation.py   leakage-safe held-out evaluation
    bootstrap.py          uncertainty estimation
    error_analysis.py     list-level diagnostics

experiments/
    single_space_baselines.py  linear descriptive/in-sample two-outcome runner
    human_recall.py       five-space cubic recall LOOCV runner
    human_recognition.py  five-space 2025 CD_Raw recognition LOOCV runner
    residual_analysis.py  validated list-level residual and gist diagnostics
    lure_ranking.py        list susceptibility and closed-set lure identification
    similarity_combination_week1.py  frozen combination input/audit builder
    similarity_combination_week2.py  four fixed 50/50 prediction combinations
    similarity_combination_week3.py  diagnostic error-complementarity analysis
    similarity_combination_week4.py  reporting and presentation validation
    weighting_feasibility.py   exploratory, unimplemented
    transformer_comparison.py  exploratory, unimplemented

tests/                    data and architecture tests
tools/                    data acquisition, validation, and QC utilities
docs/                     current plan and architecture documentation
run_all.py                original five-space release orchestration and validation
results/INVENTORY.md      original release plus combination-package navigation
results/similarity_combination_week1/  frozen inputs and baseline verification
results/similarity_combination_week2/  fixed-pair metrics and bootstrap intervals
results/similarity_combination_week3/  list-level error diagnostics and figures
results/similarity_combination_week4/  final report, summary, figures, and provenance
```

The common similarity contract, USF BAS, pretrained TASA LSA, GloVe 6B 300d,
and DistilBERT Space 4 and normalized phonological representations are
implemented. The linear baseline A_lr = sum_i s_r(c_l, w_li), continuous metrics,
and descriptive/in-sample single-space runner are implemented. The cubic model
E_lr = sum_i [s_r(c_l, w_li)]^3 is specified in
[`models/SPEC.md`](../models/SPEC.md) and implemented in `models/echo.py`.
The Week 11 recall runner uses shared LOOCV and paired list bootstrap, specified
before analysis in [the design note](recall_cv_design.md). Outputs are under
`results/recall_cv/`. The 2025 recognition runner reuses this framework under
[its prespecified design](recognition_cv_design.md), writing `results/recognition_cv/`.
List-level residual diagnostics reuse those saved, provenance-checked held-out
predictions and write `results/item_level.csv` plus `notes/residuals.md`.
The approved human arm contains exactly five representations; the orthographic
placeholder is not a planned sixth representation or a missing milestone.
Learned weighting and full behavioral-LLM collection remain separately
exploratory and unimplemented. The preserved synthetic Qwen smoke runner is a
technical preflight, not a completed DRM experiment. Task D outputs are under `results/task_d/`; its closed-set
identification is not unrestricted intrusion prediction. The implemented transformer representation
supplies similarity geometry; `experiments/transformer_comparison.py`
separately reserves a future transformer/LLM behavioral experiment.
Similarity implementations calculate only representation scores and coverage;
they do not fit the memory model, generate predictions, or inspect outcomes.

The completed similarity-combination package is distinct from the unimplemented
learned-weight module. It averages four prespecified pairs of already calibrated
held-out predictions at fixed 50/50 weights, preserves all 51 lists, and reports
its final scientific documents under `results/similarity_combination_week4/`.
It is reproduced and tested separately from the original `run_all.py` pipeline.
The committed Qwen smoke material is historical technical evidence; it is not a
completed Qwen3/Ollama DRM experiment.

The former `classifier/` and generic `encoders/` skeleton is retired. The
project predicts continuous rates, while its representations calculate
specific lure-to-studied-word similarities rather than arbitrary text
embeddings. The former monolithic `eval/predict_drm.py` is split so data
representation, memory modeling, evaluation, and experiment orchestration
cannot be silently conflated.
