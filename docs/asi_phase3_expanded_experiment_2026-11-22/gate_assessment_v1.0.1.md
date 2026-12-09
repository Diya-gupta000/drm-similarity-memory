# v1.0.1 offline technical assessment

**November 22, 2026 · Archived 128K recall technical evidence accepted under v1.0.1.**

The original v1.0.0 gate remains **FAILED**, with 11 of 15 exact items. The separate v1.0.1 assessment passes the request, model, input-token parity, response and archive checks. The replay verified all three frozen input digests, HTTP 200, the expected model, 128,135 prompt tokens, 50 completion tokens, 128,185 total tokens, a normal stop and no archived input-truncation signal. It matched the original attempt and verified the response, journal and receipt hashes. The frozen scorer retained the original behavioral diagnostics. [Machine receipt](gate_assessment_v1.0.1.json) · [Original technical gate report](technical_gate_report.md)

The original failed slot is closed. The remaining frozen payloads, documents and rendered prompts were verified offline in this order.

| Gate | Input tokens | Output cap |
| --- | ---: | ---: |
| 128K studied recognition | 128,137 | 8 |
| 512K recall | 512,135 | 256 |
| 512K studied recognition | 512,137 | 8 |
| Total | 1,152,409 | 272 |

At most one attempt per slot, in the frozen order, and stop on the first technical failure. The offline assessor rejected nine simulated technical failures and treated a compatible output-cap finish as a diagnostic. The amended collector passed a mock continuation covering all three exact payloads in order, an early token-parity failure, an interrupted attempt and restart without duplicate dispatch. It writes to a separate protected archive and requires explicit v1.0.1 authorization for the three remaining gates before sending. Record amendment-specific account permission and explicit live authorization for these three gates. The prior waiver and live permission concern the original attempt. The 288 target trials still require a separate release decision after the technical gates.

[Offline assessment code](prepare_gates_v1_0_1.py) · [Qualified continuation runner](continue_gates_v1_0_1.py) · [Adoption record](gate_acceptance_adoption_v1.0.1.md)
