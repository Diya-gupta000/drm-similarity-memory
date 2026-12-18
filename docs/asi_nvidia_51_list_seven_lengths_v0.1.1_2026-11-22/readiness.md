# v0.1.1 readiness and cost report

**November 22, 2026 · Offline release only**

## Scientific and verification status

Phoebe approved the uniform recognition amendment. v0.1.1 supersedes the preserved v0.1.0 candidate. The same 51 lists, 765 ordered studied entries, 51 lures and 51 approved unrelated foils are used at 16K, 32K, 64K, 128K, 256K, 512K and 768K. All **1,071 document digests** and **1,071 recall payload and rendered prompt digests** match the preceding candidate. All **3,213 recognition payload and rendered prompt digests** changed as intended. The parent decoding, scoring and retry rules remain fixed.

The final lexical review checked 867 entries against four instruction channels, for **3,468 comparisons**. Case-folded exact matching covered capitalization variants. The morphology check used WordNet regular and irregular inflections and direct derivational links. It found no confirmed exact or morphological cue. The six generated `bed` / `be` or `is` flags were rejected after contextual review. Literal instruction labels were scanned. The inserted study content and recognition probe values were checked separately. Every recognition probe is the frozen item-8, lure or foil word in the single intended field.

The independent validator reconstructed and fully tokenized each document, verified the 15 positions and exact seeding-derived document bytes, and rebuilt all 4,284 transmitted and rendered hashes. The token counts combine the directly verified document counts with measured pinned-template overhead. The builder additionally measured the full rendered prompt for the maximum-context and maximum-body cases. The inherited scorer and archive tests passed. Candidate tests passed the complete planned roster, invalid/missing/capped/technical cases, duplicate rejection, seven-length plot, bootstrap software checks and notebook code validation. Test results used invented replies. The existing serial collector was also exercised with the two exact 768K envelope payloads using an injected transport. It recorded a mock 429, honored its retry delay, and restarted without duplicate dispatch. This is a focused offline check of collector behavior and does not exercise the full candidate archive projection or hosted service.

The completed Phase 3 archive remains separate. Exact reuse is **0 of 288**, based on the archived request hashes and the new uniform wrappers. No target outcomes are pooled.

[Machine lexical review](lexical_audit.json) · [Independent verification](independent_verification.json) · [Reuse audit](phase3_reuse_audit.csv)

## Exact target budget

| Envelope | Attempts | Input tokens | Output reserve |
| --- | ---: | ---: | ---: |
| Base | 4,284 | 1,087,498,215 | 299,880 |
| 12 additional retry ceilings | 12 | 9,217,668 | 3,072 |
| Upper envelope | 4,296 | 1,096,715,883 | 302,952 |
| Base 768K condition alone | 612 | 470,099,745 | 42,840 |

The maximum input plus output reserve is **768,392 tokens**. Maximum canonical JSON body size is **768,966 bytes**. These maxima can occur on different requests. A separate approved technical preflight would use a separate budget. [Exact budget receipt](budget_receipt.json) · [By length](budget_by_length.csv)

At NVIDIA’s published partner example of $0.07 per million input tokens and $0.20 per million output tokens, the target base estimate is **$76.18** and the retry-inclusive reserve estimate is **$76.83**. The rates are illustrative partner rates. The NVIDIA account’s entitlement, paid overage behavior and actual tariff remain unverified. The provider’s nominal minimum request-start spacing is not established by the project. With the project's frozen minimum of 2.05 seconds and serial calls, the start-spacing lower bound is about **2 hours 26 minutes**, subject to model latency and any slower applicable account limit. [NVIDIA model and rates](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build)

## Storage and hosted readiness

Exact request bytes total **1,090,956,747** base or **1,100,184,312** with retry copies. The cap of 2 MiB plus one byte per raw reply yields an upper request-plus-response footprint of approximately **9.42 GiB** before journal and analysis overhead. Budget **12 GiB** for a protected archive, a working payload copy, and analysis output. The workspace volume reported **33.9 GiB available** at the planning check. Recheck the actual destination at dispatch.

NVIDIA lists nominal context up to 1M and a free prototype route for the model. The prior 768K archive is evidence of historical feasibility. Current support for the exact amended envelope, request-body limits, account rate limits, periodic and hard quota, and current billing have not been established. No authenticated account evidence or new hosted response was available. [Model availability](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [Account guidance](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)

**Offline protocol and manifests are ready for review. Live dispatch is pending.** Qualify the adapted 4,284-slot collector and terminal archive projection, confirm any new primary/contrast rules, verify the current hosted envelope and account terms, and obtain separate live authorization. No inference, paid smoke tests or account changes occurred.
