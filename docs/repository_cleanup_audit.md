# Repository cleanup and integrity audit

Date: 2026-10-29 (America/Los_Angeles)

Audit base: `origin/main` at `5e4eb39c26e8a8a4a8ef57f03e6af46c5fbc5ee0`

Audit branch: `repository-cleanup-integrity-audit`

## Scope and safety boundary

This audit was performed in an isolated worktree based on the current remote
`main`. That commit contains the merged Week 1, Week 2, Week 3, and Week 4
similarity-combination work. The original checkout remains on the Week 2 branch
with substantial uncommitted Qwen/Ollama and exploratory-analysis work; this
audit read its status and documentation but did not edit, stage, move, or delete
anything there.

The audit treats research integrity and reproducibility as more important than
file-count reduction. Frozen inputs, source transcriptions, QC history,
unsuccessful experiments, approval evidence, generated scientific results,
provenance, and exact historical snapshots are protected even when another file
has identical bytes.

## Repository health summary

The committed repository is scientifically healthy. It contains 594 tracked
files totaling about 38.4 MB, has no tracked virtual environment, Python cache,
editor cache, or obvious operating-system artifact, and contains no tracked
model checkpoint. The largest tracked file is the required compact DistilBERT
vector cache at about 4.45 MB. All 151 tracked JSON files and both tracked JSONL
files parse successfully, and the high-confidence credential scan found no API
key, token, password assignment, or private key.

The completed similarity-combination package is internally consistent. The
frozen Week 1 input has SHA-256
`cd8b905103fcb8401479d2666f640f3715ed033b2dbbd18c34a6bbcc76a2fc93`.
All 99 recorded Week 1–4 input, code, and output hashes match the current files.
`run_all.py --check-only`, both published-data checksum manifests, and the
portable approved-foil verification pass. The final report correctly identifies
Chang et al. (2025) CD Raw false recognition as primary and Roediger et al.
(2001) false recall as secondary, and it distinguishes the numerical
BAS + DistilBERT recognition improvement from statistically established
superiority.

The main weaknesses are navigational and procedural rather than numerical.
Root documentation still describes the pre-combination inventory as if it were
the complete final inventory, historical Qwen2.5 planning is easy to mistake for
the current Qwen3/Ollama direction, and the active Qwen3/Ollama package is not
yet reproducible from `origin/main` because it remains uncommitted. Current
prompt-logging requirements also are not present in the committed main branch.

## Current structure

```text
data/          frozen releases, criteria, compact representation inputs, and QC history
similarity/    five representation implementations and retained legacy placeholder
models/        fixed echo/calibration model and exploratory weighting boundary
eval/          metrics, cross-validation, bootstrap, and error analysis
experiments/   original human analyses, Weeks 1–4, and historical Qwen smoke configuration
results/       original human results plus Weeks 1–4 combination outputs and reports
docs/          protocols, audits, research history, and public updates
tools/         acquisition, validation, reproduction, and historical QC utilities
tests/         active tests plus opt-in historical Week 6 replay tests
output/        preserved synthetic Qwen smoke output
figs/, notes/  presentation figures and diagnostic notes
```

## Findings

| Classification | Path(s) | Finding and references | Reproducibility status | Recommended action | Risk / approval |
| --- | --- | --- | --- | --- | --- |
| **PROTECT** | `data/v1.0/`, `data/criterion/`, `data/verified/`, `data/bas/`, `data/lsa/`, `data/embeddings/`, `data/transformer/`, `data/phonemes.csv` | These are immutable releases, published criteria, promoted copies, or compact inputs used by active code and tests. They are referenced throughout `run_all.py`, representation modules, provenance files, and the Week 1 builder. | Required. Both checksum manifests pass, and representation inputs are covered by active tests/provenance. | Keep byte-for-byte. Do not deduplicate promoted/source copies or regenerate caches under new software without a separately approved release. | Critical; human approval required for any change. |
| **PROTECT** | `results/similarity_combination_week1/` through `results/similarity_combination_week4/`, `experiments/similarity_combination_week1.py` through `week4.py`, and their tests | Complete four-week frozen analysis, diagnostics, report, figures, and provenance. Referenced by the final report, research log, public update, and cross-week hash chains. | Required. All 99 declared Week 1–4 hashes match; the Week 1 input hash matches the approved value. | Keep byte-for-byte except through an explicitly approved new scientific version. | Critical; human approval required. |
| **PROTECT** | `data/qc/week6_2026-10-19/final_release_2026-10-21/` and associated Week 6 QC directories | Approved foil manifest, human approvals, schedule evidence, intermediate review history, failed checks, and frozen release records. Later files intentionally preserve earlier states. | Required for auditability and for `tools/verify_week6_release.py`; the portable verifier passes with 51 unique approved foils and 57 protected human files. | Keep the entire history. Do not collapse intermediate directories or replace local paths in checksum-bound records. | Critical; human approval required. |
| **KEEP** | Twenty exact-duplicate hash groups, including `data/entry1/`, `data/entry2/`, `data/v1.0/`, `data/verified/`, shared CV support/list-score files, Week 3/4 reused figures, Week 2/3 bootstrap copies, approval records, and signed snapshots | The duplicate scan found exact byte identity, but the copies serve independent source-transcription, promoted-release, audit-stage, cross-week verification, or presentation roles. READMEs and provenance explicitly describe several copies, including byte-identical Week 3 figures reused in Week 4. | Scientifically meaningful duplication. Removing a copy would break paths, hashes, tests, provenance, or historical context. | Keep. If storage ever becomes a constraint, consider Git LFS or archive policy only after dependency mapping and human approval—not path deletion. | High; human approval required. |
| **SAFE CLEANUP** | `README.md`, `results/INVENTORY.md`, `docs/repository_structure.md` | The root runner and inventory are described as covering “all” finalized results, but `run_all.py` does not include Weeks 1–4. The files also lack clear navigation to the completed combination study. | The omission does not alter results, but it can cause an incomplete reproduction claim. Week 4 has its own verified reproduction instructions. | Clarify that `run_all.py` covers the original five-representation human release, add links to the Week 1–4 protocol/final report, and list the separate targeted test command. Do not alter the runner or frozen outputs. | Low; no additional approval required. |
| **SAFE CLEANUP** | `.gitignore` | No accidental caches are tracked, but the ignore file omits common Python bytecode/test/editor artifacts, and `.venv/` does not ignore a worktree-local `.venv` symlink. | Not scientifically required. Adding narrow rules prevents accidental commits without hiding research outputs. | Add `.venv`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, coverage output, `.idea/`, `.vscode/`, swap files, and backup suffixes. Do not ignore `output/`, `results/`, `tmp/`, or broad data patterns. | Low; no additional approval required. |
| **REVIEW BEFORE CHANGING** | `docs/project_plan.md`, `docs/transformer_protocol.md`, `docs/transformer_protocol_review.md`, `experiments/transformer_comparison.py`, and Qwen sections in root documentation | Committed documentation preserves a Qwen2.5-0.5B, 9,180-call plan and an October 28 decision to discontinue that experiment. The current user-stated direction is Qwen3-4B-Instruct through Ollama with protocol validation still pending. Historical text is legitimate but is easy to read as current. | The committed Qwen2.5 smoke result is reproducible history, not the current planned Qwen3 experiment. Active Qwen3/Ollama files are not in `origin/main`. | After the active work is reviewed and committed, add a prominent “Historical / Superseded” banner to the Qwen2.5 protocol and link to one approved Qwen3/Ollama protocol. Do not rewrite the historical protocol or October 28 decision. | High; human scientific approval required. |
| **REVIEW BEFORE CHANGING** | Original checkout: 8 modified tracked files and 64 untracked paths, including Qwen/Ollama tools, tests, outputs, prompt logs, exploratory analyses, and `tmp/` | The active work is intentionally outside this audit branch. Qwen output directories are individually small (about 2 MB total for the listed pilots), while `tmp/` is about 18 MB and contains 61 files. No high-confidence secret pattern was found. | Not reproducible from `origin/main`; some modified documentation already references untracked result packages. | Review and split into coherent commits: prompt-logging infrastructure; Qwen diagnostic protocol/tools/tests/outputs; exploratory human analyses; and genuinely local scratch/cache material. Treat every output and `tmp/` file as **REVIEW BEFORE CHANGING** until its provenance role is known. | High; human approval required. |
| **REVIEW BEFORE CHANGING** | `AGENTS.md` requirement supplied for this repository, tracked `tools/run_qwen_smoke.py`, and uncommitted `scripts/log_qwen_prompt.py` / `docs/QWEN_PROMPT_LOG.md` | Current instructions require exact pre-request logging for every Qwen call. `origin/main` does not contain the helper or prompt log, and the tracked smoke runner can issue Qwen generations without the new logging gate. New uncommitted callers appear to introduce logging, but they are not yet part of the committed repository. | Historical smoke outputs remain evidence and must not be rewritten. Future use of an unguarded caller would violate the current logging rule. | Before any further Qwen request, review and commit the logging helper/log, add fail-closed integration and tests to every active Qwen call site, and either retrofit or explicitly retire the old smoke runner. Never fabricate historical prompt entries. | Critical procedural risk; approval/review required. |
| **REVIEW BEFORE CHANGING** | `docs/public_updates.json` and `AGENTS.md` | JSON is valid and chronological, but 2026-10-19 has two legitimate entries and one uses `asi-2026-10-19-human-analysis-integration`, conflicting with the current one-entry-per-date and exact-ID convention. This arose from preserving both branches during conflict resolution. | Both texts are genuine research records. Deleting either would lose history. | Decide whether to preserve the documented exception or combine both texts into one archival entry with an explicit merge note. Do not silently delete or rewrite either contribution. | Medium; human approval required. |
| **KEEP** | `docs/research_log.md` | The October 19 section contains two paragraphs and two evidence lines rather than the current one-paragraph convention. It preserves distinct collaborators’ contributions from a resolved merge. The October 28 heading includes a descriptive suffix. | Complete historical record; no duplicate date heading exists. | Keep unless both collaborators approve a lossless consolidation. Future entries should follow the current convention. | Medium; human approval required. |
| **KEEP** | `data/qc/week6_2026-10-19/github_submission_2026-10-21/approved_source_snapshots/*.md` | The internal-link scan reports eight broken relative links inside the two byte-identical signed snapshots because they were copied into a deeper archive directory. The submission README states that these are checksum-matching signed source snapshots. | Editing links would invalidate historical hashes. Active copies outside the archive have valid links. | Keep unchanged. If desired, add a non-hashed wrapper/index explaining that links are relative to the original location. | Low functional risk, high provenance risk; approval required before touching snapshots. |
| **KEEP** | Twenty-one tracked files containing absolute local paths, principally Week 6 provenance/approval records, historical error logs, two compact-cache metadata files, and two historical generation scripts | Paths record source acquisition or the exact historical environment. Some scripts are not portable without original external resources; the Week 6 submission README already documents this limitation. | Many values are checksum-bound or needed to explain historical replay. They are not credentials, but they expose local path metadata and should not be copied into public summaries. | Preserve existing records. For future outputs, store repository-relative paths plus a redacted source label; parameterize new scripts instead of hard-coding local inputs. | Medium; human approval required for historical edits. |
| **KEEP** | `experiments/weighting_feasibility.py`, `experiments/transformer_comparison.py`, `similarity/orthographic.py`, and associated boundary text | These are explicit placeholders/legacy boundaries, not accidental empty drafts. Tests import them and documentation uses them to prevent scope creep. | Useful architectural guardrails; not scientific results. | Keep and label clearly as placeholder/historical where referenced. Do not confuse the unimplemented learned-weight module with the completed fixed 50/50 combination study. | Low. |
| **KEEP** | `output/qwen_smoke/actual_generations.jsonl`, `docs/qwen_smoke_test_report.md`, and smoke tools/tests | Preserved synthetic-only Qwen2.5 preflight, including unsuccessful formatting behavior. It is referenced by the research log and is not a completed DRM experiment. | Legitimate negative/technical evidence. Both tracked JSONL files parse. | Keep. Add no claim that this is a completed Qwen3/Ollama experiment. | High scientific-history value. |
| **REVIEW BEFORE CHANGING** | Repository automation | There is no tracked GitHub Actions workflow. Validation currently depends on local execution. | Local checks are strong and fast in the available environment, but regressions are not automatically blocked on pull requests. | Consider a minimal CI workflow for JSON validation, checksum checks, `run_all.py --check-only`, and the default test suite. Keep model downloads and historical resource-dependent tests opt-in. | Medium; repository-owner approval required. |
| **KEEP** | Ignored `.venv/`, representation download caches, model/tokenizer caches, and excluded Week 6 exhaustive artifacts in the original checkout | These are large local dependencies or regenerable caches, not tracked research outputs. Existing documentation records the required sources, hashes, and exclusions. | They are intentionally absent from Git; portable verification does not require them. | Keep ignored locally as needed. Do not commit model weights or exhaustive caches. Do not delete a collaborator’s local cache during cleanup. | Low repository risk; local deletion requires owner approval. |

## Numerical and methodological consistency

The frozen outputs support the current headline statements:

- 51 DRM lists and four prespecified 50/50 pairs are used.
- The primary outcome is Chang et al. (2025) recall-unconfounded false
  recognition from `CD_Raw`; the secondary outcome is Roediger et al. (2001)
  false recall.
- Recognition RMSEs are 0.1114303764 for BAS, 0.1112174922 for DistilBERT,
  and 0.1054501244 for BAS + DistilBERT.
- Recall RMSE for BAS is 0.1520683589.
- Both paired Week 2 intervals for BAS + DistilBERT versus its recognition
  components include zero. Documentation consistently calls the result a
  numerical improvement and does not claim proven superiority or equivalence.

No conflicting numerical statement was found in the current Week 1–4 reports.
DistilBERT similarity modeling and generative Qwen experiments are kept
conceptually separate in the scientific reports, although the root/current
protocol navigation needs the status clarification described above.

## Validation evidence collected before cleanup

- All 151 tracked JSON documents parsed; both JSONL files parsed (62 records).
- High-confidence secret scan: no match.
- Tracked temporary/cache artifacts: none found.
- Exact duplicate scan: 20 hash groups, all classified **KEEP** or **PROTECT**.
- Markdown internal-link scan: 145 links checked; eight missing targets, all in
  checksum-bound signed snapshots and therefore intentionally left unchanged.
- Week 1 provenance: 32 hashes match.
- Week 2 provenance: 10 hashes match.
- Week 3 provenance: 27 hashes match.
- Week 4 provenance: 30 hashes match.
- `python run_all.py --check-only`: pass.
- `data/v1.0/SHA256SUMS`: three files verified.
- `data/criterion/SHA256SUMS`: three files verified.
- `python tools/verify_week6_release.py`: pass; 51 unique approved foils,
  57 protected human files, zero candidate searches, and zero Qwen calls.

## Proposed cleaned-up structure

No directory move is recommended. Existing paths are deeply referenced by
code, tests, manifests, prose, and provenance. The safest improvement is a
navigation layer over the current layout:

```text
README.md
  original five-representation human release
    -> results/INVENTORY.md
  completed fixed 50/50 combination study
    -> docs/similarity_combination_protocol.md
    -> results/similarity_combination_week4/
  historical Qwen2.5 protocol/smoke evidence
    -> clearly labeled historical documents
  current Qwen3/Ollama work
    -> one future approved protocol and result index after review/commit
```

Within `results/INVENTORY.md`, keep the existing original-human-arm inventory
and add a separate Week 1–4 section rather than interleaving or renaming frozen
directories. Within Qwen documentation, retain every historical report but use
one current status page to point backward to superseded protocols and forward
to approved active work.

## Safe cleanup authorized by this audit

The only low-risk changes recommended for immediate implementation are:

1. add this audit report;
2. strengthen narrow temporary/cache ignore rules;
3. correct the overbroad root reproduction wording and add Week 1–4 navigation;
4. add Week 1–4 navigation to the structure and result inventory documents; and
5. record this audit session in the existing research log/public update without
   changing prior scientific claims.

No file or directory qualifies for deletion. No scientific result, dataset,
provenance record, historical plan, Qwen output, foil record, or duplicate copy
should be removed as part of this cleanup.

## Validation after safe cleanup

The safe cleanup changed only `.gitignore`, `README.md`,
`docs/repository_structure.md`, `results/INVENTORY.md`, this audit report, and
the intended 2026-10-29 research-log/public-update entries. No code, test,
dataset, frozen input, result table, figure, protocol, Qwen/Ollama function,
foil manifest, or provenance file changed.

- Targeted Week 1–4/recall/recognition suite: **58 passed**.
- Full default suite: **446 passed, 11 skipped**. The skips are the documented
  optional/resource-dependent cases; the historical Week 6 replay suite remains
  opt-in.
- `run_all.py --check-only`: pass after cleanup.
- Week 1–4 provenance: all 99 recorded hashes still match.
- Published-data checksum manifests: pass (three files each).
- Approved-foil portable verification: pass with no candidate search and no
  Qwen call.
- JSON/JSONL validation: 151 JSON files and 62 records across two JSONL files
  parse successfully.
- Markdown links: 157 checked; the same eight historical snapshot-relative
  links remain intentionally unresolved and no new broken link was introduced.
- `git diff --check`: pass.
- `git fsck --full --no-reflogs`: no corrupt or missing object; it reports only
  dangling commits, trees, and blobs retained in the shared multi-worktree
  repository. No pruning or history rewrite was performed.

This report was validated before finalization. A later approved commit or pull
request is a packaging step and does not broaden the cleanup scope.
