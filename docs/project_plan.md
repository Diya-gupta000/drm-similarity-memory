# Current scientific project plan

## Week 6 final release — 2026-10-21

The approved 51-foil release is frozen at `data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json`. Both schedule attestations are complete; 99 release tests passed. The signed plan/protocol source versions are archived as checksum-matching evidence in `data/qc/week6_2026-10-19/github_submission_2026-10-21/approved_source_snapshots/`. See the submission README for the relation between this main-branch plan and those signed sources. The approved numerical/POS rules and 9,180-call protocol are unchanged; final experimental settings and actual-input dry runs remain pending.

## Earlier reconciliation status — 2026-10-21 (superseded by the final release above)

*Superseded: both schedule attestations were later completed and the release was frozen, as recorded in the Week 6 final release section above; the text below is retained as history.*

The user has now supplied [the revised October 2026 ASI schedule](schedules/Diya%20%2B%20Phoebe%20ASI%20Schedule%20%E2%80%94%20revised.pdf). Its core document design and 9,180-call workload agree with this plan/protocol. See `data/qc/week6_2026-10-19/schedule_received_2026-10-21/discrepancy_report.md` for page references and remaining ambiguities. Separate Phoebe and Diya schedule-verification attestations remain unsigned; final release is not yet verified or frozen.

The current scientific decision record approves all 51 foils, including Long–okay, Man–cent, Slow–bare, Window–salary, King–fuel and Music–trust, with the uniform ±1.00 Zipf limit, strict intended-POS matching and documented lexical clarification. Approved intended targets are 39 nouns, 11 adjectives and one verb, including Wish as verb. The authoritative original scientific receipt remains `data/qc/week6_2026-10-19/joint_approval_2026-10-21/scientifically_approved_51_NOT_FROZEN.json`; the current schedule-attached record is `data/qc/week6_2026-10-19/schedule_received_2026-10-21/approval_records.json`. Historical “missing schedule,” unapproved-policy, earlier assignment and POS-status passages below are superseded by this addendum, not new scientific decisions. Final implementation settings and actual-list dry runs remain separate Week 7 prerequisites. No behavioral-model outcomes had been collected at the time of that approval.

## Preserved earlier review history

## Primary question

Which representation of similarity best predicts published human false-recall
and false-recognition rates in the source of 55 DRM lists when the memory
equation is held fixed? The primary five-space comparison uses the 51 matched
complete lists; representation-specific secondary samples can differ.

The unit of analysis is one DRM list. The input for a representation is the
similarity between that list's critical lure and each of its 15 studied words.
The held-out outcomes are the continuous published 2001 `false_recall` rate
and the finalized 2025 `false_recognition_2025` criterion in `data/criterion.csv`,
exactly copied from Chang `false_recognition_raw` (CD_Raw). The historical
linear baseline retains its separate 2001 recognition outcome unchanged.

## Confirmatory representation comparison

The approved human-memory arm uses exactly five similarity representations:

1. USF backward associative strength (BAS), operationalized by the frozen
   published Roediger Appendix A BAS values in the primary comparison;
2. pretrained TASA LSA;
3. GloVe static embeddings;
4. bare DistilBERT; and
5. phonological similarity.

Orthographic similarity is outside project scope, not a planned sixth space or
a missing completion requirement. The unused code placeholder is retained for
compatibility only. The separately acquired raw-USF lookup remains a BAS audit
resource; it is not silently substituted for published Appendix A values.

Every method must produce one lure-to-studied-word similarity for each of the
15 positions. Representation-specific substitutes such as studied-word-to-
studied-word cohesion or human gist ratings are not interchangeable with this
contract.

## Frozen global-matching specification: completed linear descriptive baseline

Completed linear single-space descriptive/in-sample analysis: published Roediger Appendix A BAS,
TASA LSA, GloVe, DistilBERT bare, and phonological similarity.

Activation is A_lr = sum_{i=1}^{15} s_r(c_l, w_li). For BAS,
s_BAS(c_l, w_li) = BAS(w_li -> c_l), taken unchanged from versioned Appendix A.
Every position contributes once. Native scores, including negative cosines, are
unchanged. No imputation, scaling, truncation, or coverage adjustment is allowed.
External-USF BAS remains a separate provenance/QC implementation.

Primary support is the dynamically computed intersection of complete 15-pair
lists across all five spaces. Secondary analyses use each space's own complete
support and must not be compared as identical samples.

The observation model is y_hat = a + b A, fit separately for recall and
recognition by least squares with unrestricted intercept and b >= 0. A negative
unconstrained slope becomes zero; constant activation also gives b=0 and
intercept=mean(y). Predictions are never clipped. This task fits on the full
analysis sample: descriptive/in-sample calibrated baseline, not held-out or
cross-validated performance. Pearson and Spearman compare raw activation to y.

## Completed cubic human-memory comparisons

The completed held-out representation comparisons and any separately approved
future weighting analysis follow
[`models/SPEC.md`](../models/SPEC.md):
E_lr = sum_{i=1}^{15} [s_r(c_l, w_li)]^3, with fixed, sign-preserving exponent 3.
This is distinct from the completed linear A_lr baseline above; its documentation
and descriptive/in-sample results remain valid and are not MINERVA-2 results.
The cubic mechanism is implemented in `models/echo.py`; the completed recall
and 2025 recognition runners apply it to all five spaces under their respective
[recall](recall_cv_design.md) and [recognition](recognition_cv_design.md) designs.
Historical pending-implementation text in the preserved model specification
predates these completed milestones; its equation and calibration constraints
remain unchanged.

Calibration has the shared affine form y_hat = a + b E. Fit coefficients separately
for each space × outcome × training fold using training observations only, then
apply unchanged to held-out intensity. Single-space and weighted comparisons
must use identical outer test observations. The Week 11 recall CV design is now frozen in `docs/recall_cv_design.md`: shared
LOOCV and paired list bootstrap. The 2025 recognition extension reuses that
framework under `docs/recognition_cv_design.md`, with seed 12001 fixed before
results and the user-authorized CD_Raw criterion replacing the older SPEC
outcome for this experiment only. Weighting remains unimplemented.

## Outcomes and evaluation

The primary outcomes are continuous, never thresholded into classes. The
prespecified metrics are:

- RMSE;
- MAE;
- Pearson correlation; and
- Spearman correlation.

`eval/cross_validation.py` owns leakage-safe split and out-of-fold prediction
logic. `eval/bootstrap.py` owns uncertainty estimation, and
`eval/error_analysis.py` owns list-level residual diagnostics. Cross-validation
and bootstrap are implemented for Week 11 recall and 2025 recognition; the
post hoc residual analysis reuses their validated out-of-fold predictions and
keeps its gist comparisons exploratory.

False recall and false recognition are separate confirmatory experiments so
that neither outcome is used to tune or redefine the other.

## Completed supplementary human analyses

Task D (`experiments/lure_ranking.py`, `results/task_d/TASK_D.md`) distinguishes
across-list susceptibility ranking from closed-set identification among the
published lure vocabulary. BAS candidate identification is unavailable because
cross-candidate associations are missing; this is not zero accuracy. These
results do not establish prediction of unrestricted human intrusions.

The residual analysis (`results/item_level.csv`, `notes/residuals.md`) is a
post hoc list-level diagnostic of saved held-out predictions, not participant-
or trial-level intrusion prediction. Gist associations and selected errors are
exploratory, and phonological zero-slope behavior is a training-mean fallback.

## Confirmatory/exploratory boundary

Confirmatory work consists of the single-representation human recall and human
recognition comparisons under the cubic MINERVA-2 equation in
[`models/SPEC.md`](../models/SPEC.md) and prespecified evaluation. The completed
linear descriptive baselines remain a separate analysis.

Exploratory work may examine mixtures of representations or feasibility of
learned weights. Such work must use nested training-only selection, must report
single-representation baselines, and must not be presented as the primary
comparison. Their structural mechanism must follow
[`models/SPEC.md`](../models/SPEC.md). `models/weighting.py` and `experiments/weighting_feasibility.py`
reserve this scope; no weighting model is implemented.

The LLM behavioral false-memory experiment is separate from the human analysis.
Its final form is the NVIDIA Nemotron 3.5 Lightning v0.1.1 context-length study
([protocol](asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/README.md),
[analysis](../results/asi_nvidia_12_list_v1/lightning_v011_analysis_2026-12-08/README.md)).
An earlier small-model protocol, [`docs/transformer_protocol.md`](transformer_protocol.md),
was superseded and is kept only as provenance for the Week 6 foil approval. The
LLM study is distinct from using DistilBERT embeddings as a similarity
representation for the human analysis, and it must not replace, tune, or
contaminate human outcomes or held-out predictions.

An MLP is neither required nor planned for the confirmatory analysis. If a
future authoritative plan introduces one, it must be labeled exploratory and
implemented outside the MINERVA-2 confirmatory model.

## Reproducibility and data authority

Analysis must read the immutable `data/v1.0/` release and verify its manifest.
`data/verified/` is the promoted source for that release; entry, raw, and QC
directories document provenance and are not to be rewritten by analysis code.
Precomputed embedding artifacts must retain model, source-data, normalization,
coverage, and checksum metadata.

The completed linear descriptive/in-sample single-space outputs are stored in results/single_space_baselines/.

## Week 6 document-preparation evidence


The historical Week 6 input review confirmed a separate (later superseded) LLM behavioral experiment using
51 matched DRM lists, 15-word full-list and zero-word control documents, document
lengths of 512, 2,048 and 4,096 tokens, and 10 filler versions per list × condition
× length. Each full-list document receives one recall call and three recognition
calls (studied target, critical lure, unrelated foil); each zero-word document
receives two recognition calls (critical lure and unrelated foil) and no recall.
This gives 3,060 documents and 9,180 planned calls. These requirements and the
remaining foil, filler, token-accounting and implementation decisions are recorded
in [the transformer protocol review](transformer_protocol_review.md). The separate
latest revised ASI schedule is unavailable, so agreement with that document cannot
be independently verified. The ±1.00 foil-policy comparison is a proposal, not
adoption or final approval; no transformer experiment has been run. This does not
change the frozen human-memory comparisons or finalize experimental inputs.

The latest provisional manifest has all 51 assignments, including Long–app,
Man–cent and Slow–hall; both uniform ±1.00 Zipf and lexicalized-shortening
allowance remain proposed scientific decisions. The document-contamination gate
is now mandatory in the data-only transformer preparation entry point, with
token/decode, complete-prompt/capacity and deterministic retry checks. The current
technical request specifies seeded random alphanumeric filler; a reproducible
factory now supplies it without a natural-text corpus. An isolated tokenizer-only
runtime pinned a small instruction-tuned model revision (superseded; no longer in this repository).
Actual-tokenizer dry runs on 24 invented-list documents pass exact lengths, order,
contamination, repeatability and complete-prompt capacity, using the checkpoint's
32,768-token limit rather than its generic 131,072-token tokenizer metadata.
No model weights or experimental responses are used. These tests do not approve
scientific foils, filler placement, prompt wording/target rotation or actual
decoding budgets, and do not certify a finalized experimental configuration.
Joint scientific approval, a versioned approved-input dry run and the remaining
implementation decisions in the protocol review precede freezing/pilot trials.
