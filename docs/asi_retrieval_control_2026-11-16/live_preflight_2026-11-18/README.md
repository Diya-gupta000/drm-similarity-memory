# NVIDIA live preflight

**November 18, 2026 · Blocked on account verification.** We recorded Phoebe's report of team approval earlier. We have now tested the live-capable collector offline. We have sent no inference requests. The 128K and 512K probes are unattempted and none of the 60 experimental calls has completed.

## What we verified

- Our local NVIDIA credential passed the format check. The ignored local configuration is owner-only. Hosted authentication remains untested.
- The original 18 simulated scoring tests and 12 added transport and archival tests passed. The tests use fake service replies, including rate limits, invalid token counts, explicit truncation, interruption, duplicate responses and budget exhaustion.
- We rechecked all 30 document hashes, all 60 baseline payload hashes and both probe hashes through the existing builder. The two probe bodies are 128,613 and 512,613 bytes. The largest serialized request is 512,613 bytes. The expected rendered input counts remain 128,101 and 512,101, with an eight-token output reserve in each case. The 62 initial calls require 19,846,262 input tokens and 496 reserved output tokens. The maximum with one retry for every slot would be 124 requests, 39,692,524 input tokens and 992 reserved output tokens.
- The transport uses HTTPS with certificate verification and the original endpoint and request bytes. It runs one request at a time, honors an account-reviewed dispatch interval and deadline, and uses the existing scorer and retry categories. It waits for `Retry-After` on an eligible retry. It checks the exact returned model, token counts and observable truncation signals. Probe format is a technical check and exact-answer correctness does not determine a probe pass.

## What NVIDIA documents and what we still need

The model card advertises up to 1M context tokens. Both planned sizes are below that model specification. The hosted API reference identifies the frozen model and endpoint. It lists zero as an exclusive minimum for temperature, so acceptance of our unchanged temperature-zero request remains a probe check. The model specification does not establish this account's hosted request-body limit, usable context, or remaining usage. [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard) · [NVIDIA model API reference](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference)

NVIDIA support says trial usage on Build uses per-model rate limits in place of a credit balance and directs users to the signed-in account menu for the applicable rate. Its troubleshooting documentation confirms that the hosted service can return HTTP 429 or 503. We could open the account portal but it showed a login prompt. We could not verify this account's model-specific rate, usage allowance, request size or pricing. No test requests were sent to discover those limits. [NVIDIA support on trial limits](https://forums.developer.nvidia.com/t/request-more-4-000-credits-option-on-build-nvidia-com/344567) · [NVIDIA hosted endpoint guidance](https://docs.nvidia.com/aiq-blueprint/2.2.0/resources/troubleshooting.html)

## Resume when the account limits are confirmed

Use the signed-in NVIDIA Build account menu or confirmation from NVIDIA for the account that owns the configured key. Record the applicable request rate, any windowed or overall request/token limits, capacity for the two exact context and body sizes above, and applicable cost or trial terms. Confirm allowance for at least the 62 initial calls. Allowances can be higher if retries are covered. Keep credentials out of the account evidence.

The runner reads a private account-limits JSON object with these fields.

| Field | Meaning |
| --- | --- |
| `account_evidence`, `reviewed_by` | Reference to current account evidence and who reviewed it. |
| `max_request_bytes`, `max_context_tokens` | Confirmed hosted limits of at least 512,613 bytes and 512,109 tokens including output reserve. |
| `authorized_requests`, `authorized_input_tokens`, `authorized_output_tokens` | Total budget for this run, including any approved retry allowance. These are enforced against all recorded dispatches, including timeouts. |
| `minimum_start_interval_seconds`, `timeout_seconds` | Settings compatible with the account's request and token windows, and the expected timing for long requests. |

Use the original validator to regenerate the document texts into scratch storage. From the repository root, with Python 3.12 and the original validator dependencies, run the collector only after completing the account check.

```sh
python docs/asi_retrieval_control_2026-11-16/live_preflight_2026-11-18/live_collector.py \
  "$REPLAY_DIR/documents" "$PRIVATE_ARCHIVE_DIR" "$ACCOUNT_LIMITS_JSON" --include-baseline
```

The collector writes `collection.sqlite3` to the supplied owner-only directory outside the repository. It checkpoints each dispatch before sending and stores the exact request body, response bytes, timestamps, status, safe headers and disposition. Credential echoes are redacted and flagged. A writer lock prevents simultaneous use of the same archive. Use the same archive on resumption. Completed slots are skipped, and an unresolved in-flight dispatch stops for reconciliation with provider records rather than being sent again. Duplicate completions are quarantined. An unsuccessful 128K probe stops the sequence. An unsuccessful 512K probe stops collection. The frozen baseline is reached only if both probes pass and the run stays within the recorded budget.

We have no experimental archive or outcome figures because no calls were made. Week 3 analysis still needs saved experimental replies. This package was prepared with AI assistance. Its validation results come from offline software checks.

[Collector](live_collector.py) · [Transport tests](test_live_collector.py) · [Test output](test_results.txt) · [Offline receipt](offline_receipt.json) · [Reported approval](../approval_record_2026-11-18.md)
