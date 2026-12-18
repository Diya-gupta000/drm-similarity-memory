# ASI 16-token replication results

**We completed the approved v1.1 run.** Both revised probes passed with HTTP 200, the exact model ID, normal stops, and exact server input counts of 128,101 and 512,101. Each used seven completion tokens. All 60 baseline slots returned HTTP 200 on their first attempt and were archived. The frozen scorer qualified 58 replies and excluded two output-limit stops. There were no transport retries or missing trials.

We verified all 62 requests against the new hash ledger, then recovered each original hash by reverting only `max_tokens` to 8. Each response had the exact expected model and server input-token count. The original archive checksum remained unchanged. We used AI assistance for software and reporting. Our observations come from the archived NVIDIA responses.

## The extra tokens improved scoring coverage without improving exact success

Accuracy and error rates below use the technically completed condition as the denominator, except where the row says all planned.

| Measure | Original 8 tokens | Replication 16 tokens |
| --- | ---: | ---: |
| Output-limit stops | 27/60 (45.0%) | 2/60 (3.3%) |
| Technically completed | 33/60 | 58/60 |
| Present exact-code accuracy | 11/21 (52.4%) | 11/29 (37.9%) |
| Absent exact rejection | 5/12 (41.7%) | 5/29 (17.2%) |
| Present wrong-code rate | 10/21 (47.6%) | 10/29 (34.5%) |
| Absent false-alarm rate | 7/12 (58.3%) | 7/29 (24.1%) |
| Present `NOT FOUND` misses | 0/21 | 0/29 |
| Invalid formats after normal stops | 0/33 | 25/58 (43.1%) |
| Exact success, all planned | 16/60 (26.7%) | 16/60 (26.7%) |

We scored **23 of the 25** invalid-format replies as complete copies of the visible label plus code. The other two added prose to a six-character string. One of those included the correct code, but the frozen scoring rule requires the code alone. Both residual cap stops printed 16 filler digits, and the server reported zero reasoning tokens for all 60 replies. One of seven well-formed absent false alarms copied the visible code, compared with three of seven in the original. The lower false-alarm fraction reflects the larger valid denominator, with the same seven false alarms across 30 planned absent slots in each run.

Of the **27 matched slots originally capped**, 22 completed with invalid formats in v1.1, two completed with the wrong code, two became correct and one was still capped. One originally valid absent slot reached the new limit. Among slots valid in both runs, present accuracy was 11/21 originally and 10/21 in the replication. Absent accuracy was 4/11 in both. These comparisons do not establish an accuracy gain, and unchanged total exact success can still reflect different successful slots.

The first two experimental replies illustrated the distinction before the remaining dispatches. The 128K reply returned the exact code in seven tokens. The 512K reply returned the visible label and code in 13 tokens and was scored as an invalid format. Both stopped normally. [Early technical record](early_gate_receipts.json) · [Paired slot outcomes](results/paired_trials.csv)

## Position and seed results

Each cell gives exact successes out of technically completed replies in v1.1. Each condition had three planned seeds per position.

| Query and length | 10% | 30% | 50% | 70% | 90% | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Present, 128K | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 1/15 |
| Present, 512K | 0/3 | 3/3 | 2/2 | 2/3 | 3/3 | 10/14 |
| Absent, 128K | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 1/15 |
| Absent, 512K | 1/3 | 1/3 | 1/3 | 0/2 | 1/3 | 4/14 |

| Seed | Present at 8 → 16 tokens | Absent at 8 → 16 tokens |
| --- | ---: | ---: |
| 1 | 6/8 → 4/10 | 0/6 → 0/10 |
| 2 | 2/7 → 2/9 | 4/5 → 5/9 |
| 3 | 3/6 → 5/10 | 1/1 → 0/10 |

We found no clear lost-in-the-middle pattern in either run. In v1.1 at 512K, no present trial at 10% was correct, while both valid midpoint trials were correct. The two comparable 512K seeds each had an edge–middle contrast of −50 percentage points. At 128K, no seed showed both edges outperforming the midpoint. We observed higher exact-code success at 512K than at 128K in both runs, with low 128K success and few seeds. Position and distance to the query vary together, and the two versions ran at different times. These are descriptive comparisons.

## Interpretation for our DRM work

The eight-token cap prevented us from seeing many completed replies. With 16 tokens we can see persistent copying and response-format errors more clearly, alongside genuine failures to provide the exact code and well-formed false alarms for absent labels. Some malformed responses show the intended code was emitted, even though the answer failed the task's format. Our tagged-code task differs from DRM word recognition in prompts, content and scoring. It gives a reason to consider lookup and output-selection problems alongside semantic explanations. It cannot establish the cause of the earlier DRM false alarms.

## Reproduction and archive

We kept the [v1.1 protocol](protocol_v1_1.md), [offline hash validation](offline_validation.json) and [probe receipts](results/technical_probe_receipts.json) separate from v1.0. The exact requests and raw responses are in the owner-only SQLite archive at `.week13-derived/asi-retrieval-control-v1.1-2026-11-18/collection.sqlite3` in the workspace. The original archive remains at `.week13-derived/asi-retrieval-control-2026-11-18/collection.sqlite3`.

Run from the repository root using Python 3.12, the original validator prerequisites and Matplotlib. Use a new output directory.

```sh
python -B docs/asi_retrieval_control_2026-11-16/replication_v1_1_2026-11-18/analyze_replication.py \
  .week13-derived/asi-retrieval-control-2026-11-18/collection.sqlite3 \
  .week13-derived/asi-retrieval-control-v1.1-2026-11-18/collection.sqlite3 \
  "$NEW_RESULTS_DIR"
```

[Trial-level scores](results/scored_trials.csv) · [Both position tables](results/position_accuracy.csv) · [Eight-token figure](results/retrieval_by_position_8.png) · [16-token figure](results/retrieval_by_position_16.png) · [Attempt index](results/raw_response_index.csv) · [Machine-readable comparison](results/comparison.json)
