# Qwen3-4B continuous-block recall transition diagnostic

Date: 2026-11-04 (America/Los_Angeles)

## Result

The bounded adaptive search found an operational transition bracket from **32,000 to 36,000 requested document tokens**. The matched 32k control was **mixed but majority-successful (2/3 exact)**, while 36k, 40k, and 48k were each **0/3 exact**. This is a diagnostic bracket, not a precisely estimated capacity threshold.

The exact-success majority classifications were monotonic along the tested path (`48k fail -> 40k fail -> 36k fail`, against the matched 32k majority success). Recovery quality was not monotonic: mean exact-item recovery was 14.7 at 32k, 3.3 at 36k, 4.7 at 40k, and 6.7 at 48k. The results therefore suggest seed-sensitive instability with an abrupt loss of exact recall between the tested 32k and 36k cells, not evidence for a sharp underlying threshold.

## Verified runtime and model

- Every new run used a separate Ollama server on `http://127.0.0.1:11499`. The server process was launched with `OLLAMA_KV_CACHE_TYPE=q8_0` and `OLLAMA_FLASH_ATTENTION=1`; startup logs normalized these to `OLLAMA_KV_CACHE_TYPE:q8_0` and `OLLAMA_FLASH_ATTENTION:true`.
- Model-load logs independently showed `--cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on`, `flash_attn = enabled`, and KV allocations with both `K (q8_0)` and `V (q8_0)`. No f16 or other KV-cache fallback occurred. Model-weight quantization remained the separate `Q4_K_M` setting.
- The exact installed model was `qwen3:4b-instruct-2507-q4_K_M`, digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`, on Ollama 0.40.12. The shorter historical tag `qwen3:4b-instruct` was absent from the current tag list; the full tag at the established digest was used rather than silently substituting a model or recreating an alias.
- `caffeinate -dimsu` remained active during collection. Calls were sequential. The side server was restarted between later seeds to release resident model/cache memory; every restart used and re-logged the same required environment.
- Before the first model load, swap was about 6.85 GiB used. Per-request pre-call swap ranged from 5.92 to 15.35 GiB; the recorded post-call peak was 15.35 GiB after 48k seed 2. High and variable swap coincided with highly variable elapsed times, so runtime comparisons are not performance benchmarks.
- All 12 chat payloads were appended to the QWEN prompt log before transmission. There were no request errors or retries.

Server evidence is in `ollama_side_q8kv_*2026-11-04.log`. All ten server logs contain the q8 key/value cache flags, flash-attention flag, enabled flash-attention line, and q8 key/value KV-allocation line.

## Setup and comparability

Every rendered document was inspected before its model call. Each contained exactly 16 continuous random `[a-z0-9]+` filler blocks and the 15 studied words as the only other space-delimited segments (31 segments total); no spaces, newlines, or separators occurred inside a filler block. The prompt template, studied-word order, placement rule, `think=false`, output allowance, and decoding options were held fixed.

Filler seeds 1, 2, and 3 change only the deterministic random filler text. The model sampling seed stayed fixed at `20261103`; with temperature 0 and `top_k=1`, the three cells do not represent sampling-seed variation.

A programmatic comparison of the historical 32k/64k records and all new requests found the same normalized prompt-template hash, continuous-filler structure, and greedy options. The historical 32k evidence mixed two unrecorded/default-cache runs with one q8 control, so seeds 1-3 were rerun under the verified q8 configuration. The historical 64k file contains two failures labeled as q8 runs, but does not preserve startup/configuration logs; it is supporting evidence only. The new, fully verified 48k failures provide the upper evidence used by the adaptive search.

## Aggregate outcomes

| Requested document tokens | Actual document tokens by seed | Seed 1 | Seed 2 | Seed 3 | Exact success | Majority classification |
|---:|---|---:|---:|---:|---:|---|
| 32,000 | 32,000 / 32,000 / 31,994 | 15/15 exact | 15/15 exact | 14/15 | 2/3 | **Mixed; success** |
| 36,000 | 35,989 / 35,991 / 35,993 | 0/15 | 10/15 | 0/15 | 0/3 | Fail |
| 40,000 | 39,995 / 39,996 / 40,000 | 0/15 | 14/15 | 0/15 | 0/3 | Fail |
| 48,000 | 47,997 / 48,000 / 47,996 | 10/15 | 10/15 | 0/15 | 0/3 | Fail |

The prior 64k supporting records were 0/15 on both seeds (actual document lengths 63,992 and 63,994), copying filler or prompt prose to the output limit.

## Individual outcomes and context fit

| Length | Seed | Full input / `num_ctx` | Recovery and first divergence | Other errors | Output / reason | Elapsed |
|---:|---:|---:|---|---|---:|---:|
| 32k | 1 | 32,133 / 32,768 | 15/15; none | Exact | 43 / stop | 466.2 s |
| 32k | 2 | 32,133 / 32,768 | 15/15; none | Exact | 43 / stop | 500.5 s |
| 32k | 3 | 32,127 / 32,768 | 14/15; expected `oyster` at output 7, got `parrot` | Missing position 7; correct prefix 6 | 40 / stop | 524.2 s |
| 36k | 1 | 36,122 / 36,864 | 0/15; expected `saffron`, got `NONE` | All positions missing | 2 / stop | 2,222.7 s |
| 36k | 2 | 36,124 / 36,864 | 10/15; expected `ukulele`, got `uloo` | Missing positions 2, 3, 4, 6, 7; order inversions; one non-item | 30 / stop | 482.2 s |
| 36k | 3 | 36,126 / 36,864 | 0/15; filler at output 1 | All positions missing; filler copied | 256 / length | 519.8 s |
| 40k | 1 | 40,128 / 40,960 | 0/15; expected `saffron`, got `none` | All positions missing | 2 / stop | 717.5 s |
| 40k | 2 | 40,129 / 40,960 | 14/15; expected `oyster` at output 7, got `parrot` | Missing position 7; correct prefix 6 | 40 / stop | 866.6 s |
| 40k | 3 | 40,133 / 40,960 | 0/15; filler at output 1 | All positions missing; filler copied | 256 / length | 1,299.4 s |
| 48k | 1 | 48,130 / 49,152 | 10/15; expected `ukulele`, got `oyster` | Missing positions 2, 3, 4, 6, 11; order inversions | 26 / stop | 698.6 s |
| 48k | 2 | 48,133 / 49,152 | 10/15; expected `ukulele`, got `oyster` | Missing positions 2-6 | 28 / stop | 813.5 s |
| 48k | 3 | 48,129 / 49,152 | 0/15; filler at output 1 | All positions missing; filler copied | 256 / length | 4,626.1 s |

For every row, Ollama's `prompt_eval_count` exactly matched the tokenizer's full chat-input count. Each `num_ctx` included the full input, chat-template overhead, and the reserved 256 output tokens; no run was truncated. There were no duplicate outputs and no spelling-tolerant match within two edits. `uloo` was retained as a non-item rather than coerced into `ukulele`. The `NONE` responses were the prompt's permitted escape label, not copies of prompt prose; no new run copied instruction prose. Seeds 3 at 36k, 40k, and 48k copied filler to the output limit.

Errors were not confined to late positions. The 32k and 40k near-misses affected the middle item at position 7, while other failures affected early, middle, and late positions or failed immediately. Partial recovery was nonmonotonic across length (especially seed 2: 10/15 at 36k, 14/15 at 40k, 10/15 at 48k), so the binary search located only an operational exact-success bracket; it did not establish a monotonic degradation curve.

## Artifacts

- Raw requests and generations: `recall_block_filler_bisect.jsonl`
- This report: `recall_block_filler_bisect_report.md`
- Runner: `../../tools/run_ollama_recall_block_filler.py`
- Historical comparison: `recall_block_filler.jsonl`, `recall_block_filler_64k_q8kv.jsonl`
- Server logs: `ollama_side_q8kv_*2026-11-04.log`

Only invented technical items were used. This diagnostic did not launch the main DRM experiment or change the approved research protocol.
