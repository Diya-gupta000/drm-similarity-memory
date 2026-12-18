# First technical gate investigation

**November 22, 2026 · Frozen verdict FAILED.**

The protocol intentionally required exact ordered recall before releasing target collection. It also required a valid YES on the studied recognition probe. The design described these as four synthetic **technical gates** outside the 288 experimental slots. The analysis plan lists exact ordered recall among target diagnostics. The records establish that the accuracy threshold was deliberate. They do not establish that flawless synthetic recall is necessary for scientific validity. [Frozen protocol](../asi_nvidia_12_list_protocol_v1_2026-11-19/proposed_nvidia_protocol.md) · [Frozen analysis plan](../asi_nvidia_12_list_protocol_v1_2026-11-19/analysis_plan.md)

| Check | Offline audit finding |
| --- | --- |
| Request and document | Archived bytes equal the frozen canonical JSON and roster digest. Reconstructed from the original system and user wrappers, the identical 128,000-token study document and the frozen model and decoding settings. |
| Decoding | The request specified temperature 0, top-p 1, seed 20261103, cap 256, thinking disabled, and nonstreaming. The request confirms what was sent. Server-side implementation and sampling internals are not observable. |
| Server response | HTTP 200, expected model ID, normal `stop`, text in the expected response field, no archived truncation indicators, and 4.82 seconds elapsed. |
| Usage | Re-rendered with the pinned tokenizer and template. Offline input 128,135 matched the server, roster and receipt. Server reported 50 output, 128,185 total and zero reasoning tokens. This reconciles token accounting; actual billing remains unverified. |
| Parsing | Twelve distinct comma-separated entries. Eleven exact study items were preserved in relative order. Study positions 9, 10, 13 and 14 were missing, and `kemorat` was an unmatched entry resembling position 9’s `kelmorat`. The resemblance is descriptive. |
| Archival | One start and one matching finish, both attempt 1, with request ID captured. Request and raw response digests matched the roster and receipt as applicable. The original receipt still says `failed_exact_recall`. Three gate slots were undispatched and the target archive remains empty. |

This was a failure of the prespecified retrieval criterion despite a compatible request and response. The audit did not identify an error in sending, parsing or archiving. Exact retrieval is a defensible gate when a study explicitly conditions on perfect performance on a specified positive control. For this project, using that threshold as a technical gate can select configurations, serving snapshots or future replacements for the very abilities under study. The studied-probe YES rule similarly selects for positive-control hit behavior. This does not show that the frozen target effect is biased or that a specific bias direction exists. No target trials were dispatched. It shows that exclusion or repeated model selection using these outcomes could restrict what the eventual experiment measures.

The team should decide whether flawless long-context retrieval on this invented list is an intended eligibility condition. Keeping it means v1.0.0 remains blocked. If the aim is to measure retrieval behavior for the already selected model, freeze a separately approved technical-only release rule before any further dispatch. The proposed amendment retains the historical failure and prevents a rerun of the failed slot under the proposal. [Draft amendment](gate_acceptance_amendment_v1.0.1-draft.md)
