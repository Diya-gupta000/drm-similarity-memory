# Research archive inventory

## Published research materials

- Human DRM criteria, BAS, LSA, GloVe, DistilBERT, phonological analyses and MINERVA-2-style models are retained in the repository's existing data, experiments, models and results.
- The NVIDIA Phase 3 and seven-length Lightning releases include manifests, collection and scoring tools, scientific request and response artifacts, attempt receipts, reconciliation, and the 4,261-trial statistical snapshot. The 23 unresolved slots remain visible in the snapshot and source archive. The statistical snapshot includes a standalone validated receipt export so a checkout can reproduce the analysis without API credentials or dispatch authorization.
- Prior NVIDIA pilots, Nano Omni, retrieval controls, and Qwen candidate and diagnostic materials are separate from the Lightning roster. The Qwen worktree snapshot records the source revision and preserves its separate results and scripts.
- The original November 30 review ZIP is a local distribution copy. Its 3,964 byte-matching members are represented by the corresponding original paths where publishable, and the seven missing or changed members are in the November 30 review snapshot.

## Large and externally retained files

| Material | Location or recovery |
|---|---|
| Week 6 numerical candidate table | The source JSON is 186,497,914 bytes and stays local. The adjacent Git-tracked gzip is lossless. Use `gzip -dc numerical_candidates_all51.json.gz > numerical_candidates_all51.json` in a fresh checkout. The expanded SHA-256 is `c3a821289e513ca7a7c013617fba7f9ab6dd06777ca83f2fb7a094b052d7f3e1`. |
| November 30 NVIDIA review ZIP | The 123,649,676-byte handoff stays local at the repository root. The Git files and review snapshot supersede the need to push the oversized ZIP. |
| NVIDIA credentials and account approvals | `.env`, `auth.json`, live authorization and credential-binding records, private account reviews and authentication-test artifacts stay owner-local. A GitHub checkout is sufficient for scientific rescoring, but is not a live-dispatch authorization. |
| Reviewer inputs and distribution sources | Local approvals, personal schedule, source approval PDFs/CSV, original human-source downloads and licensed reference copies follow the existing local-only workflow. Verified scientific derivatives, criteria and provenance remain in the repository. Access any source inputs through the repository's existing provenance and source notes. |
| Consumable caches | Virtual environments, tokenizer/model caches outside the research artifacts, Python caches and runtime locks stay local. |

The legacy Week 6 PDF validation uses archived approval inputs. The preserved PDF and CSV hashes match the original source references. These owner-local inputs are needed for input-dependent review tests. Ordinary scientific analysis and the Lightning snapshot do not require them.
