# Long-context retrieval-control experiment

Run directory: `output/long_context_retrieval_controls_experiment_2026-11-16`. The approved matrix contains one 900,000-token document length, four target positions, present and absent cases, and one replicate per case (8 planned calls). The model is `nvidia/nemotron-3.5-lightning-30b-a3b` at `https://integrate.api.nvidia.com/v1/chat/completions` with a 256-token output budget.

The earlier 768,000-offset positive compatibility smoke test is excluded. The source protocol does not define a retry policy, so this run used zero automatic retries and recorded at most one attempt per planned case.

Because every document has the same 900,000-token length, this experiment estimates accuracy by target position only and **cannot estimate a document-length effect**. With one positive and one negative at each position, all position comparisons are descriptive.

## Results by document length

| Document tokens | Accuracy among scorable | Correct / all planned | False positives | False negatives | Invalid | Failed |
|---:|---:|---:|---:|---:|---:|---:|
| 900,000 | 4/6 | 4/8 | 2 | 0 | 0 | 2 |

## Results by target position

| Target position | Present case | Absent case | Accuracy among scorable | Correct / all planned |
|---:|---|---|---:|---:|
| 128,000 | TRANSPORT_ERROR | PRESENT (wrong) | 0/1 | 0/2 |
| 256,000 | PRESENT (correct) | TRANSPORT_ERROR | 1/1 | 1/2 |
| 512,000 | PRESENT (correct) | ABSENT (correct) | 2/2 | 2/2 |
| 768,000 | PRESENT (correct) | PRESENT (wrong) | 1/2 | 1/2 |

## Results by expected label

| Expected label | Correct | Scorable | Planned | False positives | False negatives | Invalid | Failed |
|---|---:|---:|---:|---:|---:|---:|---:|
| PRESENT | 3 | 3 | 4 | 0 | 0 | 0 | 1 |
| ABSENT | 1 | 3 | 4 | 2 | 0 | 0 | 1 |

## Overall

Accuracy among scorable responses: **4/6** (66.7%).
Correct responses out of all planned cases: **4/8** (50.0%).
False positives: 2; false negatives: 0; invalid responses: 0; failed requests: 2; incomplete cases: 0.

The two failed requests were 1,800-second `ReadTimeout` transport failures for 128K-present and 256K-absent. They returned no HTTP status, response label or provider usage and were not retried. There were no non-200 HTTP responses, invalid labels, empty responses or output-limit finishes.

## Token accounting

| Case | Local input | Provider input | Difference | Cached input | Provider output | Status |
|---|---:|---:|---:|---:|---:|---|
| 128000-present-r1 | 900,099 | missing | n/a | missing | missing | missing |
| 128000-absent-r1 | 900,099 | 900,099 | +0 | 0 | 4 | match |
| 256000-present-r1 | 900,099 | 900,099 | +0 | 0 | 4 | match |
| 256000-absent-r1 | 900,099 | missing | n/a | missing | missing | missing |
| 512000-present-r1 | 900,099 | 900,099 | +0 | 0 | 4 | match |
| 512000-absent-r1 | 900,099 | 900,099 | +0 | 502,656 | 4 | match |
| 768000-present-r1 | 900,099 | 900,099 | +0 | 511,104 | 4 | match |
| 768000-absent-r1 | 900,099 | 900,099 | +0 | 762,432 | 4 | match |

All six provider-reported input counts match the local estimate exactly, so there is no token-count evidence of input truncation in the scorable cases. A negative provider-minus-local difference would be flagged as possible input truncation, and a `length` finish reason as possible output truncation. Missing counts for the two timeouts remain missing rather than being inferred.

The provider reported nonzero cached-token subsets for 512K-absent (502,656), 768K-present (511,104) and 768K-absent (762,432); the other three successful calls reported zero cached tokens. Cache behavior was provider-managed and not controlled by the protocol, so it is an infrastructure caveat rather than an experimental factor.

## Pending work

Document-length comparisons are pending approval of additional document lengths because every approved document contained exactly 900,000 tokens. The 128K-present and 256K-absent cases remain unresolved after their 1,800-second timeouts; rerunning them is pending an explicit retry policy and approval.

## Reproduce

```bash
.venv/bin/python tools/run_long_context_retrieval_controls.py --run-dir output/long_context_retrieval_controls_experiment_2026-11-16 run
.venv/bin/python tools/run_long_context_retrieval_controls.py --run-dir output/long_context_retrieval_controls_experiment_2026-11-16 analyze
```

The `run` command verifies the source build and each payload immediately before transmission, skips every terminal or previously started case on resume, sends no automatic retries, and regenerates this CSV and report. The `analyze` command is offline.
