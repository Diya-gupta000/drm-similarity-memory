# Proposed 16-token replication

**Version ASI retrieval control v1.1. Proposed and unsent.** We recommend another 60-call baseline only after separate approval and a successful early technical check. It would test whether a larger output budget reduces the 27 technical exclusions, including the concentrated missing cells. It would also show whether those replies become correct, remain wrong in a well-formed way, or become scorable format violations.

| Output limit | Assessment |
| --- | --- |
| 16 | Smallest option considered. The observed full label-plus-code strings need 12 local tokens, and 16 leaves room for the one extra reported token seen with normal stops. Continued filler copying can still hit this limit. |
| 32 | More room for continued copying or explanation. This archive has no evidence that extra room is needed for the expected answers or the observed label-plus-code form. |
| 64 | Further headroom with no direct support from these data. It raises the output budget and permits more irrelevant continuation. |

## Hold the baseline constant

Change only `max_tokens` from 8 to 16. Keep the exact NVIDIA Build endpoint and Nemotron model, all 30 document bytes and their hashes, two lengths, five positions, three seeds, identities, prompts, and frozen order. Keep temperature zero, top-p one, decoding seed 20261103, streaming off and thinking disabled. Keep the exact-match and retry rules. Apply the original usage-integrity check against the new 16-token cap and keep `finish_reason=length` as a technical exclusion. A completed label plus code remains a format failure, even when the code is correct. Do not trim the label or extract a code from a longer string.

Keep the v1.1 ledger, archive and payload hashes separate. Our offline check derived 60 new experimental hashes and two probe hashes directly from the archived payloads, with a round-trip check showing that reverting the cap recreates the exact original payload. The unchanged messages preserve the original rendered input counts. Before sending, the runner should verify the v1.1 hash for each outbound request, validate the new completion cap and unchanged model/stop checks with synthetic cases, and confirm that the hosted account can accept 512,101 input tokens plus 16 reserved output tokens. Retain response usage details and any exposed reasoning. A reasoning count above zero or exposed reasoning despite the frozen thinking setting should trigger technical review rather than an automatic cap increase. [Proposed payload hashes](proposed_16_token_hashes.csv)

## Probes and early check

Authorize the two separate technical probes for v1.1. Send the original 128K probe with the 16-token cap, then the original 512K probe with the same cap only after the first passes. Require HTTP success, unchanged model, exact input-token agreement of 128,101 and 512,101, no truncation indicator, normal `stop`, valid response format and complete archival. Keep both probes outside experimental scoring.

With preapproved permission to continue, check the first two frozen experimental slots in their original order. They were both capped label-plus-code replies in v1.0 and cover the two lengths. Retain their outcomes as the first two slots of the new 60-call run. If both still reach the cap, pause for review before further dispatch. If one or both complete normally, continue within the approved run budget, even if the text is incorrect. Keep the ordinary integrity and service pause rules. Do not select replacement trials or tune the cap after seeing outputs within this version.

The 60 experimental requests still use 19,206,060 input tokens and reserve at most 960 output tokens before retries. The two technical probes bring the initial totals to 62 calls, 19,846,262 input tokens and 992 reserved output tokens, an increase of 496 output tokens over the original two probes and baseline. No account cost or remaining usage is assumed.

## Analysis

Report cap stops by condition and seed, both exact accuracy denominators and same-slot transitions between the two versions. Compare paired slots with technically completed replies in both versions separately and show omissions. Do not pool the versions. Any observed changes are descriptive because there are three seeds per cell and the hosted serving environment may differ between runs. Fewer stops would support improved measurement coverage. They would not establish a retrieval benefit or explain the earlier DRM false alarms.
