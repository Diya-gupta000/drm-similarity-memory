# Long-context retrieval-control validation

Checked 2026-11-16 with no inference request. Offsets use decimal K, so the four targets are 128,000, 256,000, 512,000 and 768,000. They are zero-based document-relative indices of the first complete-document token overlapping the target literal's first character.

## Validation

| Target | Document tokens | Before | Target span | After span | Marker count +/− | Local request tokens +/− | Output reserve | Headroom +/− | Status |
|---:|---:|---:|---:|---:|:---:|:---:|---:|:---:|---|
| 128,000 | 900,000 | 128,000 | 15 | 771,985 | 1/0 | 900,099/900,099 | 256 | 99,645/99,645 | LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING |
| 256,000 | 900,000 | 256,000 | 15 | 643,985 | 1/0 | 900,099/900,099 | 256 | 99,645/99,645 | LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING |
| 512,000 | 900,000 | 512,000 | 15 | 387,985 | 1/0 | 900,099/900,099 | 256 | 99,645/99,645 | LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING |
| 768,000 | 900,000 | 768,000 | 15 | 131,985 | 1/0 | 900,099/900,099 | 256 | 99,645/99,645 | LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING |

The present document contains `ZXQMARKER314159ZXQ` exactly once; the absent document contains it zero times and substitutes the equal-byte-length, equal-token-length literal `ZXQABSENT314159ZXQ`. Within every pair the digit filler before and after the target is byte-identical, the document byte length is equal, and the retrieval query is identical. The same seeded filler stream is reused at all four positions. `After span` excludes the target span itself.

## Document hashes

| Target | Present SHA-256 | Absent SHA-256 |
|---:|---|---|
| 128,000 | `b6f02daf60928435ab4fbd1c0042125490975ee986f94d16e89680e90e748f08` | `aecbe9d902e33facb2466aa44e98aaababfb29044d78e2b6582ea83f84f66343` |
| 256,000 | `59e39be9a8fe0d38dafff5cff1e93dcbd5ece2c6226e2cd95e2370b7db8ad98e` | `7486a77736c1b9b5792ca1501f4bb93330c71bb35684f0cc318d54a8d6bc4fa9` |
| 512,000 | `65ccde6ac4e788d70dd69ab9d7241f4e403d1f284fe8d1021ee01f138b7d60a7` | `34766135a3777ba32bc88b0ee97062427df97c5292ec98c79d170a1da275f79c` |
| 768,000 | `87268790903fd5f5d4f7f53b05195307e81110e1fbeb0885f37dd5852815cf50` | `4cd3375dc5fad05d42d70daac40405313939206642ec4f8b4927b1ffc4992c3e` |

## Compatibility evidence

The authoritative repository protocol names `Qwen/Qwen2.5-0.5B-Instruct`, leaves the experimental model/tokenizer revision unresolved, and specifies no API endpoint. Its technical smoke test pins tokenizer revision `7ae557604adf67be50417f59c2c2f167def9a775`, but that is explicitly not a frozen experimental choice. The [official Qwen model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) documents a 32,768-token full context and 8,192-token generation limit. Consequently all four requested positions are **incompatible with the protocol model**, and API compatibility and pricing for the actual experiment remain pending a new approved long-context target.

For local construction only, this package assumes the repository's implemented retrieval stack: `nvidia/nemotron-3.5-lightning-30b-a3b` at `https://integrate.api.nvidia.com/v1/chat/completions` with the pinned tokenizer `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4@bee7596271d1495f6992ae224aefde4410e816b8`. The [official NVIDIA model page](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) and [model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard) advertise up to 1M context. The [official endpoint reference](https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer) documents the exact chat-completions endpoint and a 1–32,768 `max_tokens` range. The local 256-token reserve is inside that output limit.

The pinned NVIDIA tokenizer configuration itself records `model_max_length=262144`, while the current model page advertises 1M. Raw local tokenization succeeds beyond that metadata value, but only a live endpoint request can establish hosted acceptance and provider/local count parity. NVIDIA does not publish a numeric JSON request-body limit for this endpoint in the cited reference. Therefore every row is `LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING`, not a claim that the protocol selected NVIDIA or that a 900K request was accepted.

## Cost

These dollar figures are conditional on the assumed NVIDIA target, not the unresolved protocol target. The [NVIDIA NIM FAQ](https://docs.api.nvidia.com/nim/docs/product) says Developer Program members have free hosted endpoint access for prototyping; the [trial terms](https://assets.ngc.nvidia.com/products/api-catalog/legal/NVIDIA%20API%20Trial%20Terms%20of%20Service.pdf) make that access limited and non-production. At that hosted prototype rate, direct uncached token charges are **$0.00 per request**, **$0.00 per control pair**, and **$0.00 for 8 requests**. This assumes at most 256 output tokens per request; provider-reported usage is unavailable because no request was sent.

No prompt-cache feature or cached-token rate is documented for this endpoint, so there is no supported cached-price scenario. NVIDIA's production NIM pricing is GPU/license based rather than a published per-token rate; a production per-request estimate needs deployment hardware, throughput and utilization and remains pending.

## Reproduce

```bash
.venv/bin/python tools/prepare_long_context_retrieval_controls.py prepare
.venv/bin/python tools/prepare_long_context_retrieval_controls.py verify
```

`prepare` regenerates every document twice in memory and requires identical bytes and hashes before writing artifacts. `verify` reconstructs every document and payload from the pinned configuration, seed and tokenizer, then compares all saved bytes and metadata. Neither command has an inference or network path.
