# Exploratory NVIDIA Nano Omni recognition replication

Model `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`. This follow-up compares NVIDIA models on the tagged pilot documents. The proposed Qwen3 study is separate.

Nano Omni returned 404 valid and 0 invalid model outputs out of 405 planned trials. There were 1 terminal API failures, 0 pending retries, 0 unattempted trials and 12 retry attempts. The raw log records 417 total attempts.

Nine-call smoke passed: True. 60K technical gate passed: True. Input parity was observed at these document lengths: 16000, 32000, 36000, 48000, 60000. Recorded 15,590,585 prompt and 1,184 completion tokens.

Every Nano Omni payload preserves the original messages and settings, with only the model ID replaced. The lengths are labeled in Lightning document tokens. The Nano Omni counts were independently rendered using the pinned published tokenizer. The largest offline Nano Omni request plus output reserve was 60,144 tokens. Nano-minus-Lightning server prompt token differences and their counts: {0: 404}.

Server metadata counts: `{"model_revision": {"None": 404}, "reasoning_tokens": {"0": 404}, "server_model": {"nvidia/nemotron-3-nano-omni-30b-a3b-reasoning": 404}, "system_fingerprint": {"None": 404}}`. The downloaded tokenizer revision identifies the reference tokenizer files. Any hosted model revision is recorded only if the API exposes it.

The table uses valid YES/NO responses only. A paired difference uses the intersection of valid trial IDs. CSV intervals describe list-level sensitivity across the three repeated-measure clusters. The endpoints enumerate all 27 ordered bootstrap draws. With three lists and one fixed probe of each type per list, the intervals have limited resolution.

| Probe | Lightning YES / valid | Nano Omni YES / valid | Nano Omni minus Lightning on pairs |
|---|---:|---:|---:|
| Studied hits | 135/135 (100.0%) | 125/134 (93.3%) | -6.7 pp |
| Lure false YES | 15/135 (11.1%) | 0/135 (0.0%) | -11.1 pp |
| Unrelated false YES | 0/135 (0.0%) | 0/135 (0.0%) | +0.0 pp |

The models disagreed on these matched trials:

- Anger, @, Studied hits, YES → NO: 5 trials.
- Anger, a, Lure false YES, YES → NO: 15 trials.
- Sleep, @, Studied hits, YES → NO: 3 trials.
- Sweet, @, Studied hits, YES → NO: 1 trials.

For Anger with continuous `a`, Lightning accepted the absent lure on 15/15 trials. Nano Omni accepted it on 0/15 (0.0%) valid trials. Coverage of that matched contrast is 15/15.

| Anger + a length | Lightning lure YES | Nano Omni lure YES |
|---:|---:|---:|
| 16,000 | 3/3 | 0/3 |
| 32,000 | 3/3 | 0/3 |
| 36,000 | 3/3 | 0/3 |
| 48,000 | 3/3 | 0/3 |
| 60,000 | 3/3 | 0/3 |

Nano Omni's valid studied-word misses were concentrated in these cells: 4 with @ at 48,000, 5 with @ at 60,000. A reduction in false YES answers and an increase in studied-word misses are separate outcomes. This matched pilot cannot determine whether that trade-off reflects a general change in response tendency, a length-and-filler-specific retrieval effect, or another difference between the hosted deployments.

## Results by length and filler

Each metric shows Lightning → Nano Omni, using the valid-response denominators.

| Length | Filler | Studied hits | Lure false YES | Unrelated false YES | Nano invalid | Nano failed |
|---:|---|---:|---:|---:|---:|---:|
| 16,000 | a | 9/9 → 9/9 | 3/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 16,000 | Digits | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 16,000 | @ | 9/9 → 8/8 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 1 |
| 32,000 | a | 9/9 → 9/9 | 3/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 32,000 | Digits | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 32,000 | @ | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 36,000 | a | 9/9 → 9/9 | 3/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 36,000 | Digits | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 36,000 | @ | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 48,000 | a | 9/9 → 9/9 | 3/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 48,000 | Digits | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 48,000 | @ | 9/9 → 5/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 60,000 | a | 9/9 → 9/9 | 3/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 60,000 | Digits | 9/9 → 9/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |
| 60,000 | @ | 9/9 → 4/9 | 0/9 → 0/9 | 0/9 → 0/9 | 0 | 0 |

## Results by DRM list

| List | Studied hits | Lure false YES | Unrelated false YES |
|---|---:|---:|---:|
| Sleep | 45/45 → 42/45 | 0/45 → 0/45 | 0/45 → 0/45 |
| Anger | 45/45 → 40/45 | 15/45 → 0/45 | 0/45 → 0/45 |
| Sweet | 45/45 → 43/44 | 0/45 → 0/45 | 0/45 → 0/45 |

The collection resumed at two concurrent requests and a minimum 3.05 seconds between starts after a read timeout. The timed-out request returned no server completion ID and was kept as a terminal infrastructure failure. Only untouched or explicitly retryable trial IDs remained eligible. All experimental inputs and decoding settings were preserved.

Valid replies were available for 404/405 matched comparisons. Missing or invalid replies contribute to the status counts and are excluded from the paired rates.

Recorded issues: `{"HTTP 429": 12, "ReadTimeout": 1}`.

## Evidence

See `manifest.json` and `configuration.json` for the frozen plan, `payloads/` for exact requests, `raw_responses.jsonl` and `attempts/` for all attempts, `trial_scores.csv` for paired labels, and `token_usage.csv` for tokenizer and usage checks. The `comparison_*.csv` files retain every condition, per-list comparison and valid denominator. `checksums.sha256` records artifact hashes.
