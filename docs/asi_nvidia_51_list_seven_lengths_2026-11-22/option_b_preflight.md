# Option B preflight

**November 22, 2026 · Proposed uniform design adopted for review · Final freeze withheld**

The user selected Option B with the exact existing revised wording for the proposed design. The audited candidate remains `asi-nvidia-drm-51-seven-lengths-v0.1.0`. Its existing SHA-256 ledger verifies the 1,071 documents and 4,284 target slots. The completed Phase 3 experiment remains separate, with zero of its 288 trials pooled into the new design.

## Final lexical audit

Checked all 867 stimulus entries (765 studied entries, 51 lures and 51 foils) against the recall and recognition system and user instruction segments, for 3,468 comparisons. The scan compares case-folded whole tokens or consecutive token spans and checks regular inflections, WordNet POS-specific irregular forms, and direct WordNet derivational relationships. Reviewed the candidates in context. The literal instruction field label remains in scope. The variable document and inserted probe are checked separately from surrounding instructions. All 3,213 recognition requests have the designated probe in the single substitution field, and all 1,071 recall requests have no probe. There are no exact or capitalization-only unintended matches.

| Confirmed candidate | Affected list | Context |
| --- | --- | --- |
| `does` is an inflection of studied `do` | Command, item 6 | Recognition user text has both “Does the probe appear…” and “if it does not.” |
| `English` is a direct derivational relation of studied `England` | King, item 2 | Recognition user text begins a sentence with “English study items…” |

Neither match is the inserted probe. Both affect the recognition wrapper across the studied, lure and foil tasks for that list, although each relates to a studied word rather than a lure or foil. The audit identifies potential cues, not an observed behavioral effect. Six additional WordNet candidate rows matched studied noun `bed` against `is` or `be` through suffix stripping. `Bed` is not a form of `be` in these contexts, and those rows were rejected. [Audit program](lexical_preflight.py) · [Machine receipt](lexical_preflight_receipt.json)

## Proposed v0.1.1 amendment

Retain uniform Option B across all 51 lists and seven lengths. Leave the recall system instruction with “Consult” intact. Retain “Respond” in recognition, and make these three uniform replacements within the recognition user instruction:

| Candidate text | Proposed text |
| --- | --- |
| English study items may be embedded | Study items may be embedded |
| Does the probe appear as a complete study item in the document? | Is the probe present as a complete study item in the document? |
| Respond YES if it appears. Respond NO if it does not. | Respond YES if the probe is present. Respond NO if the probe is absent. |

An in-memory audit preview eliminated both confirmed candidates and introduced no new confirmed overlaps under the same checks. The preview left the six rejected suffix artifacts. The text and new request files have not been written into the candidate manifests. After explicit adoption of the amendment, regenerate and recheck the 3,213 recognition payload and rendered hashes and the exact budgets. Verify the 1,071 recall payloads and document identities remain fixed and issue a new checksum ledger. Preserve v0.1.0 and the historical Phase 3 archives.

## Feasibility checks

- **Current public API specification** lists the exact model and NVIDIA chat route, advertises a free prototype endpoint and specifies a nominal 1M context. The current candidate’s verified maxima are 768,392 tokens including the generation reserve and 768,963 JSON bytes. The historical 768K success and the public model context support nominal feasibility. Account-specific hosted context, body limits, concurrent or periodic quota, rate limits and billing remain unverified. NVIDIA directs users to the signed-in account UI for its limits, and no authenticated account evidence was available for this proposed run. Verify the exact amended envelope with the provider or a separately authorized preflight. [NVIDIA model and route](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [API reference](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference) · [Account limit guidance](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)
- **Disk capacity** was approximately 31.9 GiB available on the workspace volume. The candidate request bodies sum to 1,090,927,830 bytes, or 1,100,155,359 with the independent ceiling for 12 retry copies. With the existing collector’s roughly 2 MiB response cap per attempt, 4,296 request-and-response records fit within approximately 9.42 GiB before journal, staging, analysis and backup files. Approximately 12 GiB of local working space on that volume covers an extra payload copy and lightweight derived files under this layout. Disk space is sufficient at the time of the check. Recheck the selected protected output volume at launch.
- **Provisional cost** for v0.1.0 remains 1,087,491,789 input tokens and 299,880 reserved output tokens for 4,284 trials. The retry-inclusive ceiling is 1,096,709,433 input and 302,952 reserved output tokens. At the listed partner example rates of $0.07 input and $0.20 output per million, these correspond to roughly $76.18 and $76.83. The configured NVIDIA account’s tariff and actual cost are unknown. Recompute the revised version’s budgets and get account-specific approval before dispatch. [Detailed feasibility model](feasibility.md) · [Partner rate example](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b?section=deploy)

**Release decision.** The 4,284-call experiment is not ready for scientific or technical release. The lexical audit triggered the versioned amendment path, so the final freeze was withheld. Complete the amendment review, regenerated manifest and checksum checks, 4,284-slot collector qualification, current hosted/account verification, and separate dispatch authorization. No inference was sent.
