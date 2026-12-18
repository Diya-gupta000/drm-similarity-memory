# Reproduce the 128K Lightning diagnostic

Run from the repository root with Python 3.12, tokenizers 0.22.2, Jinja2 3.1.6 and requests 2.34.2. The optional figure command uses Matplotlib 3.10.8. The runner checks the archived tokenizer files against their recorded SHA-256 hashes before loading them.

```sh
source_dir=$(mktemp -d)
git archive 044ef889586cafca1e090e1c9dbf3180972ced27 \
  output/nvidia_length_sweep_2026-11-08 \
  output/nvidia_filler_pilot_2026-11-07 output/nvidia_at_filler_2026-11-08 \
  tools/run_nvidia_filler_pilot.py tools/run_nvidia_at_filler.py \
  tools/run_nvidia_length_sweep.py tools/run_ollama_recall_block_filler.py \
  tools/qwen_smoke_test.py tests/test_nvidia_length_sweep.py data/v1.0/appendix_a.csv \
  | tar -xf - -C "$source_dir"
experiment=results/nvidia_128k_matched_recall_recognition
python "$experiment/run.py" verify "$source_dir"
python "$experiment/analyze.py" "$source_dir" --plot
```

The original builder and frozen inputs can regenerate the documents in a fresh copy of the experiment directory using the `prepare` phase. The separate `verify` phase reconstructs document bytes independently from the recorded gap lengths, checks the frozen hashes and token offsets against the original placement rule, and re-renders and counts every payload. The 27 slots include 15 distinct documents because each continuous filler repeats the same bytes three times per list. Digit seeds 1, 2 and 3 each draw 72,000 digits per gap and use the needed prefix. All four calls for one slot use the same document bytes.

The historical experiment counted document tokens separately from chat-template overhead and applied a 65,536-token local safety cap. The 128K plan uses the same counting rule and a 262,144-token offline sanity bound from the pinned tokenizer configuration. The hosted capacity gate is separate. It requires the requested returned model ID, exact prompt-usage parity and an in-budget completion with thinking disabled on three fixed requests. Usage parity checks for truncation that changes input token count. The API does not publish the deployed tokenizer commit or provide a digest of the server's input tokens, so it cannot attest to byte identity of its internal representation or to its maximum context above the tested requests.

The `smoke` phase submits three predetermined calls from the frozen plan. The `run` phase requires a passing smoke receipt and reuses successful responses by call ID and payload hash. The runner reads the NVIDIA key from the repository's local `.env`. It spaces starts at least 2.05 seconds apart and limits concurrency to two independent cells. A network timeout can leave the upstream completion status unknown. A retry can therefore repeat an upstream request whose response never reached this machine.

The analysis replays the historical scoring code against raw responses, matches recall and recognition by list, length, filler, repeat slot and document SHA-256, and reports the three lists separately. The shorter comparison uses only the three shared Lightning fillers. Rates use valid recognition replies as denominators, with malformed and missing replies counted separately. Recall keeps the original distinct-studied-word score and reports formatting, duplicates and copied filler alongside it. The three DRM lists are fixed cases, and same-document repeats do not constitute additional independent list observations.
