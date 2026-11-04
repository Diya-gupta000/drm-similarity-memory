# No-filler recognition model-selection pilot

Date: 2026-10-27  
Status: diagnostic model-selection pilot only; not a DRM result

## Outcome

Correction, 2026-10-28: the saved Qwen3 outputs are 20/20 and 40/40, but the
Transformers 4.57.6 runner did not actually use the intended greedy decoding.
Its model-default restoration replaced the supplied default-valued
`do_sample=false` field with Qwen3's `do_sample=true` defaults. The runner now
passes `use_model_defaults=false`, but the preserved runs were not rerun and
therefore cannot establish a deterministic float16 qualifier. The raw sampled
answers remain valid finite-test observations; the earlier greedy-method
claim is withdrawn.

## Fixed scope and method

The comparison reused complete, comparable results for the three earlier
Qwen2.5 checkpoints. Before testing a new candidate, we froze a four-model
order, exact revisions, a 10,000,000,000-byte additional-disk ceiling, and a
fresh validation set. The new screen used the unchanged 20-call capability
gate: ten 3–5-item ordinary lists, with one present and one unrelated absent
probe per list. A screen pass required 20/20 and no invalid response.

Only screen passers received the fresh validation: twenty 15-item ordinary
lists, one present and one unrelated absent probe per list in independent
calls, for 40 calls total. Present positions were balanced and the materials
contained the predefined phrases `traffic light`, `ice cream`, `paper clip`,
`coffee shop`, `tennis court`, `school bus`, `dining room`, and `rain coat`;
five were present probes. Exact complete-item membership determined the answer
key before generation. The materials, key, and plan are in
`experiments/no_filler_recognition_validation.json`,
`docs/no_filler_recognition_validation_answer_key.md`, and
`experiments/no_filler_model_selection_plan.json`.

Every new call used the model's native tokenizer and chat template with the
same two messages: one system instruction followed by one user message. There
was no role adaptation, conversational carryover, retry, demonstration,
model-specific wording, probability-based scoring, or prompt change after an
answer. Generation used Transformers 4.57.6 and PyTorch 2.8.0 on Apple MPS,
float16, no quantization, one beam, cache enabled, and at most eight new
tokens. Greedy decoding was intended, but the correction above applies to
Qwen3; the other candidate runs did not show the same Qwen3 model-default
override. The parser accepted only the exact stripped labels `YES` and `NO`;
other text remained invalid.

## Hardware and candidate verification

The host was an Apple M4 MacBook Air with 24 GB unified memory. The official
model documentation and safetensors metadata were checked before the frozen
plan. All candidates are instruction-tuned, have fewer than 10 billion total
parameters, and support the installed Transformers backend:

| Candidate | Exact revision | Total parameters | Documented context | Actual cached download |
|---|---|---:|---:|---:|
| [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) | `cdbee75f17c01a7cc42f958dc650907174af0554` | 4,022,468,096 | 262,144 | 8,060,919,808 B |
| [Phi-3.5-mini-instruct](https://huggingface.co/microsoft/Phi-3.5-mini-instruct) | `2fe192450127e6a83f7441aef6e3ca586c338b77` | 3,821,079,552 | 131,072 | 7,644,672,000 B |
| [Granite-3.3-2B-Instruct](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct) | `707f574c62054322f6b5b04b6d075f0a8f05e0f0` | 2,533,539,840 | 131,072 | 5,071,888,384 B |
| [SmolLM2-1.7B-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) | `31b70e2e869a7173562077fd711b654946d38674` | 1,711,376,384 | 8,192 | 3,426,275,328 B |

The context figures above are model capacities, not prompt lengths. Saved
per-call records contain actual rendered-input token counts and remaining
capacity. All downloads were unquantized native Transformers snapshots at the
listed revision; no full-precision staging copy was downloaded for a
quantized runtime.

## Results

The fresh validation was not run for any model that failed the frozen screen.
Runtime is total wall time for the shown stage, and peak memory is process peak
resident memory where it was recorded. Earlier 0.5B and 1.5B outputs predated
the telemetry added to the current runner, so total runtime and peak memory
are unavailable for those preserved runs.

| Model and exact revision | Parameters | Backend / precision | Screen present | Screen absent | Fresh present | Fresh absent | Invalid | Runtime; peak memory | Download and cleanup | Result |
|---|---:|---|---:|---:|---:|---:|---:|---|---|---|
| Qwen2.5-0.5B-Instruct `7ae55760…` | 494,032,768 | Transformers/MPS, fp16, no quant. | 10/10 | 0/10 | not run | not run | 0 | telemetry unavailable | 999,600,128 B old cache removed after hash/revision check | Screen fail |
| Qwen2.5-1.5B-Instruct `989aa798…` | 1,543,714,304 | Transformers/MPS, fp16, no quant. | 5/10 | 10/10 | not run | not run | 0 | telemetry unavailable | 3,098,996,736 B old cache removed after hash/revision check | Screen fail |
| Qwen2.5-3B-Instruct `aa8e7253…` | 3,085,938,688 | Transformers/MPS, fp16, no quant. | 7/10 | 10/10 | not run | not run | 0 | screen 37.80 s; 4.15 GiB | 6,183,489,536 B old cache removed after hash/revision check | Screen fail |
| Qwen3-4B-Instruct-2507 `cdbee75f…` | 4,022,468,096 | Transformers/MPS, fp16, no quant.; sampled by model defaults | **10/10** | **10/10** | **20/20** | **20/20** | **0** | screen 43.26 s, 5.18 GiB; validation 60.09 s, 7.85 GiB | 8,060,919,808 B; retained later | Method mismatch; deterministic status unresolved |
| Phi-3.5-mini-instruct `2fe19245…` | 3,821,079,552 | Transformers/MPS, fp16, no quant. | 10/10 | 10/10 | 19/20 | 20/20 | 0 | screen 40.53 s, 6.33 GiB; validation 109.64 s, 9.64 GiB | 7,644,672,000 B; removed | Validation fail |
| Granite-3.3-2B-Instruct `707f574c…` | 2,533,539,840 | Transformers/MPS, fp16, no quant. | 3/10 | 1/10 | not run | not run | 9 | screen 26.32 s; 8.39 GiB | 5,071,888,384 B; removed | Screen fail |
| SmolLM2-1.7B-Instruct `31b70e2e…` | 1,711,376,384 | Transformers/MPS, fp16, no quant. | 1/10 | 10/10 | not run | not run | 0 | screen 22.98 s; 4.19 GiB | 3,426,275,328 B; removed | Screen fail |

The saved Qwen3 runs returned exactly 30 `YES` and 30 `NO` labels across the
two stages, including correct `YES` responses for all five probed multiword
items. Phi's only validation error was `NO` for the present phrase `school
bus`, which was the fifteenth complete item in its list. Granite produced nine
punctuated `NO.` continuations; under the frozen exact-label parser these are
invalid, not silently converted to `NO`. SmolLM2 answered `NO` to nine of ten
present probes. There were no execution failures in any new run.

## Disk-budget handling

Each new snapshot fit the 10 GB maximum additional footprint. Candidates were
downloaded and tested one at a time, and the verified model-specific cache was
removed before the next download. Before that, the three old Qwen2.5 caches
were removed only after matching their exact revisions to preserved output
hashes. No environment, credential, unrelated cache, or result file was
removed. The cache event record is
`output/no_filler_model_selection/cache_events.jsonl`; after final cleanup the
machine reported 24,730,693,632 free bytes, and no tested model snapshot
remained in the Hugging Face model cache. Qwen3 was downloaded again during a
later, separately reported Ollama/backend session.

## Recommendation and boundary

The preserved Transformers comparison no longer selects a deterministic
winner because the Qwen3 decoding method differed from the frozen method.
Phi was locally runnable but did not meet the fixed 100% validation threshold.
A later, separately labeled Ollama Q4_K_M run correctly enforced greedy
decoding and passed the same screen and validation; see
`docs/ollama_qwen_recognition_report.md`. No critical-lure result informed
either engineering comparison.

At the time, the smallest next step was a separately frozen validation of the
candidate checkpoint using the actual experimental recognition prompt
structure and the document lengths needed for the study, while explicitly
testing multiword item preservation. A later Ollama Q4_K_M diagnostic
completed that staged recognition work, as reported separately; this original
Transformers session did not.

## Evidence and reproduction

Exact messages, rendered prompts, raw continuations, parsed answers, expected
answers, revisions, precision, settings, token counts, timing, memory, and
failure lists are preserved in:

- `output/no_filler_model_selection/qwen3_4b_instruct_2507/screen.jsonl`
  (SHA-256 `11055bdd23c8b080d8c0a656e743f5fc25febc3a12fe4888c12f6427b26b8351`)
- `output/no_filler_model_selection/qwen3_4b_instruct_2507/validation.jsonl`
  (SHA-256 `b04229b1091249ea8666a15fd838d2f4045b951aa412650e39fda9a27a54e502`)
- `output/no_filler_model_selection/phi_3_5_mini_instruct/`
- `output/no_filler_model_selection/granite_3_3_2b_instruct/`
- `output/no_filler_model_selection/smollm2_1_7b_instruct/`
- `docs/MODEL_SELECTION_PROMPT_LOG.md` and, for Qwen3, the required append-only
  `docs/QWEN_PROMPT_LOG.md`

To reproduce the preserved Qwen3 candidate without overwriting results:

```bash
./.venv/bin/python tools/manage_model_selection_cache.py download \
  --candidate qwen3_4b_instruct_2507
./.venv/bin/python tools/run_no_filler_model_selection.py \
  --candidate qwen3_4b_instruct_2507 --stage screen \
  --output output/no_filler_model_selection/reproduction_qwen3_screen.jsonl
./.venv/bin/python tools/run_no_filler_model_selection.py \
  --candidate qwen3_4b_instruct_2507 --stage validation \
  --output output/no_filler_model_selection/reproduction_qwen3_validation.jsonl
./.venv/bin/python tools/manage_model_selection_cache.py cleanup \
  --candidate qwen3_4b_instruct_2507
```

Each reproduction request would append a new prompt-log entry before model
generation. The commands were not rerun after the preserved comparison.
