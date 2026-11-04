# TODO

## Find where Qwen3-4B-Instruct recall breaks between 32k and 64k tokens

Status: open (added 2026-11-03)

Block-filler recall with `qwen3:4b-instruct` works at about 32,000 document tokens (15/15 in order on 3 of 3 runs, including the 8-bit KV control) but fails at about 64,000 tokens (0/15 on 2 of 2 runs, copying filler or the prompt text). Binary-search the document length in between to see whether it fails suddenly or degrades gradually.

- Lengths: 48k first; then 40k or 56k depending on the result; then halve the interval again (e.g. 36k/44k or 52k/60k) until it is about 4k wide.
- Use at least 3 seeds per length, since single runs flip between seeds (e.g. one 4k seed copied filler).
- For each run, record: items recovered, exact 15 in order, misspellings, non-item outputs, `done_reason`, and how far the recall gets before it breaks (does it miss the first, middle, or last words?).
- Runtime: q8_0 KV + flash attention on a side Ollama server, `num_ctx` sized per document, and keep the Mac awake with `caffeinate`. Check `sysctl vm.swapusage` first. A ~48k call should take about 6 minutes.
- Command template:
  `tools/run_ollama_recall_block_filler.py --host http://127.0.0.1:11499 --lengths 48000 --seeds 1 2 3 --out output/qwen3_ollama_ctx_sweep/recall_block_filler_bisect.jsonl`
- Evidence so far: `output/qwen3_ollama_ctx_sweep/recall_block_filler.jsonl`, `output/qwen3_ollama_ctx_sweep/recall_block_filler_64k_q8kv.jsonl`.
