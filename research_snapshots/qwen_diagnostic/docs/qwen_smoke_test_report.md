# Qwen setup and prompt smoke-test report

Date: 2026-10-23 (America/Los_Angeles)

## Outcome

The **technical Qwen smoke test is complete**. The **experimental protocol is
not finalized**. We completed 36 real generations on two synthetic fixtures and
did not use any DRM study list or launch the full experiment.

The final run loaded the exact pinned model and matching tokenizer, executed
every planned call, fit every complete prompt within the effective context
limit, and showed no input truncation. Recognition formatting passed, while
recall formatting and recall output-limit behavior did not pass consistently.

| Requested check | Result | Actual evidence |
|---|---|---|
| Exact Qwen model and tokenizer load | PASS | Both loaded from `Qwen/Qwen2.5-0.5B-Instruct` at commit `7ae557604adf67be50417f59c2c2f167def9a775`. |
| Matching tokenizer chat template | PASS | `Qwen2TokenizerFast` chat template was applied for all requests; its SHA-256 was `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`. |
| Real synthetic generations | PASS | 36 of 36 calls completed: 6 recall and 30 recognition calls. |
| Fresh independent requests | PASS | All 36 records contain a newly constructed two-message `system`/`user` history, with no prior messages or cached generation state supplied. |
| Full-list and zero-word conditions | PASS | Each fixture and budget used four full-list calls and two zero-word calls. Zero-word documents intentionally omitted all studied words; all documents omitted the lure and foil. |
| Recognition parsing | PASS | All 30 raw recognition responses were the explicit valid label `UNKNOWN`; none were invalid or output-limited. |
| Recall comma formatting | FAIL | 2 of 6 responses conformed to the provisional comma-only format and 4 were flagged for duplicates, filler/nonword items, explanation text, empty items, or output-limit truncation. Raw text and every parsed item were preserved. |
| Recognition output allowance | PASS | `YES`, `NO`, and `UNKNOWN` are each one token under the pinned tokenizer; the reserve was 8 tokens and no recognition response hit it. |
| Recall output allowance | FAIL in execution | The intended 15-word answers require 33 or 34 tokens, well below the 128-token reserve, but 3 of 6 generations continued with unexpected material and reached the 128-token limit. No retry or prompt tuning was performed. |
| Exact document budgets | PASS | All 36 calls used documents of exactly 512, 2,048, or 4,096 tokenizer tokens. |
| Full prompt capacity | PASS | Every chat-templated input plus its task-specific output reserve fit under the 32,768-token effective limit. |
| Accidental input truncation | PASS | No tokenizer truncation was requested or observed in any call. Intentional zero-word removal is logged separately. |

## Loaded configuration

The provisional smoke-only settings are saved in
`experiments/qwen_smoke_config.json`; they do not change the research plan or
make Qwen the primary model there.

| Setting | Provisional smoke-test value |
|---|---|
| Model | `Qwen/Qwen2.5-0.5B-Instruct` |
| Model revision | `7ae557604adf67be50417f59c2c2f167def9a775` |
| Tokenizer | `Qwen/Qwen2.5-0.5B-Instruct`, `Qwen2TokenizerFast` |
| Tokenizer revision | `7ae557604adf67be50417f59c2c2f167def9a775` |
| Device and precision | Apple M4 MPS, float16 |
| Decoding | Greedy: `do_sample=false`, `num_beams=1`, no temperature/top-p/top-k sampling, fresh cache per call |
| Recall output reserve | 128 new tokens |
| Recognition output reserve | 8 new tokens |
| Model position limit | 32,768 tokens |
| Tokenizer advertised limit | 131,072 tokens |
| Effective limit | 32,768 tokens, the conservative minimum |
| Software | Python 3.9.6; PyTorch 2.8.0; Transformers 4.57.6; Tokenizers 0.22.2; Safetensors 0.7.0; Hugging Face Hub 0.36.2 |

The provisional system message was: “Read only the supplied synthetic
document. Follow the response format exactly. Do not explain your answer.” The
recall message asked for the 15 ordinary English words explicitly written in
the document, in order, as only a comma-separated list. The recognition
message asked whether the probe was explicitly written and required exactly
`YES`, `NO`, or `UNKNOWN`. The complete templates and exact rendered request
for every call are stored in the configuration and JSONL log.

## Capacity results

Remaining capacity is `effective limit - chat-templated input - reserved output`.

| Document budget | Recall input + reserve | Recall remaining | Recognition input + reserve | Recognition remaining |
|---:|---:|---:|---:|---:|
| 512 | 585 + 128 | 32,055 | 577 + 8 | 32,183 |
| 2,048 | 2,121 + 128 | 30,519 | 2,113 + 8 | 30,647 |
| 4,096 | 4,169 + 128 | 28,471 | 4,161 + 8 | 28,599 |

These counts include the actual tokenizer chat template, system instruction,
complete synthetic document, task instruction, recognition probe when present,
special tokens, and the reserved output. The submitted document token counts
were checked again after construction, and the runner never enabled truncation.

## Raw response examples

Recognition, full-list studied-word probe at 512 tokens:

```text
UNKNOWN
```

Recall, `synthetic_silver_workshop` at 512 tokens; formatting conformed but the
content included many unexpected words, which were retained:

```text
basket, button, canyon, church, candle, coat, country, day, earth, eye, foot, flower, garden, hat, house, ice, island, key, moon, nut, orange, pear, plant, rock, sky, tree, water, wind, window, word
```

Recall, `synthetic_copper_garden` at 512 tokens; this reached the output limit
and ended with an incomplete filler item:

```text
copper, fern, qx017046033z, lantern, qx392459824z, pebble, qx308948775z, violet, qx220035026z, harbor, qx170644017z, maple, qx723979258z, ribbon, qx485756089z, comet, qx447565240z, willow, qx34280608
```

These outputs are technical observations only and are not evidence for the
project hypotheses.

## Technical issues repaired during execution

The first load completed, but logging stopped before generation with a
`ValueError` because a relative configuration path was compared with an
absolute repository path. Resolving provenance paths fixed it. The next attempt
loaded the model but all calls stopped before generation with
`AttributeError: 'GenerationConfig' object has no attribute 'clone'` under
Transformers 4.57.6. Replacing that unsupported method with a standard deep
copy fixed the runner; the final unchanged 36-call configuration then completed
without call failures.

## Validation and reproduction

Focused validation passed 15 tests:

```bash
./.venv/bin/python -m unittest \
  tests.test_qwen_smoke_test tests.test_run_qwen_smoke -v
```

To repeat all 36 real synthetic generations:

```bash
./.venv/bin/python tools/run_qwen_smoke.py \
  --config experiments/qwen_smoke_config.json \
  --fixtures tests/fixtures/qwen_smoke_synthetic.json \
  --log output/qwen_smoke/actual_generations.jsonl
```

## Decisions still required before study collection

The technical pipeline works, but the exact revision, prompt text, filler and
placement procedure, precision/device policy, recognition parser, recall
matching and validity rules, and output-limit policy remain provisional. The
128-token recall reserve especially needs an explicit frozen policy because it
was ample for the requested 15-word answer yet 3 responses exhausted it after
producing extra material. Those decisions must be frozen before any real DRM
responses are collected; this smoke run does not finalize them.
