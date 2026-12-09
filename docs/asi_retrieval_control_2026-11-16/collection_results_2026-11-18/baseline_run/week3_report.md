# ASI Week 3 retrieval-control results

We tested one-record literal lookup and absent-label rejection using our frozen Nemotron 3.5 Lightning baseline. Two lengths, five positions, three seed blocks and two query types define the 60 planned trials. We ran the probes first and kept their responses outside the experimental analysis.

## Technical probes

| Probe | Server input tokens | Frozen technical gate |
| --- | ---: | --- |
| tech-128000-p50-s901 | 128101 | Passed |
| tech-512000-p50-s901 | 512101 | Passed |

## Experimental outcomes

All 60 planned slots returned HTTP 200 and were archived. Thirty-three replies met the frozen technical scoring criteria. Twenty-seven reached the eight-token output limit and were excluded from accuracy among technically completed replies. We scored the saved responses with the frozen rules. Empty or malformed replies from otherwise valid calls count as incorrect. Technical failures and missing slots appear separately.

| Outcome | Present label | Absent label |
| --- | ---: | ---: |
| Technically completed | 21 | 12 |
| Correct | 11 | 5 |
| Wrong code | 10 | 0 |
| Invalid format | 0 | 0 |
| Empty | 0 | 0 |
| Technical failure | 9 | 18 |
| Unresolved delivery | 0 | 0 |
| Missing | 0 | 0 |
| Exact accuracy | 11/21 | 5/12 |
| Exact success over planned slots | 11/30 | 5/30 |
| Misses or false alarms among valid replies | 0/21 misses | 7/12 false alarms |

### Present-label exact-code accuracy

| Document length | 10% | 30% | 50% | 70% | 90% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128K | 0/1 | 0/3 | 0/2 | 1/3 | 1/2 |
| 512K | Unavailable | 3/3 | 2/2 | 2/2 | 2/3 |

### Absent-label NOT FOUND accuracy

| Document length | 10% | 30% | 50% | 70% | 90% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128K | 1/2 | Unavailable | Unavailable | Unavailable | Unavailable |
| 512K | 1/3 | 1/2 | 0/1 | 1/2 | 1/2 |

## Technical exclusions and archive audit

All baseline request hashes and the first-dispatch order matched the frozen matrix. All 60 successful HTTP responses returned the exact model and server input-token counts. One 512K absent-label request at 50% timed out on its first attempt and returned HTTP 200 on its one permitted retry. There were no terminal infrastructure failures. Across both probes and the baseline there were 63 attempts, 62 of which returned HTTP 200.

Of the 27 output-limit stops, 9 were present-label calls and 18 were absent-label calls. At 128K, output limits excluded 4 of 15 present calls and 13 of 15 absent calls. At 512K they excluded 5 of 15 of each query type. None of the 27 capped responses matched the expected answer even after trimming, and the frozen scoring rule excluded them based on the stop reason. No otherwise valid replies were empty or malformed.

## Position and length

The comparison uses each seed as a block. We show the two edges separately and use their mean minus the midpoint as the descriptive contrast.

| Length | Complete seed blocks | Mean edge accuracy minus midpoint |
| --- | ---: | ---: |
| 128K | 1/3 | +0.0 percentage points |
| 512K | 0/3 | Unavailable |

| Length | 10% | 50% | 90% | Descriptive comparison |
| --- | ---: | ---: | ---: | --- |
| 128K | 0/1 | 0/2 | 1/2 | Incomplete cells. See paired contrasts |
| 512K | Unavailable | 2/2 | 2/3 | At least one cell has no valid response |

| Seed | Present exact success | Absent exact rejection |
| --- | ---: | ---: |
| 1 | 6/8 | 0/6 |
| 2 | 2/7 | 4/5 |
| 3 | 3/6 | 1/1 |

Each length and position uses three seed blocks. We interpret any pattern descriptively. Changing the record position also changes the distance to the final question. Our literal code lookup differs from recognizing an absent related word in the earlier DRM task, so these results cannot identify what caused those false alarms.

Of technically completed present-label calls, 2/11 were correct at 128K and 9/10 at 512K. Measured against all 15 planned present calls per length, exact success was 2/15 and 9/15, respectively. For absent labels, exact rejection was 1/2 at 128K and 4/10 at 512K, and false alarms were 1/2 and 6/10. Of seven false alarms, three copied the visible distractor code. None of the technically completed present replies said `NOT FOUND`. Ten returned a wrong code.

We found no clear lost-in-the-middle pattern in exact-code retrieval. Only one 128K seed had technically completed results at both edges and the midpoint, and its edge–middle contrast was zero. No 512K seed supported that contrast because all three 10% present-label calls hit the output cap. Uneven exclusions and three planned seeds per cell limit the length and position comparisons. Blank cells in the graph have no technically completed replies.

## What this means for DRM

Our results show that literal lookup and absent-label rejection can fail even in a document with one record and digit filler. This makes a general retrieval or response-format limitation relevant when interpreting our earlier recognition results. The high and uneven rate of output-limit stops also means we cannot estimate how the capped replies would have ended. The DRM task asked about familiar words and used a different response format. This experiment does not distinguish semantic confusion, response bias, and other possible explanations for the earlier critical-lure false alarms.

## Completion status

We completed the planned collection, the raw-response audit, scoring, the position figure, and interpretation. The earlier Week 3 completion criterion of 60 technically valid replies remains unmet because 27 slots were output-limited. We report those exclusions explicitly and will retain the frozen settings for this run.

## Reproduction

We used the existing read-only archive analyzer and the frozen scoring rules. The trial-level CSV retains seed, position, length and condition. The summary includes both sets of paired contrasts. The owner-only SQLite archive retains the exact requests and the raw responses at `.week13-derived/asi-retrieval-control-2026-11-18/collection.sqlite3` within the repository workspace. The analyzer command in the parent collection README reproduces the tables and figure from that archive. We used AI assistance for software and reporting, and the reported outcomes come from the archived NVIDIA responses.

[Trial-level scores](scored_trials.csv) · [Position data](position_accuracy.csv) · [Attempt index](raw_response_index.csv) · [Full summary](summary.json)

![Accuracy by position and query type](retrieval_by_position.png)
