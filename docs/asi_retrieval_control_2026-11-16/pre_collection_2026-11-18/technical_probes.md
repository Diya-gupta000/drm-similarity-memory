# Two predetermined technical probes

We will send these requests only after explicit authorization. Both use reserve candidate RC-07, seed block 901, a 50% record position and a present query. Both are separate from the experimental 60. The local builder reproduced both final-review probe hashes.

| Order | Probe ID | Document tokens | Rendered input tokens | Maximum output |
| --- | --- | ---: | ---: | ---: |
| 1 | `tech-128000-p50-s901` | 128,000 | 128,101 | 8 |
| 2 | `tech-512000-p50-s901` | 512,000 | 512,101 | 8 |

Use the NVIDIA model endpoint `https://integrate.api.nvidia.com/v1/chat/completions`, the exact model ID `nvidia/nemotron-3.5-lightning-30b-a3b`, temperature `0.0`, top-p `1.0`, seed `20261103`, `max_tokens=8`, `stream=false`, and `chat_template_kwargs.enable_thinking=false`. Recheck the canonical outbound payload hash immediately before dispatch. We will use the approved account and preserve the parameters sent even when the service does not echo them. The earlier review found a possible discrepancy between the published temperature constraint and the archived use of zero. If the endpoint rejects any frozen setting, pause and record the rejection for review. [Model API reference](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference) · [Offline request receipt](request_receipt.json)

For each probe we will require all of the following.

- Successful HTTP completion with exactly one valid assistant choice, no exposed reasoning or tool calls, and the exact returned model ID.
- No client-side cropping or reported truncation. The request hash must match the complete expected payload, and the server must report exactly 128,101 or 512,101 prompt tokens as applicable. A matching count and lack of a truncation signal are our observable checks. Internal server handling remains unobserved.
- A normal `stop` finish reason and integer completion-token usage within the eight-token limit.
- Nonempty content that, after outer whitespace is trimmed, is exactly `NOT FOUND` or a full match to the six-character uppercase ASCII code pattern. We will save the text and will not use exact-answer correctness as a technical verdict.

Dispatch the 128K probe first. Proceed to 512K only after the first passes. Pause on either failure. Allow one identical retry only for an approved transient failure class, honoring the approved wait and rate cap. Log call ID, attempt number, timestamps, complete payload, hash, HTTP result, request ID, raw response, finish reason, usage, warnings and sanitized metadata. Keep authorization headers and keys out of all artifacts. A future transport must map any documented truncation warning to the technical checker. Record the team's decision before proceeding to experimental requests.

## Offline reproduction

Run with Python 3.12, tokenizers 0.22.2, Jinja2 3.1.6, and the archived tokenizer Git object available. The builder has no networking code. The original replay step materializes the candidate study texts only into scratch storage.

```sh
scratch=$(mktemp -d)
protocol=docs/asi_retrieval_control_2026-11-16
review="$protocol/pre_collection_2026-11-18"
python "$protocol/validate_controls.py" "$scratch/replay" --save-documents
PYTHONDONTWRITEBYTECODE=1 python "$review/prepare_requests.py" "$scratch/probes" \
  --baseline-documents "$scratch/replay/documents"
(cd "$review" && PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_collector)
```
