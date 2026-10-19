# Human-memory arm: independent local audit and completion assessment

## Post-merge runner note — 2026-10-19

The historical validation record below describes the narrower Week 13 runner
before integration with the project-wide reproduction workflow. The current
`run_all.py` default regenerates the complete final inventory, while
`run_all.py --headline-only` preserves the independently validated recall plus
recognition headline workflow, its protected-directory checks, and its optional
`--output-root` and `--work-dir` paths. This packaging integration changes no
criterion, support rule, model equation, calibration, or saved scientific value.

## Integrated release validation — 2026-10-16

**Current status: READY TO FREEZE for paper and presentation review. B1 is
RESOLVED; no release-packaging or scientific blocker remains in this candidate.**
The current review branch is `codex/human-arm-release-integration`. The reviewed audit was preserved
separately in `94aac90f3c96d83ceba279128632d434dc59700b` before normally merging the approved Week 13
commit `5d379c40a960c656e1e2e23a5c8f32e160b118a8`. Merge `65fa7f5e24b75923c9ccfc89615a0e4305f1d8c9` retains both histories; this dated addendum is
recorded in a subsequent release-validation commit. No push or merge into main is part of this validation.

The combined suite passed **322 tests**, with 244 existing plotting/parser
warnings. Fresh command-line reproduction of recall, recognition, Task D,
residual/gist diagnostics, headline outputs and dissociation artifacts yielded
33 comparisons: **30 byte-identical, three provenance-only differences**.
The latter contain only current commit/working-code hashes; original canonical
provenance was not replaced. Two fresh run_all.py runs matched all five approved
Week 13 headline artifacts exactly, including PNG SHA-256
`0a5a9eb6899d28bff9c9bfe7bbfa2f1150c0a308827b2d91827c7dcdf988d7c6`.
Two fresh dissociation runs also matched, including the editorially updated memo.

Both frozen three-file source manifests, all four representation-cache hashes,
complete Appendix A/B and cross-table validation, Chang/Stadler source validation,
and all 275 joined criterion values passed. All 142 protected pre-integration
file hashes remain unchanged. The headline table has ten behavior/space rows
on common N=51 support, and all 100 QC values match with zero mismatches.
No frozen data, representation, exponent, model specification, calibration,
criterion, CV/statistical procedure or established scientific value changed.
The README conflict was resolved by retaining both the audited documentation
and the Week 13 instructions; no scientific file conflict occurred.

`run_all.py` regenerates recall, recognition and the Week 13 headline package
only. Task D, residual/gist diagnostics and the dissociation figure/memo are
separately reproduced by their existing documented entry points; they are not
silently added to run_all.py. The command lines and exact comparison hashes are
in the evidence JSON's `integration_validation` record. Historical fields there
retain the original 301-test pre-integration audit unchanged.

The documented stimulus mismatches, published-versus-raw BAS provenance,
conditional/unadjusted uncertainty, recognition near-tie, closed-set scope and
phonological fallback remain reporting limitations, not unresolved computation
errors. Stadler robustness and other exploratory extensions remain optional
and were not run. The validated branch is available for review before any
release tag, publication, push, or main integration is authorized.

## Preserved pre-integration audit

The following record describes the earlier audit at its stated HEAD. Its
missing-package finding and original test/hash records are retained as history;
the integrated validation above supersedes B1's prior unresolved status.

Audit date: 2026-10-16 (America/Los_Angeles). Branch: `phoebe/dissociation-figure-writeup`.
Audited HEAD: `efa6d9babc996bda2a10dfd3d0d421aa03216122`. The initial working tree was clean.
This is a local verification independent of saved output values through fresh
execution and independent arithmetic, not an independent laboratory replication.
No branch switch, merge, reset, commit, push, scientific fix, or new experiment
was performed. Documentation changes remain uncommitted.

## Historical pre-integration decision

**The approved five-representation scientific arm is complete and reproducible
for its stated published-norm tasks. No scientific coding error or changed
numerical result was found. Its datasets and experimental results can be frozen
without expanding the representation set or running new experiments.**

**The entire paper/presentation release is not yet a complete single-checkout
package on this branch.** The completed Week 13 headline table, QC, figure,
results overview and `run_all.py` are absent here. They exist on the separate
`phoebe/week13-headline-result` branch at `5d379c4`; integration is a release
packaging blocker under the earlier Week 13 success criterion, not missing
scientific research. This audit does not merge, import or regenerate that work.
Documentation review and authorized integration should precede tagging the final
combined release. No additional scientific experiment is required merely to
repair that packaging gap.

## Classified historical findings

| ID | Classification | Finding and disposition |
| --- | --- | --- |
| B1 | BLOCKING (combined release packaging only) | Week 13 headline outputs and run_all.py are missing from this branch. Integrate the existing reviewed milestone separately and verify the final combined checkout before freezing the complete presentation package. No merge was attempted. |
| N1 | NON-BLOCKING, corrected | The project plan and meeting memo implied a sixth orthographic representation. Current documentation now specifies exactly five; unused placeholders and published orthographic covariates are not a missing project representation. |
| N2 | NON-BLOCKING, corrected/clarified | Linear-baseline documentation incorrectly said cubic CV was unimplemented and folds unselected; README omitted Task D. Both completed cubic analyses and completed supplementary analyses are now linked, preserving the distinct in-sample linear baseline. Historical specification/audit status text is explicitly identified as historical, not a current missing experiment. |
| N3 | NON-BLOCKING provenance limitation | Primary BAS is frozen published Appendix A BAS, not a byte-equivalent reconstruction from all raw-USF pairs. The existing source QC documents publisher-specific norming, missing exact pairs and numerical differences. Attribution now makes this operational definition explicit. A claim of exclusively raw-USF scoring would need a different, separately approved analysis. |
| N4 | NON-BLOCKING scientific limitation | Five cross-study stimulus discrepancies are real workbook/table differences; four remain in primary support. This could affect close recognition rankings. Disclose the mismatch and avoid claiming identical presented stimuli across studies. No source was corrected. |
| N5 | NON-BLOCKING interpretation limit | Closed-set lure identification is not unrestricted human intrusion prediction. BAS identification remains unavailable, not zero. Phonological negative prediction correlations reflect training-mean fallback. Existing Task D/residual caveats are accurate and retained. |
| N6 | NON-BLOCKING uncertainty limit | List-bootstrap intervals condition on predictions; overlapping LOOCV training sets, criterion/representation uncertainty and participant sampling are not fully modeled. Pairwise comparisons are descriptive/unadjusted. A formal cross-behavior interaction or equivalence claim is not established. |
| N7 | NON-BLOCKING metadata-only difference | Three provenance JSON files differ only in recorded commit and/or working-code hashes. All scientific tables, reports and Task D images reproduced byte-for-byte; historical provenance was preserved. |
| O1 | OPTIONAL | A separately specified 47-list sensitivity excluding Flag, High, Lion and Rough would assess stimulus-mismatch influence, using the same fixed mechanism and calibration family. This audit neither runs it nor changes the primary 51-list support. |
| O2 | OPTIONAL | The acquired 36-list Stadler source can support separately designed robustness work; that analysis is not completed or claimed here. |
| O3 | OPTIONAL, beyond required human-arm scope | Weight mixtures and behavioral LLM experiments are separate exploratory branches. Unrestricted intrusion prediction would require observed intrusion outcomes and broader candidate/association data. None is needed to finish the approved five-space norm-prediction arm. |

No actual scientific formula error, leakage failure, failed test, or mismatched
scientific output was found. The findings above distinguish an integration task,
reporting limitations and optional future research rather than treating every
unimplemented placeholder as required work.

## Completed required components

- Exactly five primary representations: USF BAS (operationalized by the frozen
  published Appendix A values), TASA LSA, GloVe, bare DistilBERT, phonological.
  No orthographic sixth space is approved or required. Neutral-carrier
  DistilBERT is resource/QC material, not another primary representation.
- Frozen 55-list stimuli and criteria, compact representation resources,
  provenance, complete-list coverage checks, and an outcome-independent
  five-space intersection of 51 lists. Army, Citizen, City and Rubber are
  excluded dynamically because a required representation is incomplete.
- Fixed cubic echo E=sum_i s_i^3 over exactly 15 native signed similarities;
  no exponent tuning, clipping, normalization substitution, or learned weights.
- Separate finalized recall and CD_Raw recognition comparisons: identical
  sorted LOOCV support, 50 training lists per fold, 255 predictions per behavior,
  unrestricted intercept, nonnegative slope and no prediction clipping.
- Pooled held-out RMSE primary; MAE and held-out prediction Pearson/Spearman
  secondary, with raw-echo correlations separately labeled. Rankings and
  all ten paired RMSE differences are preserved.
- Task D: across-list susceptibility ranking and a distinct fixed-vocabulary
  critical-lure identification benchmark, with candidate availability,
  studied-word exclusions, deterministic ties, and explicit BAS unavailability.
- List-level residual and verified-gist diagnostics: 550 rows (55 lists × five
  spaces × two outcomes), 510 eligible predictions and 40 excluded rows with
  unavailable prediction/error-rank fields. The filename item_level.csv does
  not make these participant- or trial-level outcomes.
- A cautious recall/recognition figure and decision memo, with the recognition
  near-tie and phonological diagnostic retained. These are presentation outputs,
  not an additional confirmatory experiment.

The linear baseline is sum_i s_i with full-sample calibration and both 2001
outcomes. It remains descriptive/in-sample. It is not relabeled as cubic CV,
and its recognition criterion is not confused with primary 2025 CD_Raw.

## Stimulus and outcome source audit

The preserved Chang workbook's SHA-256 matches the acquisition record:
`d731000c39ca53b6733f02965576e41b489321c59297c8bf664c38c8a6fd6361`.
Its data sheet was read directly as XLSX XML without editing it. All 55
CD_Raw, CD_BiasCorrected and MGS values agree numerically with the cleaned CSV
at float64 precision (maximum absolute difference zero for each field).
The joined criterion table also retains all 275 cleaned-source value strings
exactly; both frozen manifests and the existing validators passed.

All 825 studied-word positions were compared after case/whitespace normalization.
Exactly the documented five lexical differences were found:

| List | Position | Chang workbook | Frozen Roediger stimulus | In primary 51? |
| --- | --- | --- | --- | --- |
| Army | 3 | united sates | United States | no |
| Flag | 15 | pennant | pendant | yes |
| High | 9 | moon | noon | yes |
| Lion | 4 | tamber | tamer | yes |
| Rough | 11 | ragged | rugged | yes |

The primary scorers consistently use frozen Roediger stimuli; the Chang
list-level recognition outcomes are copied by list identity. This is a valid,
reproducible operational analysis, but it does not establish that the actual
studied words presented in both studies were identical. The workbook alone
cannot decide whether a mismatch is a source typo or a participant-materials
change. Army is already absent from the common sample; Flag, High, Lion and
Rough remain. Changes in their semantic or phonological scores could matter
especially when the recognition winner differs from BAS by very little.

Recommended sensitivity (OPTIONAL): first document the question, sample and
uncertainty procedure, then separately rerun the same fixed model/calibration
on the 47 remaining commonly supported lists for both behaviors. Report whether
the descriptive BAS/DistilBERT pattern persists; do not replace or select the
primary analysis on this result. A stronger alternative would verify actual
presented materials before defining a separate matched-stimulus analysis.
No such sensitivity or source correction was performed in this audit.

Recognition uses false_recognition_2025 <- false_recognition_raw <- CD_Raw.
It does not substitute 2001 recognition, bias-corrected recognition or recall.
Recall uses frozen Appendix B false_recall, checked against false_recall_2001.
Both source loaders and the independent audit verified list identity and values.

## Item-level and paper-facing claim audit

| Ability | What the current evidence supports | What it does not establish |
| --- | --- | --- |
| Across-list susceptibility | Predicting/ranking published rates across known lists, with the published lure used as the probe. Core CV uses pooled RMSE; Task D separately reports ranking correlations. | Identifying unknown intrusion words or participant-level errors. |
| Closed-set lure identification | Ranking the known published lure among the fixed 55-lure vocabulary after excluding that list's studied words; the semantic/phonological scorers share 51 eligible lists. | Unrestricted generation, new arbitrary candidates, or independent validation of an unrestricted retrieval process. |
| Unrestricted human intrusions | No such prediction is validated by these datasets/outputs. It is outside the required completed arm. | Any paper claim that the closed-set task predicts all human intrusion behavior. |

GloVe identifies 45/51 published lures, DistilBERT 42/51, LSA 37/51 and
phonological 2/51 in the closed set. BAS has only the answer-specific published
associations, not the full cross-candidate matrix; its identification estimates
are NA with unavailable_not_zero_accuracy flags. Treating its singleton
scoreable answer as a candidate set would manufacture perfect performance;
the implementation correctly refuses that inference. The GloVe–DistilBERT
paired top-1 interval includes zero; the point-estimate ranking is not a claim
of reliably better unrestricted generation.

Phonological calibration has zero slopes in 50/51 recall folds and 51/51
recognition folds. A leave-one-out training mean moves inversely with the omitted
outcome, explaining the strongly negative held-out correlation without test-
outcome leakage. Competitive RMSE therefore does not imply useful list-level
structure, and the inverse correlation is not a psychological mechanism.
Residuals use observed-minus-predicted; historical linear outputs explicitly
use the opposite sign. The notes correctly label these conventions and treat
gist associations and selected worst errors as exploratory, not causal evidence.

## Independent reproduction and numerical verification

All four analyses ran with their unchanged default scientific settings in new
temporary output directories. Canonical paths were never used as destinations.
The audit performed full-byte and SHA-256 comparisons. The machine-readable
[evidence file](human_arm_audit_evidence.json) preserves both hashes for all
26 compared artifacts: **23 byte-identical**, three provenance-only differences.

| Analysis | Artifact comparison | Outcome |
| --- | --- | --- |
| Recall CV | Six CSVs plus README | All seven byte-identical; provenance differs only in commit/code_hashes. |
| Recognition CV | Six CSVs plus README | All seven byte-identical; provenance differs only in commit/code_hashes. |
| Task D | Four CSVs, TASK_D.md, PNG and SVG | All seven byte-identical; provenance differs only in code_commit. |
| Residual audit | item_level.csv and residuals.md | Both byte-identical, including numerical values, selected examples and intervals. |

Recall bootstrap: 10,000 paired list samples, seed 11001. Recognition: 10,000,
seed 12001. Task D: 5,000, seed 20261015. Residual/gist audit: 10,000, seed 13001.
All use their existing percentile procedures; their scope/uncertainty is not
silently homogenized. No optional or alternative settings were selected.

Independent arithmetic (rather than simply rereading saved summaries) checked:

- Dynamic support equals the same sorted 51 identities for recall and recognition.
- Every saved fold coefficient equals the constrained least-squares fit computed
  directly from the other 50 raw scores/outcomes; predictions equal a+bE.
- Outcomes match the authoritative criterion loader and no prediction is clipped.
- RMSE, MAE, Pearson, Spearman, zero-slope counts and ascending minimum-tie ranks
  agree with saved metrics. These checks use the original observations, not
  rounded README numbers.
- Explicit NumPy bootstrap indices with each fixed seed reproduce RMSE bounds
  and all paired-difference quantiles to floating-point arithmetic precision.
  Independently recomputed arithmetic used at most 1e-15 tolerance; regenerated
  artifact comparisons themselves required exact bytes, not tolerance.
- Residual arithmetic, absolute-error ranks and BAS-unavailability flags agree
  with saved rows. Existing leakage/perturbation tests verify that changing one
  held-out outcome does not change that fold's training fit or prediction.

The full pytest suite passed **301 tests**, both before and after the editorial
corrections, with 244 existing Matplotlib/Pyparsing warnings and zero failures.
No tests or analysis functions were changed. Both three-file frozen manifests,
complete Appendix A/B validation, Chang and Stadler source validators, and the
275-value joined criterion validator passed. Metadata SHA-256 checks also passed
for BAS, LSA, GloVe and DistilBERT compact resources.

## Reproduction commands and environment

Read-only validations:

```sh
.venv/bin/python -m pytest -q --disable-warnings
.venv/bin/python -m tools.verify_checksums data/v1.0/SHA256SUMS
.venv/bin/python -m tools.verify_checksums data/criterion/SHA256SUMS
.venv/bin/python -m tools.validate data/v1.0/appendix_a.csv --appendix-b-file data/v1.0/appendix_b.csv --complete-tables
.venv/bin/python -m tools.validate_criterion data/criterion/chang_2025.csv --dataset chang
.venv/bin/python -m tools.validate_criterion data/criterion/stadler_1999.csv --dataset stadler
.venv/bin/python -m tools.build_criterion_table --check
git diff --check
```

Fresh-directory runner calls used (inside a temporary-directory context):

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from experiments import human_recall, human_recognition, lure_ranking, residual_analysis
with TemporaryDirectory() as directory:
    root = Path(directory)
    human_recall.run(root / "recall")
    human_recognition.run(root / "recognition")
    lure_ranking.run(root / "task_d")  # unchanged default 5,000/20261015
    residual_analysis.run(root / "item_level.csv", root / "residuals.md")
```

Python: 3.9.6 (default, May 22 2026, 11:13:45)
[Clang 21.0.0 (clang-2100.1.1.101)]

Platform: macOS-26.6.2-arm64-arm-64bit

Packages: {'numpy': '1.26.4', 'pandas': '2.2.3', 'scipy': '1.13.1', 'matplotlib': '3.9.2', 'pytest': '8.4.2'}

Reproduction was on the current local pinned environment, not a separate-
machine or participant-level replication. Canonical provenance files retain
historical commit/code hashes; replacing them merely to eliminate metadata
differences would destroy the original record and was not done.

## Documentation-only changes and preserved artifacts

Current documentation now states exactly five representations, links both
completed cubic comparisons plus Task D/residual work, distinguishes historical
linear/full-sample results and criteria, and clarifies the primary BAS source.
Orthographic published covariates and the unused module were retained as
historical data/code, not presented as a planned representation. The immutable
model specification was not edited; active documentation explains its stale
status paragraphs and points to the finalized designs.

The meeting memo's sixth-space option was removed in both its Markdown and its
presentation text template. The only source-code-file change is string wording
in tools/build_dissociation_figure.py; its parsed executable structure, numeric
constants, plotting and statistical logic are unchanged after normalizing
editorial string contents. The corrected memo regenerates exactly, and its PNG
remains byte-identical. No experiment was rerun into canonical locations.

The pre-audit 184-file data/method/result/test/tool inventory retains 182 exact
hashes; the two documented exceptions are the editorial memo and its string
template. All frozen data, experimental code, tests, canonical numerical tables,
Task D report/images, residual note, CV READMEs/provenance and figure bytes remain
unchanged. Research log/public update changes are separately required session
records and do not alter scientific results. Exact changed paths are reported
in the final response and Git status. No substantive scientific fix was made.

## Final freeze recommendation

Freeze the approved five-space scientific datasets and results, preserving
these limitations and the existing output provenance. Use a conservative
representation-effects narrative: BAS is strongest on recall under the primary
metric, while bare DistilBERT and BAS are nearly tied for recognition under the
paired uncertainty. Do not claim a neural mechanism, a strong formal dissociation,
raw-USF equivalence, identical cross-study stimuli, or unrestricted intrusion
prediction. Review the documentation corrections and integrate the existing
Week 13 package through an authorized separate action before freezing the
single-checkout paper/presentation release. Additional orthographic work is
not a requirement; the optional sensitivities/extensions remain optional.

## Exact artifact-hash comparison

| Analysis / file | Canonical SHA-256 | Regenerated SHA-256 | Match |
| --- | --- | --- | --- |
| recall/README.md | 497a34729451946c02b09b340837d1e9e0bfad7373e173d5e92c9189163abe8e | 497a34729451946c02b09b340837d1e9e0bfad7373e173d5e92c9189163abe8e | byte-identical |
| recall/bootstrap_intervals.csv | 1b55cd02781f776938e3c7acc1b94029433727bfaf38b39bd9f18c534e12c074 | 1b55cd02781f776938e3c7acc1b94029433727bfaf38b39bd9f18c534e12c074 | byte-identical |
| recall/fold_predictions.csv | b8cfb1bd181df08a15618e4537aa4e74bc9e940255e757d1422e461811221d41 | b8cfb1bd181df08a15618e4537aa4e74bc9e940255e757d1422e461811221d41 | byte-identical |
| recall/list_scores.csv | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 | byte-identical |
| recall/metrics.csv | 3a9560d9614493cc9413aa7619704e9b38945ce71f9b932a117e4cf1907e0816 | 3a9560d9614493cc9413aa7619704e9b38945ce71f9b932a117e4cf1907e0816 | byte-identical |
| recall/pairwise_rmse_differences.csv | 627b81bc441638c66098df747bd19073e5e414ccf50057c8d992e0c01368e68c | 627b81bc441638c66098df747bd19073e5e414ccf50057c8d992e0c01368e68c | byte-identical |
| recall/provenance.json | 649e4acef1389508b8d2aa092444260120d9cb65bb2c1d8407e478072ef94d42 | 43014029a15d1a700e99aa6bd333db7c257e9ef0292050aedfddfad5c7edcd86 | metadata only: code_hashes, commit |
| recall/support.csv | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac | byte-identical |
| recognition/README.md | 44565d5bda856e4fc2d213f6b0acdf299a8a8a9ac2c575011cbc3a332bee0932 | 44565d5bda856e4fc2d213f6b0acdf299a8a8a9ac2c575011cbc3a332bee0932 | byte-identical |
| recognition/bootstrap_intervals.csv | c3f3a8b03d032d51521d588a5ba855a13ef8432814b28ed3cfc8989871e4744d | c3f3a8b03d032d51521d588a5ba855a13ef8432814b28ed3cfc8989871e4744d | byte-identical |
| recognition/fold_predictions.csv | c3d3514ffa645c90785195563a3308bd7a0c4d0106e810b55d30a3d5d3f31f88 | c3d3514ffa645c90785195563a3308bd7a0c4d0106e810b55d30a3d5d3f31f88 | byte-identical |
| recognition/list_scores.csv | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 | e3b4f04328d3a4461b05dcb965228e810ce48286a3feae5d797d2b29b68ad176 | byte-identical |
| recognition/metrics.csv | 9c80f5a32a5f17d9e8b454ab3db9f5bc811ac86ab0837d4b451f22dd4f8d6052 | 9c80f5a32a5f17d9e8b454ab3db9f5bc811ac86ab0837d4b451f22dd4f8d6052 | byte-identical |
| recognition/pairwise_rmse_differences.csv | 33185277d8134163220e313de21e8dd77baa9e847877e625b43a67f241bad52b | 33185277d8134163220e313de21e8dd77baa9e847877e625b43a67f241bad52b | byte-identical |
| recognition/provenance.json | c22e2965ec4c6a86dae18d8f3a3c712addb87106af8b7710dc881b7cf1b87ff3 | 433318176250fe309bf3bab1d064385046e07dcc96bfbfef552d3f3d4bb94a11 | metadata only: code_hashes, commit |
| recognition/support.csv | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac | 09ff71acc644ac26d78be4ef083348dd819ecccfacd1cb9dd302b19395a359ac | byte-identical |
| task_d/TASK_D.md | 3d8fb250ef0d875bbb84e92cb6124b435d5afa99d11410698664686097f9f82c | 3d8fb250ef0d875bbb84e92cb6124b435d5afa99d11410698664686097f9f82c | byte-identical |
| task_d/candidate_coverage.csv | 133a89c92c8051b382332be62a3b5a74b8c9341241983f0a625ffcd6fb54f01b | 133a89c92c8051b382332be62a3b5a74b8c9341241983f0a625ffcd6fb54f01b | byte-identical |
| task_d/candidate_rankings.csv | aa9d10de2841fe006c0fe2f66b1b9a667fdeb721b75b8faa7a3617357ff1b28b | aa9d10de2841fe006c0fe2f66b1b9a667fdeb721b75b8faa7a3617357ff1b28b | byte-identical |
| task_d/list_lure_predictions.csv | 2f4963d30b22d33f21237991ec5e2c9135a56b2f472423882a447285a7c867c4 | 2f4963d30b22d33f21237991ec5e2c9135a56b2f472423882a447285a7c867c4 | byte-identical |
| task_d/provenance.json | f381090e2fa32b5a411b13b7215d932a09b5cbc820ee4cbe094753a366c9937c | 46232ea33e71bf4ba452b51730ab00a19cd1bb15dbdde5e2450e689b76f27e9b | metadata only: code_commit |
| task_d/ranking_metrics.csv | b1db1a7dcec6a00b9b16c0d6e31dd601b9130768088e80a11dfe1ad9f308e49d | b1db1a7dcec6a00b9b16c0d6e31dd601b9130768088e80a11dfe1ad9f308e49d | byte-identical |
| task_d/task_d_comparison.png | 7f081d99d86fbd98fea294d8087230abd345941819bfba5305d87d9fc3285b17 | 7f081d99d86fbd98fea294d8087230abd345941819bfba5305d87d9fc3285b17 | byte-identical |
| task_d/task_d_comparison.svg | a2d11fc90f7269426d77c2b3f84bfd5bcd7a7e84dc261c60d372ac69de2a2e3b | a2d11fc90f7269426d77c2b3f84bfd5bcd7a7e84dc261c60d372ac69de2a2e3b | byte-identical |
| residual_csv/item_level.csv | 76f73f3f63e475546408e89cf2917fd4b50e97f7dcee4d8411eced0b5e720448 | 76f73f3f63e475546408e89cf2917fd4b50e97f7dcee4d8411eced0b5e720448 | byte-identical |
| residual_note/residuals.md | 0a079576b095bc8ac35dde69aee4b6ee51568f58220bc0ced0568bf2e2fa944f | 0a079576b095bc8ac35dde69aee4b6ee51568f58220bc0ced0568bf2e2fa944f | byte-identical |
