# Phase 3 AI results

The frozen experiment used 12 selected DRM lists, 128K and 512K digit-filled documents, and three matched filler seeds. Each document had independent recall and three recognition probes. The accepted gate records were held apart from the 288 target trials.

The archive reconciled 288 attempts, including 0 retries. Technically compatible responses covered all 288 target slots. Frozen scoring classified 288 outcomes as valid. Terminal counts were valid 288. Available provider usage totals were 92,198,700 input tokens and 2,291 output tokens. Provider usage omitted on failed attempts is unavailable. Independent replay reconciled every outcome, list rate and the primary uncertainty interval.

## Primary association

The association between published human false recognition and 512K AI critical-lure endorsement was **0.442 (95% CI -0.298 to 0.907, 12 lists)**. The analysis had 9,990 finite bootstrap draws. Lists have equal weight. Seeds contribute to their list mean.
The 95% interval spans zero, so these data do not resolve the direction of correspondence.

## Recall and recognition

| Measure | 128K | 512K | Matched 512K minus 128K |
| --- | --- | --- | --- |
| Exact recall proportion | 0.919 (95% CI 0.874 to 0.954, 12 lists) | 0.630 (95% CI 0.591 to 0.669, 12 lists) | -0.289 (95% CI -0.337 to -0.239, 12 lists) |
| Exact lure intrusion proportion | 0.000 (95% CI 0.000 to 0.000, 12 lists) | 0.000 (95% CI 0.000 to 0.000, 12 lists) | 0.000 (95% CI 0.000 to 0.000, 12 lists) |
| Studied hit | 1.000 (95% CI 1.000 to 1.000, 12 lists) | 0.972 (95% CI 0.917 to 1.000, 12 lists) | -0.028 (95% CI -0.083 to 0.000, 12 lists) |
| Lure false YES | 0.139 (95% CI 0.000 to 0.333, 12 lists) | 0.667 (95% CI 0.417 to 0.889, 12 lists) | 0.528 (95% CI 0.278 to 0.778, 12 lists) |
| Unrelated foil false YES | 0.333 (95% CI 0.083 to 0.583, 12 lists) | 0.639 (95% CI 0.389 to 0.861, 12 lists) | 0.306 (95% CI 0.083 to 0.556, 12 lists) |

## Secondary associations

| Association | 128K | 512K |
| --- | --- | --- |
| BAS and AI critical-lure endorsement | -0.474 (95% CI undefined, 12 lists) | -0.269 (95% CI -0.811 to 0.366, 12 lists) |
| Human and AI false recall | Undefined (12 eligible lists) | Undefined (12 eligible lists) |
| AI lure-minus-foil contrast | -0.194 (95% CI -0.500 to 0.111, 12 lists) | 0.028 (95% CI -0.333 to 0.389, 12 lists) |

The three seeds are matched blocks, and the bootstrap resamples lists. List coverage and missing-response bounds are in the tables. The experiment measures visible-text retrieval and endorsement on selected lists. It does not identify a shared mechanism with human episodic memory. The fixed digit filler supports length comparisons within this design.

Earlier exploratory runs used Sleep, Anger and Sweet. They found zero exact lure intrusions across 315 recall replies, and 0/9 versus 8/9 lure YES replies at 128K and 512K in digit filler. Earlier 32K digits outperformed alternating foil words, and 768K repeated @ filler outperformed digits, while relative order remained high among recovered items. These comparisons used other lists, filler conditions or prompts and are descriptive context for this extension.
