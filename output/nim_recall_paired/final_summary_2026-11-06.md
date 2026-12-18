# Paired-seed recall on small free hosted models (2026-11-06)

Task: 15 invented words in continuous alphanumeric filler, nested per-seed documents (Qwen3 tokenizer length), same recall prompt and scoring as the Ollama Qwen3-4B runs, temperature 0, 256-token answer limit for reasoning-off arms (8,192-16,384 for reasoning-on). One run per model x length x seed. Score = distinct study words recalled out of 15; perfect = all 15 in original order.

## Overall

| Model | Reasoning | Lengths | Runs | Perfect ordered | Median /15 | Mean /15 | Range | Filler copy | Said NONE | No answer | Partial |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Nemotron 3.5 Lightning 30B-A3B | off | 8k-64k | 80 | 1 | 0 | 3.8 | 0-15 | 54 | 0 | 0 | 25 |
| Nemotron 3.5 Lightning 30B-A3B | on | 8k-24k | 24 | 1 | 0 | 2.1 | 0-15 | 0 | 0 | 20 | 3 |
| Nemotron 3 Nano Omni 30B-A3B | off | 8k-64k | 80 | 0 | 0 | 1.8 | 0-12 | 6 | 59 | 0 | 15 |
| Liquid LFM 2.5 2.6B (OpenRouter free) | on | 8k-24k | 29 | 0 | 0 | 0 | 0-0 | 0 | 0 | 29 | 0 |
| Recursive Flint v1.0 (OpenRouter free) | on | 8k-8k | 9 | 0 | 0 | 0 | 0-0 | 0 | 0 | 9 | 0 |

## By length (reasoning off, 10 seeds per cell)

| Model | Doc tokens | Perfect | Median /15 | Mean /15 | Range |
|---|---|---|---|---|---|
| Nemotron 3.5 Lightning 30B-A3B | 8,000 | 1/10 | 2.5 | 5.1 | 0-15 |
| Nemotron 3.5 Lightning 30B-A3B | 16,000 | 0/10 | 2 | 5.3 | 0-13 |
| Nemotron 3.5 Lightning 30B-A3B | 24,000 | 0/10 | 5 | 5.5 | 0-12 |
| Nemotron 3.5 Lightning 30B-A3B | 32,000 | 0/10 | 0 | 3 | 0-10 |
| Nemotron 3.5 Lightning 30B-A3B | 36,000 | 0/10 | 2.5 | 4.2 | 0-10 |
| Nemotron 3.5 Lightning 30B-A3B | 40,000 | 0/10 | 0 | 1.7 | 0-9 |
| Nemotron 3.5 Lightning 30B-A3B | 48,000 | 0/10 | 0 | 3 | 0-12 |
| Nemotron 3.5 Lightning 30B-A3B | 64,000 | 0/10 | 0 | 2.5 | 0-11 |
| Nemotron 3 Nano Omni 30B-A3B | 8,000 | 0/10 | 0 | 4.4 | 0-12 |
| Nemotron 3 Nano Omni 30B-A3B | 16,000 | 0/10 | 0 | 0.8 | 0-5 |
| Nemotron 3 Nano Omni 30B-A3B | 24,000 | 0/10 | 0 | 1 | 0-8 |
| Nemotron 3 Nano Omni 30B-A3B | 32,000 | 0/10 | 0 | 2 | 0-11 |
| Nemotron 3 Nano Omni 30B-A3B | 36,000 | 0/10 | 0 | 2.5 | 0-9 |
| Nemotron 3 Nano Omni 30B-A3B | 40,000 | 0/10 | 0 | 2 | 0-9 |
| Nemotron 3 Nano Omni 30B-A3B | 48,000 | 0/10 | 0 | 1.4 | 0-8 |
| Nemotron 3 Nano Omni 30B-A3B | 64,000 | 0/10 | 0 | 0.4 | 0-4 |

## Seed vs length (reasoning off)

Share of score variance explained by seed vs document length (two-way main effects): Lightning 43% seed / 7% length; Nano Omni 39% seed / 12% length. Seed-mean scores correlate r=0.45 across the two models (seed 4 strong in both, seed 9 scored 0 in every run of both).

## Notes

- Reasoning-on arms mostly returned no final answer: the models copied filler inside their reasoning until the token limit (Lightning stopped after 24 runs; LFM and Flint cannot disable reasoning). LFM was heavily rate-limited (13 technical errors logged, retried).
- Phi models and most other small NIM catalog entries (Gemma 3 4B, Mistral 7B, Granite 8B, Zamba2 7B, Nemotron Nano 3) returned 404 model-not-found; Nemotron 3.5 Bolt E4B is not in OmniRoute's live catalog.
- One run per cell: preliminary diagnostic, not a validated capacity estimate.

Raw data: recall_paired_*_2026-11-06.jsonl in this folder; generator tools/run_nim_recall_paired.py.
