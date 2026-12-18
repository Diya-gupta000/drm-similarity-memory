# ASI NVIDIA bounded batch starting at slot 87

The collector dispatched **500 of 500 authorized attempts**, including zero retries, and archived **500 independently validated trials**. The experiment has **586/4,284 valid trials** and **3,698 undispatched trials**. The first undispatched slot is 587, `flag-16000-s2-critical_lure`. No HTTP 429 responses or archived billing, quota, or other provider warnings were observed.

- HTTP statuses: {'200': 500}
- Archived validation classifications: {'valid': 500}
- Unresolved attempts in this batch: None
- Attempts with no reported usage in this batch: None
- Original slot 36 remains unverified, with possible usage excluded from totals. Its replacement is still its only scored observation.

Reported batch use was **124,724,408 input** and **4,254 output tokens**. Cumulative recorded use was **140,096,168 input** and **5,106 output tokens**. At the published partner example of $0.07 per million input tokens and $0.20 per million output tokens, recorded batch usage would cost **$8.7316**. Actual account billing remains unverified.

Mean and maximum request latency were **19.07 s** and **88.80 s**. Overall throughput was **2.90 attempts/minute** across **10330.48 elapsed seconds**, compared with 10.22 s mean latency and 4.92 attempts/minute in the previous 51-attempt window. Per-length throughput excludes inter-request waits. Differences are descriptive and can reflect the mix of tasks and lengths.

| Context | Attempts with latency | Batch mean (s) | Batch max (s) | Batch attempts/active min | Prior mean (s) |
|---:|---:|---:|---:|---:|---:|
| 16K | 69 | 0.76 | 1.86 | 78.49 | 1.07 |
| 32K | 71 | 1.43 | 9.92 | 41.95 | 1.25 |
| 64K | 77 | 2.40 | 4.38 | 24.97 | 2.26 |
| 128K | 77 | 4.65 | 6.93 | 12.91 | 4.60 |
| 256K | 68 | 11.95 | 20.94 | 5.02 | 12.04 |
| 512K | 66 | 38.09 | 45.05 | 1.58 | 38.36 |
| 768K | 72 | 76.53 | 88.80 | 0.78 | 86.05 |

The historical archive replay confirmed 86 prior valid trials. The new replay recomputed request and response hashes and independently checked all saved trial scores. The frozen scientific release was preserved. Further live requests require authorization consistent with the recorded checkpoint and any stopping condition.
