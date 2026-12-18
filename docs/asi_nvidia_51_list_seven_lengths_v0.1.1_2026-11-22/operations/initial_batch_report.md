# ASI NVIDIA v0.1.1 initial batch

2026-11-23, America/Los_Angeles

All 27 authorized slots completed in manifest order, with 27 attempts and zero retries. Every request returned HTTP 200 and the expected model. Archive replay verified all request and response hashes, input token parity, response format, and the normal `stop` reason for every response. Independent scoring agreed with the frozen scorer on all 27 responses. There were no missing, invalid, ambiguous, or output-limited responses.

NVIDIA reported 5,139,688 input tokens and 353 output tokens, for 5,140,041 total. The three 768K trials, two recall and one recognition, all passed technical validation. No request was rejected for size, context, rate, quota, or billing. The account’s remaining quota, rate limits, billing terms, and actual charges remain unverified. The batch demonstrated hosted support for the envelopes tested. Its largest request body was 768,958 bytes, eight bytes below the full release maximum.

## Preliminary behavioral results

| Measure | Result |
|---|---:|
| Studied items recalled | 142/180 (78.9%) across 12 trials |
| Exact ordered recall | 4/12 |
| Recall trials with a critical-lure intrusion | 0/12 |
| Studied-word recognition hits | 2/2 |
| Critical-lure false alarms | 5/8 |
| Unrelated-foil false alarms | 1/5 |

The coverage prefix is small and unbalanced across lengths and tasks. These counts describe the batch only. The frozen scientific protocol and 4,284-slot manifest passed checksum verification. The previous 288-trial experiment remains separate, with both source journal digests matching its completed validation record.

The private, Git-ignored batch archive holds the 27 request/response pairs, token and stop metadata, validation receipt, and independent score receipt. Both receipts bind to the journal SHA-256 `fdaab2da0ea67ac0302bc244d56dc04cebe391bfd2aebb493084deb5cd483791`. The original offline checkpoint records the state before dispatch. The final archive receipt records 27 terminal slots and no next slot in this batch.

The initial batch is ready for technical review. Collection stopped at slot 27. The remaining 4,257 slots require separate authorization.
