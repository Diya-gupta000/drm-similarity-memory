# NVIDIA v1.0.1 technical gate continuation

**November 22, 2026 · All three remaining technical gates passed.**

| Gate | HTTP | Input tokens | Output tokens | Finish | Behavioral diagnostic |
| --- | ---: | ---: | ---: | --- | --- |
| 128K studied recognition | 200 | 128,137 | 2 | stop | YES |
| 512K recall | 200 | 512,135 | 51 | stop | 12 of 15 exact items |
| 512K studied recognition | 200 | 512,137 | 2 | stop | YES |

All three requests used the frozen payload and returned the expected model ID, exact input-token parity, compatible usage and response metadata, and no input-truncation signal. The request and response hashes, one start and finish per slot, and the linked validation receipt reconciled. Usage was 1,152,409 input tokens and 55 output tokens. Three attempts ran in frozen order with no retries or account changes. Billing and remaining account quota remain unverified.

The original 128K recall gate remains **FAILED under v1.0.0** and supplies accepted historical technical evidence under v1.0.1. It was not rerun. Together the historical assessment and the three passes cover all four technical paths. The continuation archive under `results/asi_nvidia_12_list_v1/gate_receipts/v1.0.1-authorized-continuation/` retains exact request bytes, raw responses, usage, stop reasons, diagnostics and validation receipts. The continuation receipt SHA-256 is `a46dbb3f804580098664e3fbd2d264ef8ec578911efee21e3c3117bba8fe0075`.

The first four target payloads were prepared offline in manifest order and matched their frozen request and document digests. They total 896,538 planned input tokens and 280 reserved output tokens before any retries. The prepared files and receipt are in the protected directory `results/asi_nvidia_12_list_v1/raw_responses/initial-prefix-prepared/`. Zero target requests were dispatched. The proposed review prefix and target collection require separate authorization. A passed gate demonstrates successful handling of the tested requests and does not establish capacity for the 288-trial run. [Initial batch QC](initial_batch_qc.md) · [Historical assessment](gate_assessment_v1.0.1.md)
