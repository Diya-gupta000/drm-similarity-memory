# ASI retrieval-control final review

November 18, 2026

We propose keeping the original 60-call baseline as an exploratory test of literal lookup and rejection. Automated offline checks passed. The scoring addendum and technical plan are ready for team review, and the hosted probes remain pending. The package was prepared with AI assistance. The replay and comparison results come from the included software and do not record human review or approval.

| File | Contents |
| --- | --- |
| [Scientific review](scientific_review.md) | Design, limits, and relationship to earlier DRM work |
| [Scoring specification](scoring_specification.md) | Proposed exact scoring, retries, and missing-data rules |
| [Offline validation](offline_validation.md) | PASS and UNVERIFIABLE checks with replay commands |
| [Output limit review](output_token_limit_review.md) | Measured output counts for all expected answers |
| [Amendment decisions](amendment_decisions.md) | Optional modules and their usage budgets |
| [Technical preflight plan](technical_preflight_plan.md) | Simulated collector checks and two proposed hosted probes |
| [Collection decision](final_go_no_go.md) | Conditional decision and remaining requirements |
| [Replay checker](verify_replay.py) and [receipt](validation_receipt.json) | Automated checks and exact per-trial evidence |
| [Starting working tree](working_tree_before.txt) | Path-level inventory of pre-existing work |

We began on branch `codex/human-arm-one-command-reproduction` at `74ff38fe57148967dae1b4be80d8f4e2faa903a0` with seven modified tracked files and 2,512 untracked paths. The inventory lists tracked and untracked paths reported by Git. It omits ignored files. Before-and-after SHA-256 checks cover the original protocol, tables, validator, amendment, and readiness report. The research log and public update record this session.
