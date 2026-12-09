# Reproduce the Lightning stress test

The reference source is the original recall archive at Git commit `044ef889586cafca1e090e1c9dbf3180972ced27`, unpacked read-only using the [128K reproduction instructions](../nvidia_128k_matched_recall_recognition/reproducibility.md). The stress test uses the same Python 3.12 runtime, tokenizer 0.22.2, Jinja2 3.1.6, Requests 2.34.2, and Matplotlib 3.10.8. The runner verifies the archived files and pinned tokenizer hashes and the analysis verifies the complete 128K checksum inventory.

```sh
experiment=results/nvidia_extended_context_2026_11
python -B "$experiment/stress.py" prepare 256000 "$source_dir"
python -B "$experiment/stress.py" verify 256000 "$source_dir"
python -B "$experiment/stress.py" collect 256000 "$source_dir"
python -B "$experiment/analyze_stress.py" "$source_dir"
```

The allowed stage order is 256,000, 384,000, 512,000 and 768,000 document tokens. The runner requires the immediately preceding stage to have a saved complete analysis before any higher-length inference. The collection step independently reconstructs document bytes from the saved gap lengths, validates the 15 token positions and all 108 payload hashes and recounts the complete prompts. The faster gap-local token search uses the original smallest-prefix rule and reproduced all 15 distinct 128K documents. Each new stage has 27 slots with 15 distinct documents. Filler and repetition rules come from the original archive.

The hosted registry confirms the exact model and may report a serving limit. When no limit is supplied, the first technical smoke call uses the maximum total budget required for the stage, with the original recall prompt. Smoke calls are frozen experimental slots and start sequentially. The smoke passes only on exact model and input-token parity, in-budget usage, a complete stop response and no returned reasoning. The same three calls enter the experimental batch only if the smoke passes. Successful replies remain in atomic attempt files and are reused by payload hash. The runner records full HTTP responses, rate headers and token metadata and halts higher stages on a failed technical gate.

NVIDIA offers this endpoint as free prototyping access. The expected monetary charge is $0 under that offering. Each stage logs exact input and output budgets, caps attempts at 120 including retries, uses up to two concurrent requests and stops starting new requests after one hour per invocation. Account-specific limits are not exposed in the registry. The pacing floor is 2.05 seconds between starts, with a shared cooldown for transient errors. A network timeout can leave the upstream completion status unknown.

The plots and cross-length summaries include complete stages and the 16K–128K Lightning baseline only. A blocked stage keeps its own complete planned trial ledger, raw attempt logs and technical status. The analysis separates misses, false alarms, malformed replies and infrastructure failures. Trial variability is described within cells and the three lists are reported separately. Repeated calls on the same stimulus are not independent list observations.

[NVIDIA prototype endpoint](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) · [Prototype pricing](https://www.nvidia.com/en-us/ai-data-science/foundation-models/nemotron/) · [NIM native context documentation](https://docs.nvidia.com/nim/large-language-models/2.0.10/get-started/advanced/get-started-nemotron-3.5-lightning.html)
