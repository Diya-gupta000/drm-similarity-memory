# Draft gate acceptance amendment v1.0.1

**Proposed November 22, 2026 · Unapproved · Inactive**

Applies only to technical release of ASI NVIDIA Phase 3. Parent protocol `asi-nvidia-drm-v1.0.0`, ledger SHA-256 `ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531`. Gate roster SHA-256 `b0a11cde3d371dd8aa23ae01e8d030fd3d16ef36a515455032474bcb0f4d79cf`. This proposal follows the first failed gate and predates target collection. It changes only the proposed acceptance rule. The model, requests, lengths, prompts, decoding, original scientific scoring, target manifest and analysis plan are unchanged.

| Category | v1.0.0 | Proposed v1.0.1 gate policy |
| --- | --- | --- |
| Technical evidence | HTTP 200, correct model, exact full prompt-token parity, normal stop, and intact archive | Verify canonical request, document and rendered prompt hashes. Require HTTP 200, correct model, exact full prompt-token parity, valid output-token accounting within cap, compatible response schema with text, recognized `stop` or `length` finish, no input-truncation signal, and an intact raw archive and receipt. |
| Behavioral evidence | Exact ordered recall and valid studied YES required to release collection | Report recall counts, omissions, unmatched entries, exact order, studied YES/NO, malformed format and output-cap stops as diagnostics. An output-cap stop is distinct from an input-truncation signal. Behavioral accuracy, lexical format and a compatible output-cap stop do not determine technical acceptance. |
| First gate | Failed exact recall, archived under original rule | Preserve FAILED. If approved, cite its existing receipt as historical evidence for **transport at 128K recall**. Record any technical assessment under the amendment separately. Never change its original verdict or dispatch the failed slot again under this proposal. |
| Remaining gates and release | All four original gates must pass | After documented amendment approval and separate live authorization, use the three undispatched slots in original order, in a linked protected archive. Allow at most one attempt per slot. Stop on the first technical failure. Release target collection only after every required technical path has evidence and separate target authorization is recorded. |

Before activation, document team adoption of the exact amendment, applicable mentor review, account permission and separate authorization for the remaining live gates. Qualify the revised acceptance logic offline on the original archived reply and simulated technical failures. Number and archive the amendment and technical decision separately. The existing runner still implements v1.0.0. This draft does not authorize live requests.
