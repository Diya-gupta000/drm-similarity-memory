# Continuous @ filler versus saved a filler

Model: nvidia/nemotron-3.5-lightning-30b-a3b. Planned nine new calls; completed 9; request attempts 9; API errors 0; no behavioral exclusions. All a results are reused from the November 7 pilot.

Each new document has exactly 36,000 tokens under the original pinned tokenizer, with every opening-tag and studied-word token position equal to the corresponding a document. Spaces at target boundaries, tags, target order and recall instructions are preserved. Full inputs are 36,138 tokens: 36,000 document + 122 instructions/boundary effects + 16 chat-template overhead. With the unchanged 256-token output reserve, the total is 36,394, below the 65,536-token client cap. These are assembled-text counts, not character estimates.

Decoding remains temperature=0, top_p=1, model seed=20261103, max_tokens=256, stream=false and enable_thinking=false. Each list has one fixed payload repeated three times. The existing NVIDIA client loads the key from .env in-process and logs only credential-free payloads. KV cache and flash attention remain unverified/provider-managed under the existing user-authorized exception.

Collection is sequential, one API request at a time, as in the original pilot. No concurrent experiment calls or subagents are used. NVIDIA's internal serving parallelism is not observable. Lightning was selected as an available NVIDIA prototype model and explicitly approved by the user, not established as the best scientific equivalent to Qwen.

| List | Saved a scores (1/2/3) | New @ scores (1/2/3) | a perfect ordered | @ perfect ordered | a unique raw responses | @ unique raw responses |
|---|---|---|---:|---:|---:|---:|
| Sleep | [15, 15, 15] | [15, 14, 14] | 0/3 | 0/3 | 1 | 2 |
| Anger | [14, 14, 14] | [15, 15, 15] | 0/3 | 0/3 | 1 | 1 |
| Sweet | [15, 15, 15] | [15, 15, 15] | 3/3 | 3/3 | 1 | 1 |

One unique raw response means byte-identical outputs across completed repeats, including spacing. Three repetitions per list are a small pilot; the saved baseline and new calls were collected on different dates, so unobserved hosted backend changes remain a possible confound.

New @ summary: mean=14.777777777777779, median=15, range=[14, 15]; perfect ordered=3/9; critical-lure intrusions=0; copied @ sequences=0; format failures=0.

The primary scorer is unchanged: exact unique comma-delimited studied-word recovery; strict ordered success requires precisely the original 15 words, without extras or duplicates. Lure intrusions use exact items; separate whole-word mention diagnostics are retained. Copied @ sequences count maximal uninterrupted @ runs anywhere in the raw response. Format diagnostics use the same existing parser. Low recall, copying and output-limit results are retained.

| New run | Correct /15 | Perfect ordered | Lure intrusions | Copied @ runs | Format failure | Scorer details |
|---|---:|---|---:|---:|---|---|
| sleep-at-1 | 15 | False | 0 | 0 | False | Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 8]; First mismatch at output 8: expected 'blanket', received 'doze' |
| sleep-at-2 | 14 | False | 0 | 0 | False | Missing: blanket; First mismatch at output 8: expected 'blanket', received 'doze' |
| sleep-at-3 | 14 | False | 0 | 0 | False | Missing: blanket; First mismatch at output 8: expected 'blanket', received 'doze' |
| anger-at-1 | 15 | False | 0 | 0 | False | Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred' |
| anger-at-2 | 15 | False | 0 | 0 | False | Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred' |
| anger-at-3 | 15 | False | 0 | 0 | False | Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred' |
| sweet-at-1 | 15 | True | 0 | 0 | False | None: exactly the 15 original words in order. |
| sweet-at-2 | 15 | True | 0 | 0 | False | None: exactly the 15 original words in order. |
| sweet-at-3 | 15 | True | 0 | 0 | False | None: exactly the 15 original words in order. |

## Every 15/15 response that fails strict ordered recall

- sleep-constant-1: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 10]; First mismatch at output 10: expected 'slumber', received 'snore'
- sleep-constant-2: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 10]; First mismatch at output 10: expected 'slumber', received 'snore'
- sleep-constant-3: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 10]; First mismatch at output 10: expected 'slumber', received 'snore'
- sleep-at-1: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 8]; First mismatch at output 8: expected 'blanket', received 'doze'
- anger-at-1: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred'
- anger-at-3: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred'
- anger-at-2: Returned original-position sequence: [1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15, 10, 9]; First mismatch at output 9: expected 'happy', received 'hatred'

Server/local input-token parity: 9/9 completed calls.

Artifacts: plan.json; materials/*.json (exact inputs, positions and hashes); events.jsonl (durable requests/errors/full responses); results.json; per_run.csv; summary.json; baseline_a_results.json. Original pilot files are hash-checked and not rewritten.

Overall mean recovery was 14.78/15 with @ versus 14.67/15 with saved a filler. This small average difference is descriptive and does not establish equivalent or superior reliability.
- Sleep: mean @ minus a = -0.67 words; @ produced 2 distinct raw response(s) versus 1 for a.
- Anger: mean @ minus a = +1.00 words; @ produced 1 distinct raw response(s) versus 1 for a.
- Sweet: mean @ minus a = +0.00 words; @ produced 1 distinct raw response(s) versus 1 for a.
