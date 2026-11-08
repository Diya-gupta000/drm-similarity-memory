# Focused 36,000-token recall diagnostic

## Scope and result

This technical diagnostic ran only the 36,000-document-token condition for filler seeds 1–10. It reused the invented 15-word block-filler recall prompt and the existing exact word-level scorer; it did not continue the length search, use real DRM lists, or launch the full DRM experiment.

No seed returned all 15 studied words in order. The word-level scores were `0, 9, 0, 11, 14, 0, 14, 0, 0, 8`: perfect ordered recall was **0/10**, the median was **4.0/15**, and the range was **0–14/15**. Five seeds copied continuous filler and recalled no words, while the other five returned partial lists scoring 8–14.

## Runtime and token verification

- Model: `qwen3:4b-instruct-2507-q4_K_M` (the installed versioned Qwen3 4B Instruct tag), digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`; Ollama `0.40.12`. The Q4_K_M model-weight quantization is separate from the KV-cache setting below.
- Side-server startup configuration recorded `OLLAMA_KV_CACHE_TYPE:q8_0` and `OLLAMA_FLASH_ATTENTION:true`. The launched model process recorded `--cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on -c 65536`; the allocated cache log independently reported K `(q8_0)` and V `(q8_0)` with 65,536 cells.
- Every document was exactly **36,000 tokens** under `Qwen/Qwen3-4B-Instruct-2507`. Each had 16 continuous alphanumeric filler blocks and 31 space-delimited segments (16 filler blocks alternating with 15 study words); no spaces were introduced inside a filler block.
- Isolated token counts were 24 system-instruction tokens, 95 user-instruction tokens with the document removed, and 13 chat-template overhead tokens. The complete templated request was 36,133 tokens, so the exact full-request non-document delta was 133 tokens. The one-token difference between the isolated-component sum (132) and this delta is a tokenizer boundary effect inside the complete user message.
- `num_ctx=65,536`; the preserved recall output budget was 256 tokens. Each request therefore used at most 36,389 tokens including the full reserved output budget, leaving 29,147 tokens before the context limit.
- For all 10 authoritative seed records, Ollama reported `prompt_eval_count=36,133`, exactly matching the local templated count; no input was truncated.
- Decoding was unchanged: `think=false`, temperature 0, top-k 1, top-p 1, min-p 0, repeat penalty 1, and model sampling seed 20261103.

## Per-seed results

| Filler seed | Recall score | All 15 in order? | Observed error pattern |
|---:|---:|:---:|---|
| 1 | 0/15 | No | Copied one continuous filler substring; hit the 256-token output limit. |
| 2 | 9/15 | No | Returned 10 outputs: six studied words missing, non-item `uloo`, and `quartz` before `parrot`. |
| 3 | 0/15 | No | Copied one continuous filler substring; hit the 256-token output limit. |
| 4 | 11/15 | No | Missing `ukulele`, `napkin`, `oyster`, and `quartz`; returned non-item `uke`; put `teapot` before `satchel`. |
| 5 | 14/15 | No | Omitted `oyster`, inserted non-item `tv`, put `quartz` before `parrot`, and put `teapot` before `satchel`. |
| 6 | 0/15 | No | Copied one continuous filler substring; hit the 256-token output limit. |
| 7 | 14/15 | No | Omitted `velvet`; the 14 recovered studied words otherwise remained in their original relative order. |
| 8 | 0/15 | No | Copied one continuous filler substring; hit the 256-token output limit. |
| 9 | 0/15 | No | Copied one continuous filler substring; hit the 256-token output limit. |
| 10 | 8/15 | No | Omitted seven items; the eight recovered studied words remained in their original relative order. |

No seed copied prompt instructions. Seeds 1, 3, 6, 8, and 9 copied filler; their incomplete outputs are retained as results rather than technical failures.

## Technical retry note

The first 10-seed pass completed, but an external replacement of the long-lived JSONL path left only the first request reachable after the process exited. Because the raw outputs were not all durably saved, this was treated as a technical logging failure. The logger was changed to reopen, flush, and `fsync` the path for every record, then the same seeds were retried with the identical prompts, documents, model, server, context, and decoding settings. Every retry reproduced its first-pass score, termination reason, and observed response prefix/pattern; the complete retry generations are the authoritative raw outputs. Thus there are 10 analyzed seed results and 10 same-seed technical logging retries (20 Qwen requests total), with a separate pre-request prompt-log entry for every request and no transport/model errors.

## Files

- Authoritative raw requests, full raw outputs, token accounting, scoring details, and runtime metadata: `output/qwen3_ollama_ctx_sweep/recall_block_filler_36k_10seeds_q8kv_2026-11-06_retry.jsonl` (SHA-256 `8bda19b3e2a3ed2d7c71f712a139906733e71b42633e8679a109603297ac73ee`)
- Side-server startup and runtime log: `output/qwen3_ollama_ctx_sweep/ollama_side_q8kv_36k_10seeds_2026-11-06.log` (SHA-256 `d2526a55c6fcd4c6e90f61ca8bbafec153763df574357bff8fd2a913bf53b133`)

At exactly 36,000 document tokens, recall was highly seed-dependent and split between complete failure through filler copying and partial recovery. There was no perfect ordered recall in 10 distinct filler seeds, so the focused 36K result is **0/10 perfect**, median **4/15**, range **0–14/15**.
