# ASI NVIDIA controlled restart

2026-11-25, America/Los_Angeles

The authorized window spans manifest slots 36–86, with one replacement and up to 50 following trials. The maximum is 51 attempts, with no retries during this window, 8,198,975 planned input tokens and 3,632 reserved output tokens. The collector runs serially with at least five seconds between request starts. Before dispatch it verified the release ledger and all 51 scoped payload hashes, replayed the 35 completed trials, and passed all 16 existing mock tests plus targeted replacement, restart, and stop checks. A subsequent offline reconstruction verified all 4,284 payload hashes.

The available account evidence showed the intended NVIDIA endpoint and a configured inference credential. No account-side evidence of paid usage or enabled overages was found in the available local records. Account-specific terms and actual charges remain unknown. Phoebe accepted that uncertainty for this window and acknowledged that $100 is a proposed budget without a verified hard cap.

The archived original `black-256000-s2-recall.1` remains `dispatched_response_unverified`, with unknown usage. The replacement uses `black-256000-s2-recall.2`, preserves the exact frozen request, and consumes one of the 12 additional-attempt allowances. The controlled archive holds request bytes, a durable start, raw response, transport metadata, and a validation receipt for each completed attempt. The collector compares frozen and independent scores before advancing. An unresolved dispatch blocks restart. The historical journals and scientific release remain unchanged.

## Completed window

All 51 attempts returned HTTP 200 and passed independent archive replay. The window yielded 13 recall and 38 recognition observations. The slot 36 replacement is the sole scored observation for that slot and recalled 10 of 15 studied words. The collector used no retries and observed no HTTP 429, quota, authentication, billing, or response-format warning.

Reported window usage was 8,198,975 input tokens and 483 output tokens. The elapsed time of 622.41 seconds yielded 4.92 attempts per minute and 13,173 input tokens per second. Mean request latency was 10.22 seconds and maximum latency was 86.05 seconds.

The study now has 86 valid observations, with 25 recall and 61 recognition. Cumulative verified usage is 15,371,760 input and 852 output tokens, with the original slot 36 usage still unknown. Collection closed at slot 86, leaving 4,198 undispatched slots. Further collection requires separate authorization.
