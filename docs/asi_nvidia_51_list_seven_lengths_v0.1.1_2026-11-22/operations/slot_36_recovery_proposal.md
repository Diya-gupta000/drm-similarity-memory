# Slot 36 recovery proposal

2026-11-23, America/Los_Angeles. **Proposed. Team approval and live dispatch authorization are pending.**

| Field | Evidence |
|---|---|
| Frozen trial | Slot 36, `black-256000-s2-recall` |
| Original API attempt | `black-256000-s2-recall.1`, classified in this record as `dispatched_response_unverified` |
| Frozen request SHA-256 | `1bde5c96d93acd50927391d558ade6bc7fe0d494946fff4476fbbd558fd5b28a` |
| Local dispatch checkpoint | 2026-11-23 11:55:09.676181 PST, Unix `1795463709.676181` |
| Original journal SHA-256 | `60a0adeaa08949875ba38b021a0353b7c2c5bc6e62725374cbb4f767d3abc0a7` |
| Missing record | The runner reached HTTP 200 recall classification and raised `KeyError: 'studied'` before saving the body or finish event. The matching request and pre-dispatch journal entry survived. |
| Provider response identifier | No response identifier, raw response, finish event, or provider usage for this attempt was found in the local run records. |
| Possible usage and charges | The request may have been processed and billed. The frozen 256,136 planned input tokens and 256 reserved output tokens represent the request envelope. Actual provider usage and charges are unknown. |

The local request bytes match slot 36 in the frozen manifest. The launch traceback identifies recall classification as the failure point. The earlier protected reconciliation checkpoint binds the archived eight-response suffix prefix and the slot 36 start to the original journal digest. The inspected NVIDIA hosted documentation describes submitting a new chat completion via POST. No documented method to retrieve this prior hosted Nemotron completion was found. [Model API reference](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference) · [Hosted NIM LLM API](https://docs.api.nvidia.com/nim/reference/llm-apis)

## Restart plan

1. Preserve the original journal, request, two completed archives and existing validation receipts byte-for-byte. If NVIDIA can provide the original reply, require trustworthy linkage to this dispatch and its usage and stop metadata. Save the original-derived evidence and technical validation in a linked reconciliation ledger, with provenance. Check that exactly one technically valid receipt exists for slot 36 before resuming.
2. If the original remains unavailable, request documented team approval and explicit authorization for exactly one replacement attempt. Use `black-256000-s2-recall.2` as the separate API-attempt ID, with reason `authorized_replacement_for_dispatched_response_unverified`. Link it to the same frozen trial ID and payload digest. Verify the exact original request bytes before dispatch, retain the original attempt and its unknown usage, and charge the replacement against one of the 12 authorized extra attempts so at most 11 remain for subsequent retries. The replacement has no further retry allowance.
3. Store the replacement in its own response and validation records. A technically valid replacement contributes one slot 36 observation using the frozen scorer and carries replacement provenance. Behavioral errors are scored as observed. A technically invalid or unarchived replacement stops collection for review. If the original surfaces later, retain both attempts and flag the duplication for team review. Use one observation in the primary dataset and record any alternate sensitivity analysis separately.
4. Before live execution, qualify the selected reconciliation path with mocked archival, retry-budget, and restart tests. The current runner intentionally blocks the unmatched original start. A reconciled checkpoint must preserve both attempt IDs, account for the replacement budget if used, and verify that slot 37, `wish-512000-s3-studied_word`, is the first genuinely undispatched slot. Resume that slot only after validating the slot 36 disposition.

Current inventory is **35 completed valid trials** (12 recall and 23 recognition), **one dispatched response unverified**, **zero replacement attempts**, and **4,248 undispatched trials**. Verified provider usage is **7,172,785 input and 369 output tokens** across the 35 archived replies. Slot 36 possible usage is additional and unknown.

The suffix wrapper now checks recall and recognition metadata before sending. It durably saves the received bytes and accompanying HTTP metadata under the attempt identity before scoring, then writes the normal response archive and finish record before advancing. A dispatch without a paired finish still requires reconciliation. Five suffix mock tests cover both tasks, incomplete metadata, transport and storage interruption, a classification failure after receipt, and duplicate-free restart. No live inference was run during this review.
