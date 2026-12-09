# Technical gates

November 22, 2026 · Release `asi-nvidia-drm-v1.0.0`.

| Frozen gate slot | Observed status |
| --- | --- |
| 128K recall | Failed exact ordered recall after a normal completion |
| 128K studied recognition | Undispatched after the first gate failed |
| 512K recall | Undispatched after the first gate failed |
| 512K studied recognition | Undispatched after the first gate failed |

The first request returned HTTP 200, the frozen model ID, exactly 128,135 prompt tokens, 50 completion tokens, zero reported reasoning tokens and a normal `stop`. Elapsed time was 4.82 seconds. The frozen recall scorer classified the reply as valid format but identified only 11 of 15 expected invented items and one unmatched word, so the exact ordered gate failed. An independent replay verified the request and response digests and reproduced this score.

The authorization record, request bytes, raw response, journal and validation receipt are preserved in the ignored run directory. The other three slots were left undispatched. There were no retries and no target calls. Account quota and billing terms remained unverified, and the observed response does not establish billing or capacity for the remaining gates.

Gate outcome 0 passed, 1 failed, 3 undispatched. Target collection remains blocked. [Frozen roster](../asi_week7_final_protocol_2026-12-28/gate_roster.json)
