# Week 8 Qwen3/Ollama repository recheck — 2026-10-31

**NO-GO for the main experiment. The requested Qwen3 configuration and successful recognition run cannot be verified from the available repository.** This is a missing-evidence finding, not a finding that Diya's reported run failed or never happened.

## What was checked

- Current checkout: `codex/human-arm-one-command-reproduction`, HEAD `74ff38f`; existing uncommitted files preserved. It did not move when another worktree's main was pulled.
- Registered final-release checkout: `/Users/phoebesong/.codex/worktrees/asi-week6-final-release/drm-similarity-memory`, branch `main`, HEAD `a6d955cde1915af062c85b21a5df0b1047c607b4`; it now contains the pulled changes. Also checked the separate `codex/qwen-diagnostic` checkout at `93b0bcf`.
- A shell `git ls-remote` attempt could not resolve GitHub in the restricted environment. A live read-only GitHub connector query succeeded instead: `Diya-gupta000/drm-similarity-memory` has **one currently listed remote branch, main**, at the same `a6d955c` commit. Locally cached `origin/codex/...`, `origin/diya/...` and `origin/robustification` names are stale relative to that live listing; they are not proof of currently published branches.
- Read the complete, nontruncated remote main tree: 656 tree/blob entries. No `docs/ollama_qwen_recognition_report.md`, `drm-8192.jsonl`, Qwen3/Ollama-named code/configuration, or Week 8 report path was found. The exact report path returned GitHub 404. Default-branch history queries for both requested paths returned empty arrays; the local all-ref path-history check was empty too. This does not exclude unpushed files, another repository/fork, deleted branches, or differently named artifacts.
- A remote pull-request search for Qwen/Ollama/Week8 found the existing Qwen protocol/release and cleanup PRs, but no identifiable Week 8 Qwen3 submission. The cleanup PR explicitly says it did not change Qwen/Ollama functionality. Exact remote responses and relevant paths are preserved in `remote_recheck.json`.

Remote evidence: [main tree at the checked commit](https://github.com/Diya-gupta000/drm-similarity-memory/tree/a6d955cde1915af062c85b21a5df0b1047c607b4), [branches API used for live listing](https://api.github.com/repos/Diya-gupta000/drm-similarity-memory/branches?per_page=100), [cleanup PR #44](https://github.com/Diya-gupta000/drm-similarity-memory/pull/44).

## Verified versus missing

| Item | Finding |
|---|---|
| Requested candidate | User specifies `qwen3:4b-instruct-2507-q4_K_M`; no preserved model identity/digest record found. Exact match remains BLOCKED |
| Pinned Ollama digest / Q4_K_M | Missing; a tag string alone does not verify immutable model identity or quantization |
| Runtime | Ollama executable and `~/.ollama` not found on this machine; no num_ctx, hardware/RAM, cache/parallelism, actual decoding/output limits or Ollama template record found |
| Qwen3 tokenizer/counting | Matching local GGUF/tokenizer/accounting evidence missing. Qwen2.5 tokenizer assets cannot certify Qwen3 document lengths |
| Qwen3 recognition scripts/results | Missing; 100/100 generated correct labels is user-reported, not independently verified here |
| Long-context runtime/recall report | Missing; failures at 16k/32k/60k are user-reported and retained as a NO-GO concern, not recertified by inspection |
| Requested `drm-8192.jsonl` | Missing locally and in remote main; content, token lengths, conditions, prompts and contamination cannot be audited from its name |
| Week 6 stimuli | Frozen 51-foil manifest matches its receipt; 51-list common eligibility and all 15 source words/positions are checked from published Appendix A |
| Existing main smoke files | Qwen2.5-0.5B, pinned HF revision `7ae557604adf67be50417f59c2c2f167def9a775`, MPS float16, Transformers, short lengths. These are not the Qwen3/Ollama configuration |

The available [smoke report](https://github.com/Diya-gupta000/drm-similarity-memory/blob/a6d955cde1915af062c85b21a5df0b1047c607b4/docs/qwen_smoke_test_report.md) reports 36 synthetic calls: six recall and 30 recognition; all 30 recognition outputs were UNKNOWN. Its recognition “PASS” means valid label formatting, not 100% presence/absence accuracy. Recall format and output-budget checks failed. Its [configuration](https://github.com/Diya-gupta000/drm-similarity-memory/blob/a6d955cde1915af062c85b21a5df0b1047c607b4/experiments/qwen_smoke_config.json) is explicitly provisional and uses 128 recall/8 recognition output tokens, greedy HF generation, 32,768 effective context, near-start synthetic word placement and ternary labels. This audit did not rerun generations or treat these results as Qwen3 evidence.

## Discrepancies before main execution

The [current behavioral protocol on main](https://github.com/Diya-gupta000/drm-similarity-memory/blob/a6d955cde1915af062c85b21a5df0b1047c607b4/docs/transformer_protocol.md) specifies Qwen2.5, 512/2,048/4,096 document tokens, primary 2,048 full-list, ternary labels, ten versions per cell, recall plus recognition and 9,180 independent calls. The supplied Qwen3 engineering candidate, possible long lengths, possible binary labels and recognition-only fallback are substantive unapproved departures; no available evidence resolves them. Missing successful recognition records cannot establish full-list/zero-word coverage, actual tokenizer lengths or recall readiness. No new authoritative amendment is inferred from the reported engineering result.

Historical passages still say the schedule/foils are pending even though the dated Week 6 release receipt supersedes that scope. Older “no responses collected” milestone language is also historical relative to the preserved synthetic smoke report. These contradictions are documented here; approved or archived source files have not been silently rewritten.

## Exactly what must happen next

1. Obtain the **correct repository/fork and commit SHA or a concrete local path** for Diya's Week 8 work. If it is only on Diya's machine, she must supply/publish the report, scripts/configs, `drm-8192.jsonl` and raw validation results; there is no other currently listed branch to inspect in this remote. No message has been sent on your behalf.
2. Verify the exact tag against its full Ollama digest; preserve `ollama show` metadata/Modelfile/template/parameters, model manifest and GGUF layer hashes, Ollama version, hardware, configured num_ctx, decoding and output limits. Preserve independent-rerun logs and the deterministic diagnostic dataset/checksum, not only a summary percentage.
3. Recompute label correctness from the actual raw outputs and ground truth, with invalid, UNKNOWN, truncated, missing and failed calls separate. Verify all intended document lengths and both conditions. Freeze or retrieve the predetermined synthetic recall gate; recognition alone cannot authorize recall-inclusive collection.
4. Phoebe and Diya jointly approve the model amendment, document length set and primary, recall retention versus recognition-only amendment, recognition label policy, prompt/template, placement/filler, target rotation, normalization/scoring and analysis definitions. `scientific_decisions.md` compares the designs without selecting one.
5. Only after the exact tokenizer/runtime evidence is available, generate provisional actual-input contexts, independently verify document counts plus complete-prompt/output capacity, complete Phoebe's blank manual review, and fill all document/prompt hashes and immutable model fields. Freeze a final manifest and separately authorize a pilot before any main run.

## Offline preparation retained from the broader request

This isolated directory contains proposed code/specifications and two **non-executable planning manifests**, each with 3,060 document identities and 9,180 trial identities. Model digest, actual document/prompt hashes and counts are explicitly null; this is not a complete executable run manifest. The long and short designs are alternatives, not 18,360 authorized calls. Recognition-only would be 7,650 calls per design and needs an amendment.

The predetermined manual sample is High, Bread and King, seed 20261031, both conditions × all six proposed lengths = 36 slots; all 180 judgments are blank. **No Qwen3 contexts or target responses were generated**, so the exact-context/token-count export is BLOCKED. Existing Qwen2.5 audit text is not relabeled. Twelve fabricated-response/source/planning contract tests pass; none certifies the unavailable Qwen3 backend. `automated_qa.json` distinguishes source/planning passes from all document/tokenizer/runtime blockers.

No branch switch, protocol edit, main experiment, target response generation, commit, push, merge or history change occurred. Research/public logs are updated as required by repository instructions.
