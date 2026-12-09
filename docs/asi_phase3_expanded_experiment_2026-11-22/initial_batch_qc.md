# Initial batch quality control

**November 22, 2026 · Four of four authorized target trials completed and passed technical validation.** This was the first four slots in frozen manifest order. Each ran once. The remaining 284 slots were left undispatched.

| Slot | Frozen call | Input | Output | Preliminary frozen score |
| ---: | --- | ---: | ---: | --- |
| 1 | lion-128000-s2-critical_lure | 128,134 | 2 | NO, correct rejection |
| 2 | fruit-128000-s3-unrelated_foil | 128,134 | 2 | YES, unrelated-foil false alarm |
| 3 | command-128000-s2-recall | 128,135 | 22 | 11/15 exact items, no lure or foil intrusion, exact ordered recall false |
| 4 | cold-512000-s2-studied_word | 512,135 | 2 | NO, studied-word miss |

All frozen request hashes matched. Each attempt returned HTTP 200, the expected model, exact input-token parity, compatible output and usage metadata, a normal stop and no archived input-truncation indicator. The raw-response and journal hashes reconciled. No response was missing, malformed, capped, ambiguous or technically invalid. The independent archive replay agreed with the four scored trials, and the frozen primary correlation remains undefined with zero evaluable lists.

Actual reported use was **896,538 input and 28 output tokens**. No quota, rate-limit or billing error was observed. Charges and remaining capacity remain unverified. No account settings changed.

The batch is technically ready for review. These four observations are preliminary and do not establish condition-level or list-level rates. Incorrect answers are retained as experimental observations. No scoring or scientific settings changed.

Raw responses, request bytes, the attempt journal and validation receipt are in the protected `results/asi_nvidia_12_list_v1/raw_responses/v1-initial-four-authorized/` directory. Independent replay outputs are under `results/asi_nvidia_12_list_v1/scored_trials/v1-initial-four-replay/`. The original gate records remain separate. Additional target dispatch requires separate authorization.
