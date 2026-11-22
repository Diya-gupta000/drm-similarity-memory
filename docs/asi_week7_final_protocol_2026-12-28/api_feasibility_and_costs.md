# NVIDIA API feasibility and cost

The frozen route is `https://integrate.api.nvidia.com/v1/chat/completions` for `nvidia/nemotron-3.5-lightning-30b-a3b`. The archive contains successful 128K, 512K and 768K document conditions. The public model card specifies up to one million context tokens. Hosted quota, exact token parity for the updated wrappers and present serving behavior still require confirmation. A nonempty credential entry is present in an ignored local configuration file. Current account entitlement and billing were not verified. The November 18 control log records earlier reported free-service access for that work. [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard) · [NVIDIA hosted service FAQ](https://docs.api.nvidia.com/nim/docs/product) · [Historical inventory](../asi_order_filler_hypotheses_2026-11-19/archive_inventory.csv)

| Stage | Attempts | Rendered input | Tokens for ideal answers including stop | Reserved output cap |
| --- | ---: | ---: | ---: | ---: |
| Frozen target roster | 288 | 92,198,700 | 2,796 | 20,160 |
| Proposed invented-only gates | 4 | 1,280,544 | 134 | 528 |
| Base total | 292 | 93,479,244 | 2,930 | 20,688 |
| Up to 12 target retries, independent upper bounds | ≤12 | ≤6,145,626 | ≤426 | ≤3,072 |
| Total upper budget | ≤304 | ≤99,624,870 | ≤3,356 | ≤23,760 |

The retry columns are separately calculated by summing the largest 12 eligible distinct slot budgets for each column. They need not occur on the same set of requests. Ideal answer tokens are an offline template count. Actual service usage and billed output can differ. The largest target request including the output cap is 512,391 tokens. The four gates allow one attempt each. [Trial ledger](../asi_nvidia_12_list_protocol_v1_2026-11-19/trial_manifest.csv) · [Gate roster](gate_roster.json)

The frozen runner starts serial attempts at least 2.05 seconds apart, at most about 29.3 starts per minute, with actual throughput limited by response latency and retry waits. That interval is a protocol setting. NVIDIA directs developers to the account view for applicable rate limits. At this volume, verify model-specific request and token quotas, context and request-size limits, concurrency, credentials and owner permission. Confirm whether the development tier covers the combined budget and whether paid overage is possible. [NVIDIA rate-limit FAQ](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)

NVIDIA advertises a no-cost hosted prototype experience, subject to access and allocations. If the owner confirms the free allocation covers the experiment and disables paid overage, direct API cost is $0. No account-specific price or exact-route paid tariff was verified. With authenticated rates of P dollars per million input tokens and C per million output tokens, the base cap budget costs up to 93.479244 × P + 0.020688 × C, or up to 99.624870 × P + 0.023760 × C including retries, subject to the actual tariff and billing rules. [NVIDIA prototype FAQ](https://docs.api.nvidia.com/nim/docs/product)
