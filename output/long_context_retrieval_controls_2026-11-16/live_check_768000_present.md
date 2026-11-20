# NVIDIA Lightning 768K marker-present live check

Checked 2026-11-16 in `America/Los_Angeles`. Exactly one saved request was sent to NVIDIA's free prototype chat-completions endpoint, with no retry. The request was `requests/768000-present.json`, targeting `nvidia/nemotron-3.5-lightning-30b-a3b` with the existing 256-token output budget.

| Check | Result |
|---|---|
| API acceptance | **PASS** — HTTP 200; finish reason `stop` |
| Retrieval accuracy | **PASS** — expected exact answer `PRESENT`; raw answer `PRESENT` |
| Local estimated input | 900,099 tokens |
| Provider-reported input | 900,099 tokens |
| Input discrepancy | **0 tokens** |
| Possible truncation | **No discrepancy detected** |
| Provider-reported output | 4 tokens |
| Provider-reported total | 900,103 tokens |
| Cached input | 0 tokens |
| Reasoning tokens | 0 tokens |
| Elapsed time | 103.474 seconds |

The model did not echo `ZXQMARKER314159ZXQ`; this is expected because the saved payload instructs it to answer exactly `PRESENT` or `ABSENT`. It returned the exact expected answer for the marker-present document, so retrieval accuracy passes. The endpoint accepted the prototype request and returned no billing field or token charge.

The original report, manifest, documents and request payloads were not modified. The machine-readable response metadata and provider request identifiers are saved in `live_check_768000_present.json`.
