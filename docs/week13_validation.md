# Week 13 validation record

## Post-merge invocation note — 2026-10-19

This record preserves the original Week 13 commands and hashes as historical
evidence. After integration with the broader reproduction runner, use
`.venv/bin/python run_all.py --headline-only` for the same isolated
recall/recognition/headline workflow. The default `run_all.py` command now
regenerates the complete final analysis inventory, including the headline as a
validated stage; no Week 13 scientific value or criterion changed.

Date: 2026-10-15 (America/Los_Angeles). Status: **GREEN**.
Branch: phoebe/week13-headline-result. Base HEAD: a1bad455a0b63a209dcf3e667cc222766ab8773e.
Presentation changes remain uncommitted and unpushed.

## Milestone checks

- Finalized five-space recall CV exists and remains unchanged.
- Finalized five-space 2025 CD_Raw recognition CV exists and remains unchanged.
- The ten-row headline comparison table and two-panel PNG exist.
- All 100 numeric-field QC comparisons match their canonical source exactly.
- The reusable paragraph and caption are generated in results/README.md.
- A controlled clean checkout runs run_all.py and reproduces the PNG exactly.
- All 299 tests and source validations pass.

## Canonical sources and complete trace

The figure sources are results/recall_cv/metrics.csv and bootstrap_intervals.csv,
and the corresponding files in results/recognition_cv/. Both behaviors have
shared N=51 support, excluding Army, Citizen, City, Rubber. Their support.csv,
list_scores.csv, fold_predictions.csv, pairwise_rmse_differences.csv,
provenance.json, README.md and reproducibility.md retain the finalized record.
Recall remains frozen Appendix B false_recall; 2025 recognition remains
false_recognition_2025 <- false_recognition_raw <- CD_Raw with exact source-string
verification. There is no 2001-recognition or bias-corrected substitution.

The generator verifies frozen manifests and representation caches, approved
input hashes, and model/similarity hashes, then recomputes dynamic support,
15-term signed cubic echoes, every training-only fold, pooled metrics, bootstrap
intervals and all paired differences. It checks these against the canonical
outputs before writing the headline table. The serialized table is the plot
input; every numerical field is compared exactly to its own source in
results/headline_qc.csv. The audit JSON records source, input, finalized
provenance, presentation-code, and derived-output hashes. No scientific result
value is embedded in the presentation code.

## Commands and environment

```sh
.venv/bin/python run_all.py
.venv/bin/python run_all.py
.venv/bin/python -m pytest -q --disable-warnings
.venv/bin/python -m tools.verify_checksums data/v1.0/SHA256SUMS
.venv/bin/python -m tools.verify_checksums data/criterion/SHA256SUMS
.venv/bin/python -m tools.validate data/v1.0/appendix_a.csv --complete-tables
.venv/bin/python -m tools.validate data/v1.0/appendix_b.csv --appendix b --complete-tables
.venv/bin/python -m tools.validate data/v1.0/appendix_a.csv --appendix-b-file data/v1.0/appendix_b.csv --complete-tables
.venv/bin/python -m tools.validate_criterion data/criterion/chang_2025.csv --dataset chang
.venv/bin/python -m tools.validate_criterion data/criterion/stadler_1999.csv --dataset stadler
.venv/bin/python -m tools.build_criterion_table --check
git diff --check
```

Python: 3.9.6 (default, May 22 2026, 11:13:45)
[Clang 21.0.0 (clang-2100.1.1.101)]
Platform: macOS-26.6.2-arm64-arm-64bit
Packages: {'numpy': '1.26.4', 'pandas': '2.2.3', 'scipy': '1.13.1', 'matplotlib': '3.9.2', 'Pillow': '11.3.0', 'pytest': '8.4.2'}
The figure uses Agg rendering and Matplotlib's bundled DejaVu Sans font,
fixed 300 dpi, fixed layout, and static Software metadata, with no timestamps.
Exact rendering is verified in this environment; other versions require checking.

## Clean-checkout and repeat-run comparison

The automated clean-checkout test makes a new local Git clone at the base
commit, overlays the exact uncommitted presentation scripts and ignore rule,
and reuses the pinned environment through a .venv symlink. No new commit is
created. It removes only derived headline outputs in that isolated clone and
runs `.venv/bin/python run_all.py` twice. Both runs recompute recall and
recognition into fresh/overwritten derived directories, independently of any
stale predictions. All headline outputs match the reference bytes, including
the PNG. This tests the current uncommitted code/input state without changing
protected scientific files or relying on existing headline artifacts.

Two additional complete runs in the working checkout also matched byte-for-byte:

| Output | SHA-256 of both runs |
| --- | --- |
| figs/headline_comparison.png | 0a5a9eb6899d28bff9c9bfe7bbfa2f1150c0a308827b2d91827c7dcdf988d7c6 |
| results/README.md | c31e7aca42b9419602bf2b89df0898d0cbbc916b94418c28d875a54e1c4edf1f |
| results/headline_audit.json | 7a3ea884739bd92af3a6e6bf2a898bc3038e32419e77632b9e81c024f347d331 |
| results/headline_comparison.csv | 16832c9f102f03b695382998244e0b95136e918b5f71fd19bf77838f87f32dcc |
| results/headline_qc.csv | 8d326b1fa8a9ec604c156741f32a7917ffd4ee8185051b05fe077c640081c680 |

For each behavior, all six scientific CSVs plus the generated results README
match the finalized artifacts byte-for-byte. These comparisons are enforced by
run_all.py before publication. Historical provenance and reproducibility files
remain untouched. Fresh CV provenance differs only in current HEAD and code
hash metadata, including the newly added tool; source/input and scientific
output hashes agree. No numeric tolerance was substituted for byte equality.

## Tests and preservation

The full suite passed 299 tests with 244 existing Matplotlib/Pyparsing warnings.
The 21 new cases cover ten-row/five-space structure, exact source values and
intervals/support, expected finalized RMSEs, plotted artist coordinates, deep
trace corruption detection even when output hashes are updated, recognition
criterion identity, absence of embedded result constants, narrative rounding
and caveats, stale-output independence, determinism, clean-checkout regeneration,
and unchanged protected files. All source validators passed, including the
275 joined criterion values and both three-file frozen manifests.

All 100 pre-existing protected files under data/, models/, similarity/,
eval/, experiments/, results/recall_cv/ and results/recognition_cv/ retained
their pre-session SHA-256 hashes (excluding Python bytecode caches). No
model, similarity, support, criterion, CV, calibration, bootstrap or tuning
change was made. Session logs were not modified.

## Interpretation and optional work

BAS has the lowest recall RMSE. Bare DistilBERT has the numerically lowest
recognition RMSE, almost tied with BAS; their paired interval includes zero.
Nine of ten recognition pairwise intervals include zero. All are descriptive
and unadjusted. Phonological calibration predicts the training mean in 50/51
recall folds and 51/51 recognition folds with strongly negative prediction
correlations. This diagnostic is retained rather than presented as useful
predictive structure. No cross-behavior interaction or neural-mechanism claim
is made.

Stadler's 36-list dataset is acquired, documented, checksum-protected and passes
its source validator. It is available for planning a separately specified
robustness analysis; that analysis has not been run. The required two-behavior
headline milestone is complete independently of this optional extension.

## Integrated human-arm release — 2026-10-16

Status: **GREEN; original Week 13 packaging blocker RESOLVED**.
This addendum preserves the original 299-test record above. The original
“uncommitted and unpushed” description is historical; the approved Week 13
milestone is committed at `5d379c40a960c656e1e2e23a5c8f32e160b118a8` and is now incorporated in this
candidate after audit preservation commit `94aac90f3c96d83ceba279128632d434dc59700b`.
Branch: `codex/human-arm-release-integration`. Merge `65fa7f5e24b75923c9ccfc89615a0e4305f1d8c9` is the combined candidate; this dated
addendum follows in a release-validation commit; no push or main merge is authorized here.

- Actual combined pytest count: **322 passed**, 244 existing warnings.
- Both frozen source manifests, all four representation-cache hashes, complete
  Appendix A/B/cross-table and Chang/Stadler/joined criterion checks passed.
- The combined suite includes the clean temporary-checkout headline regeneration
  test; two additional fresh command-line run_all.py invocations also passed.
- Headline CSV, QC, audit JSON, results README and PNG match the approved Week 13
  files byte-for-byte; ten rows, N=51 each, 100 matches, zero mismatches.
- Headline PNG SHA-256 remains
  `0a5a9eb6899d28bff9c9bfe7bbfa2f1150c0a308827b2d91827c7dcdf988d7c6`.
- Fresh recall, recognition, Task D and residual commands match canonical
  scientific outputs. Repeated dissociation runs match its preserved PNG and
  editorially updated memo. The complete comparison has 30 exact matches and
  three harmless commit/code-provenance differences.
- All 142 protected source/method/test/scientific-output hashes are unchanged.
  No method tuning, dataset, support, criterion or model change occurred.

run_all.py remains the recall + recognition + headline orchestrator. It does
not reproduce Task D, residual/gist diagnostics or dissociation outputs; those
were verified separately with their existing command-line tools. See
`human_arm_audit.md` and `human_arm_audit_evidence.json` for exact command and
hash records, current release status and retained limitations. Original
historical provenance and verification records have not been overwritten.
