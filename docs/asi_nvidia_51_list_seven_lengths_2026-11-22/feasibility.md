# Seven-length cost and quota feasibility

**November 22, 2026 · No new inference**

| Envelope | Attempts | Planned input | Reserved output |
| --- | ---: | ---: | ---: |
| Base, all target slots | 4,284 | 1,087,491,789 | 299,880 |
| Additional independent ceilings for 12 retries | 12 | 9,217,644 | 3,072 |
| Total upper envelope | 4,296 | 1,096,709,433 | 302,952 |
| 768K target condition alone | 612 | 470,098,827 | 42,840 |

Input counts are for the complete locally rendered requests. The pinned tokenizer emits one token per digit in the verified streams. The builder computes invariant wrapper and tag overheads by tokenizing shortened digit runs and verifies full token count and study offsets on a fixed list at all seven lengths and seeds. It also directly tokenizes the largest fully rendered context and largest wire-size request. The maximum combined context is **768,392 tokens**, including a 256-token generation reserve. The largest request body is **768,963 bytes**. These limits are derived from the concrete candidate requests and may be attained by different slots. [Exact budget](budget_by_length.csv) · [Build receipt](build_receipt.json)

The historical 768K archive contains 108 HTTP 200 records with reported usage. Its maximum reported prompt was 768,138 tokens and maximum reported prompt plus reserve was 768,394. NVIDIA lists up to 1M context and a free prototype route for this model. That supports nominal model feasibility. Current account-specific context, request-body cap, RPM, TPM, total quota and billing are unverified for the proposed run. Technical preflight costs are separate from the target budget and depend on the separately approved preflight payloads. [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard) · [NVIDIA hosted route](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [NVIDIA account guidance](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)

The intended route could have zero direct API cost within a verified free allocation. The projected exact account charge is unknown. At input and output rates of P and C dollars per million, the base reserve budget is `1087.491789 × P + 0.299880 × C`, and the retry-inclusive bound is `1096.709433 × P + 0.302952 × C`, subject to the provider’s actual tariff. NVIDIA lists partner prices of $0.07 input and $0.20 output per million, which would give $76.18 base and $76.83 with the independent retry ceilings at those illustrative rates. That is separate from the frozen NVIDIA endpoint and makes no change to the selected provider. [NVIDIA route and partner pricing](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build)

At the protocol’s 2.05-second minimum spacing, the base roster has a start-spacing lower bound of approximately 2 hours 26 minutes. Serial completion latency, retries and account rate limits can add substantially to that time. Confirm the entitlement for the model and endpoint, the envelope above, applicable RPM/TPM and hard quotas, and the permitted spend before approval. Current 768K hosted capacity remains pending verification. [Execution plan](protocol.md)
