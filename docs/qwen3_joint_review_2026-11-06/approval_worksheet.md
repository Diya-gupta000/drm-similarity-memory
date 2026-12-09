# Phoebe and Diya’s joint approval worksheet

**Status: NO-GO.** Review S1 first. If the study stays closed, record that decision and stop. If it reopens, record **Approve**, **Revise**, or **Defer** separately for each decision ID. For a revision, write the exact change and its reason. The [decision matrix](../qwen3_joint_decision_review_2026-11-06.md) has one field per person for each ID. Binary YES/NO is already approved and is outside this worksheet.

| Discuss | Choices and current recommendation | Why it matters |
|---|---|---|
| **S1 · Scope** | Keep the arm closed, or reopen it as a separate visible-text retrieval study. Reopen only if both want to test list-level lure susceptibility under controlled inputs. | The model can inspect the text during testing. Its errors and human false memories have different task demands. |
| **S2 · Foils** | Keep the 51 frozen controls, or request and independently review any replacement inventory. Keep the frozen controls. All pass the approved checks, with mixed meanings documented. | A related foil can raise the comparison false-YES rate and hide a lure effect. |
| **S3 · Model** | Qualify the pinned Qwen3/Ollama artifact or propose a new model comparison. Qualify one model first. Existing saved answers support task following for that candidate. | Changing the model may change general instruction following and apparent false recognition together. |
| **S4–S6 · Length, counting and context** | Keep 512/2,048/4,096 exact document tokens with 2,048 full-list primary, or propose a distinct long study. Keep the short design and verify the candidate 8,192-token allocation against the complete prompts. The earlier long recall gate failed. | Length changes how much distractor text surrounds each item. Truncation would change what the model can see. |
| **S7–S10 · Prompts and output** | Start with the archived literal recognition and comma/NONE recall prompts and fixed greedy settings, or submit revised wording, format or decoding for a fresh gate. Start with the existing candidate and test the 8/256 reserves. | Wording, output cutoff and generation settings can create response biases or hide intrusions. |
| **S11–S12 · Filler and seeds** | Use token-balanced continuous blocks with a matched-length zero-word control, or redesign the layout and retest. Qualify blocks and freeze deterministic rejection and seed rules first. The old builder missed exact counts, and the newer correction still needs production verification. | Word-boundary cues and differences in distractors can change how often the model recovers studied items or falsely accepts lures. |
| **S13 · Which studied word to probe** | Keep the pooled-balanced schedule or review a schedule balanced within each version. Keep the proposal if version only indexes repeated filler draws. | Study position can influence recognition. Pooling is fair across positions, but each version contains only three positions. |
| **S14 · Controls and calls** | Keep 9,180 asymmetric calls, add symmetric controls for 12,240, or consider a separate recognition-only study at 7,650. Keep the historical plan. | Zero-word recognition measures baseline false YES. Dropping recall removes a direct measure of lure intrusions. |
| **S15 · What counts and how we compare** | Use exact wording with a frozen lexicon and list-level effects, or specify and validate alternate credit rules. Keep exact scoring and descriptive primary intervals. | Fuzzy credit can turn misspellings or filler into false-memory events. Calls within the same list are repeated measurements. |
| **S16 · Failures and readiness** | Keep failures and invalid replies separate, with no retries and a fixed synthetic gate, or predeclare a bounded alternate policy. Use the handoff's proposed gate and approve host limits before any run. | Failed calls treated as NO or selectively rerun can make the model appear less susceptible to lures. |

**Meeting record**

- Date and packet version ____________________
- Phoebe’s decisions by ID and reasons ____________________
- Diya’s decisions by ID and reasons ____________________
- Open questions, owner, and required evidence ____________________
- Separate authorization for synthetic-only validation, if later granted ____________________
