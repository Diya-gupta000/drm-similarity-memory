# What stopped the replies at eight tokens

## We can identify the visible text that used up the budget

All 27 capped replies returned HTTP 200, reported exactly eight completion tokens and carried `finish_reason=length`. The pinned local tokenizer also counts exactly eight visible tokens in every one. All reported zero reasoning tokens, and no reply exposed reasoning text. We found no leading or repeated newlines, explanatory prose, or prompt-token mismatch. The failed first attempt on one 512K absent trial was a timeout. Its successful retry was a normal false alarm and is separate from the 27 stops.

- **23 of 27** start with the complete visible record label, a space and the first two characters of its code. The five distinct capped strings comprise three label-plus-partial-code strings and two digit strings. For example, the record `M5T3O7 K8O7G7` yielded `M5T3O7 K8` in 12 capped trials. The visible label-plus-code pair needs 12 local tokens, and each bare expected code needs six. This is direct evidence of truncation while emitting the wrong response format. We cannot observe whether the model would have finished the visible code, stopped, or revised its answer with more room.
- **4 of 27** printed the exact first eight filler digits immediately after the closing record tag and newline. Three printed `21309766`, and one printed `93967368`. The digit run provides no evidence about when the model would have stopped or what else it would have emitted. The adjacent filler is a verbatim match. The archive cannot identify the model's internal selection mechanism.

All 33 normally stopped replies reported one more completion token than local visible-text tokenization. The 28 six-character forms reported seven instead of six, and the five `NOT FOUND` replies reported four instead of three. The two passing probes also returned the expected code in seven reported tokens. The one-token difference is consistent with stop-token accounting, though the hosted token IDs were not exposed. It does not explain the truncation because capped replies show exact agreement between the eight visible tokens and eight reported tokens. We have no evidence that hidden reasoning consumed this run's output budget. [Per-trial measurements](output_limit_trials.csv) · [Replay receipt](audit_receipt.json)

## Exclusions were concentrated in specific conditions

Each cell shows capped replies out of three planned trials. The CSV flags seed 1, 2 and 3 separately for each cell.

| Length and query | 10% | 30% | 50% | 70% | 90% | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128K present | 2/3 | 0/3 | 1/3 | 0/3 | 1/3 | 4/15 |
| 128K absent | 1/3 | 3/3 | 3/3 | 3/3 | 3/3 | 13/15 |
| 512K present | 3/3 | 0/3 | 1/3 | 1/3 | 0/3 | 5/15 |
| 512K absent | 0/3 | 1/3 | 2/3 | 1/3 | 1/3 | 5/15 |

All three 512K present trials at 10% emitted their own visible label plus two code characters and stopped. We have no valid accuracy denominator in that cell. At 128K, four of five absent-label positions have no valid replies. Across both lengths, seeds 1, 2 and 3 had 6, 8 and 13 stops out of 20 planned calls each. Output-limit exclusions depend on which response the model starts, so comparisons among the remaining replies can favor particular positions, queries or seeds. The planned-slot success count preserves the size of the gap. Only one 128K seed was available for the paired edge–middle accuracy comparison, with zero contrast. No 512K seed was available. These data do not establish a lost-in-the-middle effect. [Seed-level exclusions](exclusion_by_condition.csv)

## Wrong codes were strings already in the request

All ten normally completed wrong present answers were the **queried label**, which was also the visible label. Nine occurred at 128K, spanning all five positions. One occurred at 512K, at 90%. The label and code share the same six-character format, so a label echo can be well formed and still wrong. All seven absent-label false alarms also matched text in the request. Three copied the visible distractor code, all in seed 1 at 512K, at 50%, 70% and 90%. Four echoed the absent query label, which occurred after the document and was absent from the document itself. Those four were at 128K/10% or 512K/10–30%. These patterns support literal copying and output-selection errors as descriptions of the replies, with no direct evidence about semantic confusion or memory mechanisms. [Wrong-code audit](wrong_code_audit.csv)

## What the pilot establishes

We observed exact-code recovery on some trials, wrong answers on others, and valid false alarms on absent-label trials. The eight-token budget suffices for the intended bare answers and censors observable off-format behavior. Extending it could let us distinguish completed off-format text from a budget stop. That might improve measurement coverage while leaving exact success unchanged or even changing it in either direction. This pilot uses one tagged record in digits, fixed label roles and three seed blocks. We cannot transfer the observed error rates to the earlier DRM word-recognition task or identify the cause of its critical-lure false alarms.

We recommend a separately approved **16-token replication**, with a technical check before collecting the full grid. Sixteen is the smallest option considered that accommodates the observed label-plus-code form with room for the one-token difference seen on normally stopped replies. It may still cap filler copying. [Follow-up proposal](followup_protocol_proposal.md)
