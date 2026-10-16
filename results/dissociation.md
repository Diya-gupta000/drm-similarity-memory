# Recall vs Recognition Comparison

Decision memo for the December meeting. This is synthesis and presentation of
finalized results, not a new analysis or a record of an already-made decision.

## 1. Question

Does the best-performing similarity representation differ between false recall
and recall-unconfounded false recognition when the global-matching memory
mechanism is held fixed? Primary comparison: pooled held-out RMSE, lower is
better, using shared leave-one-list-out prediction on 51 DRM lists.

## 2. Core result

BAS had the lowest recall RMSE: **0.152068 (95% CI [0.128217, 0.175464])**. Bare DistilBERT had the
numerically lowest 2025 recognition RMSE: **0.111217 (95% CI [0.091922, 0.131171])**, almost identical
to BAS: **0.111430 (95% CI [0.094292, 0.127641])**. The stored recognition comparison is BAS minus
bare DistilBERT: RMSE difference 0.000213, 95% interval
[-0.015470, 0.016523], which includes zero.
Reversing that subtraction does not change the inclusion of zero. The data do
not justify a strong claim that DistilBERT clearly beats BAS on recognition.

| behavior | space | n_lists | rmse | ci_lower | ci_upper | mae | pearson_r | spearman_rho | rank_by_rmse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| recall | bas | 51 | 0.152068 | 0.128217 | 0.175464 | 0.129245 | 0.584768 | 0.634956 | 1 |
| recall | lsa | 51 | 0.198166 | 0.166672 | 0.230055 | 0.165909 | -0.189458 | -0.170976 | 5 |
| recall | glove | 51 | 0.191298 | 0.165213 | 0.215108 | 0.162486 | -0.054453 | -0.053430 | 3 |
| recall | transformer | 51 | 0.192746 | 0.164716 | 0.218759 | 0.161473 | -0.034387 | 0.085850 | 4 |
| recall | phonological | 51 | 0.191270 | 0.165972 | 0.214506 | 0.163097 | -0.792236 | -0.992932 | 2 |
| recognition | bas | 51 | 0.111430 | 0.094292 | 0.127641 | 0.093756 | 0.367895 | 0.372070 | 2 |
| recognition | lsa | 51 | 0.121583 | 0.103731 | 0.138624 | 0.103984 | 0.079377 | 0.057381 | 4 |
| recognition | glove | 51 | 0.117179 | 0.098060 | 0.135184 | 0.095562 | 0.213149 | 0.207621 | 3 |
| recognition | transformer | 51 | 0.111217 | 0.091922 | 0.131171 | 0.093373 | 0.370491 | 0.401801 | 1 |
| recognition | phonological | 51 | 0.121743 | 0.102947 | 0.140788 | 0.102676 | -1.000000 | -0.999955 | 5 |

Rows retain repository space order in each behavior. Display values round to
six decimals; the source CSVs retain full precision. Correlations above refer
to held-out predictions, not raw echo intensity. N and exclusion identities
are shared: Army, Citizen, City, Rubber are excluded.

## 3. Interpretive standard and supported category

- **Strong dissociation:** persuasive evidence that different representations
  lead the two behaviors, including support for the alternative recognition
  winner and suitable cross-behavior uncertainty logic.
- **Suggestive / partial dissociation:** BAS has a clearer recall advantage,
  while recognition is compatible with very similar BAS and bare-DistilBERT fit.
- **No dissociation:** the same representation clearly dominates both behaviors.

**Best-supported description: suggestive / partial dissociation.** BAS has the lowest recall
point estimate; all 4 stored BAS-minus-other recall intervals
lie below zero, but these are conditional, descriptive and unadjusted. In
recognition, 9/10 paired intervals include zero;
only bare DistilBERT versus phonological excludes zero. BAS and DistilBERT
therefore cannot be separated persuasively for recognition using these results.
There is no formal representation-by-behavior interaction test here. Different
point-estimate winners alone do not establish a statistical dissociation, and
an interval containing zero does not establish equivalence either. A robust
cross-behavior conclusion would require a separately justified comparison
that respects the different norms and their uncertainty; none is run here.

## 4. Important caveats

Recall uses Roediger 2001 `data/v1.0/appendix_b.csv:false_recall`, checked
against `data/criterion.csv:false_recall_2001`. Recognition uses
`false_recognition_2025 <- false_recognition_raw <- CD_Raw`, from the joined
criterion and Chang 2025 source. It does not use 2001 recognition,
CD_BiasCorrected, or recall outcomes. These are different behavioral criteria,
collected in different study contexts; a lower absolute recognition RMSE does
not establish that recognition is easier or that a single model predicts
recognition more accurately in a directly comparable experimental setting.
The connectors in the figure show estimates, not within-participant changes.

The bootstrap conditions on saved held-out predictions without refitting;
LOOCV training sets overlap. Each behavior uses 10000
paired list resamples and 95% percentile intervals, with seed
11001 for recall and 12001
for recognition. Pairwise intervals are descriptive and unadjusted; overlapping
marginal intervals are not themselves tests of differences.

Phonological recall RMSE ranks 2, but calibration predicts
the training mean in 50/51 folds,
with Pearson r=-0.792236 and Spearman rho=-0.992932.
Recognition has zero slope in 51/51
folds, Pearson r=-1.000000, and Spearman rho=-0.999955.
Under LOOCV a training-mean prediction moves inversely with the omitted outcome,
so competitive RMSE here is not useful list-level predictive structure or
meaningful inverse prediction. These results and calibration constraints are
retained unchanged. Predictive fit differences do not establish a neural
representation, brain mechanism, or causal explanation.

## 5. Recommended wording for poster, abstract, and paper

Across 51 commonly supported DRM lists, BAS provided the lowest
held-out RMSE for false recall under a fixed global-matching model. For 2025
recall-unconfounded false recognition, bare DistilBERT had the numerically
lowest RMSE, but BAS was almost identical and their descriptive paired
difference interval included zero. The pattern suggests that associative
strength has a clearer advantage for recall than for recognition, rather than
establishing different winning mechanisms for the two behaviors. Predictive
performance depends on how similarity is represented even when the memory
mechanism is held fixed.

## 6. December forks: documented options versus recommendations

No explicit dated December-fork list was found in the current repository.
The options below are reconstructed only from the explicit plan in
[`docs/project_plan.md`](../docs/project_plan.md), its referenced modules, the
completed audit records, and the user's optional Stadler roadmap. They are
meeting options, not previously agreed December commitments. No new scientific
fork is inferred from the ranking alone.

| Option and source | Question answered | Current motivation/status | Additional work required | Risks/limits | Meeting recommendation |
| --- | --- | --- | --- | --- | --- |
| Consolidate the confirmatory representation comparison; project plan, Primary question / Confirmatory representation comparison | How does representation affect fixed-model prediction across the two criteria? | Both finalized CV analyses exist; the present memo separates recall advantage from recognition near-tie. | Review the wording and figure; integrate the separately committed Week 13 presentation milestone through normal project review. | No interaction test; no clear recognition winner. | Foreground representation matters, with suggestive contrast as a secondary framing. |
| Optional Stadler robustness; user's roadmap and data/criterion/README.md | Does the qualitative pattern transfer to another published criterion set? | The documented, checksum-protected 36-list dataset is acquired; this robustness analysis has not been run. | Specify criterion, support, calibration/evaluation and uncertainty before inspecting robustness results. | Smaller, different norm set and support; not a participant-level replication. | Highest-priority optional analysis if time permits; keep separate from the finalized primary results. |
| Use completed list-level diagnostics; project-plan Outcomes and evaluation, notes/residuals.md, results/task_d/TASK_D.md | Where do predictions fail, and how do susceptibility ranking and candidate identification differ? | Saved-prediction residual and closed-set lure audits are already completed; results/item_level.csv contains list-level outcomes. | Discuss existing examples first; specify any additional diagnostic question before computing it. | Selected residuals are exploratory; closed-set lure identification is not unrestricted generation; BAS candidate scoring is unavailable. | Use completed audits as limitations and hypothesis generators, not new dissociation evidence; do not rerun completed work by default. |
| Representation mixtures/weights; project-plan Confirmatory/exploratory boundary and experiments/weighting_feasibility.py | Do combinations improve held-out performance beyond single spaces? | The plan explicitly reserves this exploratory scope; no weighting model is implemented. | Approve a nested training-only selection protocol, shared outer tests, baselines and fixed mechanism. | Overfitting and analysis-selection risk; small list sample; new scope. | Defer until a separate design and time budget are agreed. |
| Transformer/LLM behavioral experiment; same plan section and experiments/transformer_comparison.py | Does a model's generated false-memory behavior resemble human behavior? | Explicitly planned as exploratory, distinct from embedding geometry; no such experiment is implemented. | Specify prompts, samples, outcomes and evaluation independently. | Does not validate the current embedding-based recognition comparison; substantial additional scope. | Keep separate and defer for the present decision point. |
| Orthographic representation; project-plan Confirmatory representation comparison and similarity/orthographic.py | Does another similarity representation add explanatory coverage? | Orthographic similarity remains a planned sixth representation, outside the finalized five-space comparison. | Specify and validate a new representation and its coverage under a separately approved comparison. | Would create a new analysis; must not silently change the finalized support or headline. | Defer; preserve the existing five-space milestone. |

There is no documented fork requiring us to replace the primary RMSE with a
correlation metric, change calibration after the phonological fallback, or
rename closed-set identification as intrusion generation. Those are not
recommendations of this memo.

## 7. Recommendation for the joint decision meeting

Adopt the conservative near-tie interpretation for recognition and use
“representation matters under a fixed mechanism” as the main poster/abstract
message. Present the recall-versus-recognition contrast as suggestive, with
BAS's clearer recall advantage and the phonological diagnostic visible. Review
the completed residual and Task D audits as separate capabilities and caveats.
If there is capacity for one optional extension, agree a prospective Stadler
robustness protocol first; otherwise finish the existing presentation and
preserve the exploratory forks for later. This is a recommendation, not a
record that the team has selected a fork or completed optional work.

## 8. Open questions for the meeting

- Should the title foreground representation effects, with the suggestive
  recall/recognition contrast explained in the text rather than a strong
  dissociation claim?
- Is the descriptive near-tie framing sufficient for the poster and abstract,
  or does the team want a separately designed cross-behavior test before any
  stronger claim?
- Is there time for the optional Stadler analysis after a written protocol,
  and which criterion and support would that separate analysis use?
- Which already completed residual and closed-set examples best communicate
  limitations without conflating list susceptibility with lure identification?
- Should weighting, orthographic comparison and LLM behavioral work remain
  deferred until after the current presentation milestone?

## Sources, figure caption, and reproduction

![Recall versus recognition](../figs/recall_vs_recognition.png)

**Caption.** Five similarity spaces predict the two published criteria under
the same fixed global-matching model on 51 common lists. Points
show pooled held-out RMSE with 95% paired-bootstrap percentile intervals;
lower is better. Lines connect estimates descriptively, not an experimental
interaction test. All spaces and their original uncertainty are retained;
phonological calibration largely predicts the training mean.

The figure reads `results/recall_cv/metrics.csv` and `bootstrap_intervals.csv`,
and their counterparts in `results/recognition_cv/`. Interpretation also reads
both `pairwise_rmse_differences.csv` files; verification reads `support.csv`,
`fold_predictions.csv`, `provenance.json`, and the approved criterion sources.
It verifies input/output hashes, shared support, saved-outcome identity,
held-out metrics and paired-bootstrap calculations without fitting any model.

The current base checkout (drm-similarity-memory) lacks Week 13's
`results/headline_comparison.csv`, `results/headline_qc.csv`, `results/README.md`,
`docs/week13_validation.md`, and `run_all.py`. Those artifacts were inspected
in Git at the existing Week 13 branch; they are not restored, regenerated,
merged, or modified by this task. The figure instead uses the explicitly allowed
finalized per-behavior sources, retaining the same values. No existing
recall/recognition outputs or scientific definitions are changed.

Run `.venv/bin/python -m tools.build_dissociation_figure` to regenerate both
artifacts. The PNG uses Agg, DejaVu Sans, fixed 300 dpi and static metadata for
deterministic rendering in the recorded dependency environment. This is a
presentation/decision-support output; no optional robustness, weighting, or
behavioral LLM experiment is performed.
