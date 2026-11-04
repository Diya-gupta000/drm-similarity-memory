# Bounded non-target runtime validation

Date: 2026-10-30  
Status: **FAIL**  
Data classification: diagnostic pilot only; not scientific data

The fixed validation used `qwen3:4b-instruct-2507-q4_K_M` at digest
`0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`,
the proposed chat messages and greedy settings, and configured
`num_ctx=65,536`.
It used three invented 15-item lists with screened alphanumeric filler and no
target DRM items or lures. Requests used `stream=false`, `think=false`, and
`keep_alive=10m`; no call was retried or tuned, and no conversational history
was carried between calls.

| Document tokens | Task | Probe | Expected | Raw response (preview) | Parsed/result | Actual input tokens | Output tokens | Stop | Active-timer seconds | Wall-clock seconds |
|---:|---|---|---|---|---|---:|---:|---|---:|---:|
| 16,000 | recall | — | 15 items | f9, q7, k5, x7, w4, w7, n4, s3, c6, v6, n1, l3, c8, r1, c0, l8, k8, n8, l1, g1,  | invalid; 0/15 recovered | 16133 | 256 | length | 150.83 | 150.86 |
| 16,000 | recognition | present | YES | YES | YES | 16123 | 2 | stop | 121.75 | 121.79 |
| 16,000 | recognition | absent | NO | NO | NO | 16122 | 2 | stop | 0.72 | 0.76 |
| 32,000 | recall | — | 15 items | p4, g4, t9, s1, j9, k3, x2, s9, j1, y8, y8, s7, l8, h1, b4, g0, f6, b9, y2, h7,  | invalid; 0/15 recovered | 32133 | 256 | length | 489.51 | 489.54 |
| 32,000 | recognition | present | YES | YES | YES | 32123 | 2 | stop | 508.59 | 2755.12 |
| 32,000 | recognition | absent | NO | NO | NO | 32122 | 2 | stop | 2.71 | 2.76 |
| 60,000 | recall | — | 15 items | k0, n1, l2, q1, z7, b2, f7, x4, w3, x7, q8, k3, t8, n8, v4, b3, b9, t6, v7, j7,  | invalid; 0/15 recovered | 60133 | 256 | length | 1335.56 | 5005.99 |
| 60,000 | recognition | present | YES | YES | YES | 60123 | 2 | stop | 1276.66 | 3544.70 |
| 60,000 | recognition | absent | NO | NO | NO | 60122 | 2 | stop | 2.22 | 2.32 |

## Verdict

- Runtime feasibility: **FAIL**
- Present/absent recognition behavior: **PASS**
- Recall formatting and complete recovery: **FAIL**
- Overall bounded validation: **FAIL**
- Peak sampled Ollama-process RSS: 13.79 GiB
- Minimum sampled system free-memory percentage: 4%
- Sum of per-call active-timer latency: 64.81 minutes
- Sum of per-call wall-clock latency: 201.23 minutes

Full exact messages, raw outputs, parsing flags, token counts, stopping fields,
per-call latency, Ollama timings, and memory samples are preserved unchanged in
`output/transformer_runtime_validation/runtime_results.jsonl`. The corrected
derived scoring and wall-clock timing are in `runtime_results_rescored.jsonl`.
This validation does not approve any other protocol decision and does not
authorize the main experiment.
