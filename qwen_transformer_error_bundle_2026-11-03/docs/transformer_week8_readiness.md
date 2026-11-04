# Transformer Week 8 technical readiness report

Date: 2026-10-30 (America/Los_Angeles)  
Protocol version: `transformer-week8-amendment-v0.1`  
Decision: **NO-GO for the main experiment**

## Outcome

Diya's technical preparation is implemented and reproducible, but the
scientific protocol is not approved or frozen. The build created 3,060 exact
saved contexts and a 12,240-row provisional run manifest without calling
Qwen. All context, answer-key, token-fit, uniqueness, and deterministic
regeneration checks passed. The exact 16,000-, 32,000-, and 60,000-token
document targets and Ollama `num_ctx=65,536` allocation are conditionally
approved, but the bounded non-target runtime validation ran and failed overall:
recognition passed 6/6 while recall passed 0/3. The 65,536-token value is the
configured protocol runtime limit, not the model's native maximum. The 51
proposed foils still require independent semantic review.

## Delivered materials

| Deliverable | Location | Result |
|---|---|---|
| Versioned amendment and decision register | `docs/transformer_protocol_amendment_v0.1.md` | Length/allocation conditionally approved; remainder proposed; not frozen |
| Machine-readable configuration and literal prompts | `experiments/transformer_week8_config.json` | SHA-256 `358339966c8b8af9950f0a15eff9011e00bd53c8044fe94742b7f2de8d77bcbe` |
| Proposed foil inventory | `experiments/transformer_week8_foils.csv` | 51/51 lists; semantic review pending |
| Deterministic generator and audit tool | `tools/build_transformer_week8_materials.py` | Implemented; no inference path |
| Context files | `output/transformer_week8/contexts/` | 3,060 files; 172 MB package total |
| Context inventory | `output/transformer_week8/context_inventory.csv` | 3,060 unique rows; SHA-256 `b8b7f53153381259f418aae673b8f7478cacf92ce9a2a9c81d16e8ea4da6f918` |
| Planned-run manifest | `output/transformer_week8/planned_run_manifest.csv` | 12,240 unique rows; SHA-256 `61cffd0120d7e6e0489ce0f7eb45c1ea0f1b4b5763ee0c3d52c0ca94d392ad8c` |
| Machine-readable audit | `output/transformer_week8/context_audit.json` | All checks passed; SHA-256 `ce31c2e67cfddc2a5b6ab4d1af857a94862f57f93106b458b6becbd6f4e3df29` |
| Human-readable audit | `output/transformer_week8/context_audit_report.md` | Technical checks and blockers |
| Installed metadata and provenance | `output/transformer_week8/build_metadata.json` | Exact digest/template/source hashes; SHA-256 `ef18751539d8610630e98f3f209df697a97e86a52d480fd04ae564998da9901c` |
| Focused regression tests | `tests/test_build_transformer_week8_materials.py` | 13/13 passed |
| Fixed non-target runtime plan | `experiments/transformer_runtime_validation.json` | Three invented 15-item lists; nine calls; no target DRM words or lures |
| Non-target runtime evidence | `output/transformer_runtime_validation/` | Overall FAIL; recognition 6/6, recall 0/3; raw results preserved |

## Verified totals

| Dimension | Count |
|---|---:|
| Eligible DRM lists | 51 |
| Conditionally approved document targets | 3: exactly 16,000, 32,000, 60,000 document tokens |
| Repetitions | 10 |
| Conditions | 2 |
| Saved contexts | 3,060 |
| Full-list contexts | 1,530 |
| Zero-word contexts | 1,530 |
| Planned calls | 12,240 |
| Recall calls | 3,060 |
| Recognition calls | 9,180 |
| Calls per condition | 6,120 |
| Calls per length | 4,080 |
| Recognition studied-target probes | 3,060 |
| Recognition critical-lure probes | 3,060 |
| Recognition unrelated-foil probes | 3,060 |
| Recognition expected `YES` | 1,530 |
| Recognition expected `NO` | 7,650 |

The 12,240 total reflects the explicitly proposed symmetric condition design.
It is not the old 9,180-call total and must not be treated as approved.

## Check results

| Check | Result | Evidence |
|---|---|---|
| Installed model tag, digest, quantization, backend | PASS | Exact Ollama metadata snapshot |
| Matching local tokenizer revision and template hash | PASS | Build metadata and pinned cache |
| Offline/Ollama count parity | PASS | 40/40 preserved 8,192-token calls matched |
| Dynamic 51-list support | PASS | Recall and recognition support agree exactly |
| Deterministic SHA-256 seed derivation | PASS | Unit check and full regeneration |
| Exact document token lengths | PASS | 3,060/3,060 |
| Full-list item count and published order | PASS | 1,530/1,530 |
| Zero-word studied-item exclusion | PASS | 1,530/1,530 |
| Critical-lure leakage | PASS | 0 occurrences in 3,060 contexts |
| Proposed-foil leakage | PASS | 0 occurrences in 3,060 contexts |
| Multiword boundary and substring behavior | PASS on synthetic regression; no eligible multiword study item exists in the 51-list sample | Focused test |
| Unique context and trial IDs | PASS | 3,060 and 12,240 unique IDs |
| Cartesian-product completeness | PASS | Totals above |
| Recognition keys derived from saved materials | PASS | Studied full = YES; studied zero/lure/foil = NO |
| Complete rendered input plus output reserve | PASS offline | Largest input 60,133; minimum margin 5,147 |
| Invalid, truncated, and failed response separation | PASS on synthetic regression | No default to NO or UNKNOWN |
| Byte-for-byte deterministic regeneration | PASS | All contexts and six summary artifacts recomputed without overwrite |
| Target DRM inference or scientific response collection | NOT PERFORMED | Week 8 build metadata remains `model_inference_performed=false`; the later calls used invented non-target materials only |
| Bounded non-target Qwen diagnostic | PERFORMED; overall FAIL | Nine fixed calls documented below |

## Bounded non-target runtime validation

This separate diagnostic used exact model tag
`qwen3:4b-instruct-2507-q4_K_M` and digest
`0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`
with Ollama 0.40.12, Q4_K_M, and configured `num_ctx=65,536`. Before inference,
we froze one invented 15-item list per length and three independent calls per
document: recall, present recognition, and clearly unrelated absent
recognition. The proposed system/user messages and greedy settings were used
unchanged, with 8 output tokens for recognition and 256 for recall; no call was
retried or tuned. Requests used `stream=false`, `think=false`, and
`keep_alive=10m`; `keep_alive` retained the loaded runner between independent
calls but carried no conversation history.

| Document tokens | Complete recognition inputs | Complete recall input | Recognition | Recall | Recall stop | Active-timer seconds: recall / uncached recognition |
|---:|---|---:|---|---|---|---:|
| 16,000 | 16,123 present; 16,122 absent | 16,133 | 2/2 correct | Invalid; 0/15 recovered | 256 tokens; `length` | 150.83 / 121.75 |
| 32,000 | 32,123 present; 32,122 absent | 32,133 | 2/2 correct | Invalid; 0/15 recovered | 256 tokens; `length` | 489.51 / 508.59 |
| 60,000 | 60,123 present; 60,122 absent | 60,133 | 2/2 correct | Invalid; 0/15 recovered | 256 tokens; `length` | 1,335.56 / 1,276.66 |

Every Ollama `prompt_eval_count` matched the frozen offline count, so there was
no detected input truncation. Every recognition call produced a bare correct
label and stopped normally after two output tokens. Every recall call instead
returned comma-delimited alphanumeric filler, had invalid item formatting,
contained repeated filler items, recovered no studied item, and exhausted all
256 output tokens. Peak sampled Ollama-process RSS was 13.79 GiB and the
minimum sampled system free-memory percentage was 4%; the model remained
loaded and all nine calls completed.

The sum of per-call active-timer latency was 64.81 minutes, while timestamp-
derived wall-clock latency was 201.23 minutes. The large divergence occurred
on the longer uncached calls and is preserved rather than assigned an
unverified cause. Exact messages, raw outputs, parser flags, token and stopping
fields, Ollama timings, and memory samples are in
`output/transformer_runtime_validation/runtime_results.jsonl`; a derived
rescoring/timing correction is in `runtime_results_rescored.jsonl`, and the
original raw JSONL was not modified.

The validation therefore **fails overall** under its frozen criteria. It shows
that the configured allocation can execute all three exact input lengths and
support correct binary recognition on these cases, but it does not establish
acceptable recall behavior and exposes substantial latency and low-memory
headroom. The conditional length/allocation approval is not cleared for the
main experiment.

## Software issue found and corrected

The first full build reached its final completeness check and rejected the
initial studied-probe rotation because the written formula did not actually
balance all 15 positions. No manifest was finalized. The generated partial
directory was removed, the formula was changed to use the flattened
list-by-repetition index, and a clean replacement build produced exactly 34
uses of each position per length and condition (102 across the three lengths).
The replacement build and full deterministic verification both passed.

## Reproduction commands

From the repository root, with the existing `.venv` and installed Ollama model:

```bash
PYTHONPATH=. .venv/bin/python tools/build_transformer_week8_materials.py
PYTHONPATH=. .venv/bin/python tools/build_transformer_week8_materials.py --verify-existing
PYTHONPATH=. .venv/bin/python tests/test_build_transformer_week8_materials.py -v
```

The first command refuses to overwrite an existing output directory. The
second recomputes and compares every deterministic artifact without replacing
it.

## Unresolved decisions and blockers

1. Approve or reject the move from Qwen2.5-0.5B to the exact Qwen3 4B Ollama
   Q4 artifact.
2. Approve or reject binary `YES`/`NO` replacing the original ternary labels.
3. Approve or revise the still-proposed designation of 32,000 tokens as the
   primary condition; approval of the three lengths does not settle this role.
4. Resolve the failed bounded non-target validation before collection. Any
   proposed change to recall prompting, filler, output limits, lengths, or
   runtime settings is a protocol decision requiring review and a separately
   frozen revalidation; the failed calls must not be retried as though they
   were missing data.
5. Approve or reject symmetric zero-word recall and studied-target probes.
6. Independently review every proposed foil for semantic unrelatedness.
7. Independently audit a predetermined context/manifest sample, including
   item order, boundaries, zero-word exclusion, token counts, and known keys.
8. Approve the literal prompts, filler and placement rules, probe rotation,
   binary parser, recall format, scoring, and failure handling.

Technical preparation is complete enough for independent review. Scientific
collection remains blocked, and the main experiment was not launched.
