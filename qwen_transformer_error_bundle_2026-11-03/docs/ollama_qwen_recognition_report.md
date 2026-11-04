# Ollama Qwen recognition pilot

Date: 2026-10-28 (America/Los_Angeles)  
Status: diagnostic model/backend pilot only; not a scientific DRM result

## Outcome

Ollama 0.40.12 was installed on the 24 GB Apple M4 host. The generic
`qwen3:4b` Q4_K_M tag failed the unchanged 20-call screen because its native
template began a thinking trace on every call and the frozen eight-token
allowance ended before a label: all 20 responses were nonempty but invalid.
That model was removed before the next download.

The non-thinking `qwen3:4b-instruct-2507-q4_K_M` tag passed all three staged
checks with no invalid response:

| Stage | Present | Absent | Overall | `YES` | `NO` | Invalid | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frozen short screen | 10/10 | 10/10 | 20/20 | 10 | 10 | 0 | 7.97 s |
| Frozen fresh 15-item validation | 20/20 | 20/20 | 40/40 | 20 | 20 | 0 | 14.92 s |
| Frozen 8,192-token DRM-list diagnostic | 20/20 | 20/20 | 40/40 | 20 | 20 | 0 | 812.56 s |

The 8,192-token stage used the first 20 eligible DRM lists, one studied-word
probe and one clearly unrelated absent probe per list, and no critical-lure
probes. Ollama reported exactly 8,192 prompt tokens for every call. All 40 raw
continuations were the bare expected label, and an independent recount from
the saved JSONL reproduced 40 generations, 40 valid responses, 40 correct
responses, 20 `YES`, and 20 `NO`.

## Exact model and runtime

The successful model tag was `qwen3:4b-instruct-2507-q4_K_M`, with Ollama
digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`,
4.0 billion parameters, GGUF Q4_K_M quantization, and
an advertised 262,144-token model context. The run explicitly allocated a
16,384-token context and Ollama reported 100% GPU use with a 5.1 GB loaded
model allocation. The on-disk Ollama model store was 2.3 GiB, below the 10 GB
added-model ceiling; only the successful model remains installed. The
full-precision Hugging Face checkpoint already on the machine was not removed.

Every request used fresh `system` then `user` messages, `think=false`, no
structured-output constraint, no probability scoring, and these options:

```json
{
  "temperature": 0.0,
  "top_k": 1,
  "top_p": 1.0,
  "min_p": 0.0,
  "seed": 20261028,
  "num_predict": 8,
  "num_ctx": 16384,
  "repeat_penalty": 1.0
}
```

The exact message arrays and installed template are saved because Ollama's
chat API does not return the fully rendered template string. The API does
return the authoritative post-template `prompt_eval_count`, which was used to
enforce the 8,192-token requirement. Prompts were logged before every request:
20 generic-model entries and 100 successful-instruct entries in each of the
two append-only prompt logs.

## Interpretation and boundary

The successful Q4 model can distinguish obvious present and absent items in
short ordinary lists, fresh 15-item lists (including the predefined multiword
items), and the frozen long DRM-list documents. This is strong engineering
evidence for exact list-membership task following on these finite tests. It
does not measure critical-lure false recognition and does not validate the
scientific experiment.

The 9,180-call main protocol was not launched. Its authoritative
specification still names Qwen2.5-0.5B, ternary `Yes`/`No`/`Unknown`, 512-,
2,048-, and 4,096-token documents, and nine explicitly unresolved choices,
including prompts, foils, filler, multiword matching, decoding, and parsing.
Using Qwen3, Ollama/Q4, binary labels, or 8,192-token rendered prompts is a
protocol revision that must be frozen explicitly before target scientific
outcomes are collected.

## Evidence

- Generic-model failure: `output/ollama_qwen3_4b/screen.jsonl`  
  SHA-256 `67a7c4fe41fb890f4964ada27dec01735205a3f68995848b5a6791fba07a4624`
- Successful short screen:  
  `output/ollama_qwen3_4b_instruct_2507_q4_k_m/screen.jsonl`  
  SHA-256 `8e0b10be27580f17d74ce83aa633a637b7a57dcb3475dc8d3acd41241b6971e4`
- Successful fresh validation:  
  `output/ollama_qwen3_4b_instruct_2507_q4_k_m/validation.jsonl`  
  SHA-256 `df198174a284a48b5f59d9609f396020443d54616ca70f1b93cf9e4089f8d22c`
- Successful 8,192-token DRM-list diagnostic:  
  `output/ollama_qwen3_4b_instruct_2507_q4_k_m/drm-8192.jsonl`  
  SHA-256 `26a55e0fa9b5becff5beb1967e04b168e2208983b36c4f75702c8105592aac84`
- Required pre-request logs: `docs/QWEN_PROMPT_LOG.md` and
  `docs/MODEL_SELECTION_PROMPT_LOG.md`
- Reproducible runner and checks: `tools/run_ollama_qwen_recognition.py` and
  `tests/test_run_ollama_qwen_recognition.py`

Ollama references used for backend verification: the official
[Qwen3 tags](https://ollama.com/library/qwen3/tags),
[chat API](https://docs.ollama.com/api/chat),
[generation parameters](https://docs.ollama.com/modelfile), and
[context allocation](https://docs.ollama.com/context-length).
