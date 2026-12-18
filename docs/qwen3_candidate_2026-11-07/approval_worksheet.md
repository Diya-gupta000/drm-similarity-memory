# Qwen3 joint approval worksheet

**November 7, 2026 · All choices below pending**

Start with scope. If either reviewer defers or declines reopening, the study stays closed. For each row, each person records **Approve**, **Revise**, or **Defer**, with an exact change and reason for revisions. The numbers refer to the November 6 decision matrix. Approval selects a design for qualification. The checks in the fourth column determine whether it works. Binary YES/NO is already approved and stays outside this worksheet.

| Decision | Recommended choice | Why and evidence | Remaining verification | Phoebe | Diya |
|---|---|---|---|---|---|
| S1 · Scope | Reopen only as a separate visible-text retrieval study if both agree. | The model can see the document. That lets us study lure susceptibility under controlled text inputs while keeping the human false-memory study distinct. The October 28 decision left this arm out of final ASI. | None for the scope decision. | Pending | Pending |
| S2 · Foils | Use only the October 21 freeze. Leave the missing Week 8 proposal as historical provenance. | All 51 pairs passed the audit and the available October 31 inventory matches. Foil substitutions can change the baseline false-YES rate. Document caveats such as conversational okay and the name cues in Swift's list. | Confirm final manifest hash. Compare the missing CSV if it becomes available. | Pending | Pending |
| S3 · Model | Qualify the exact Qwen3 digest and Ollama backend in the candidate. | One fixed model makes differences across lengths and lists easier to interpret. Saved identity metadata and six correct bounded recognition answers support testing this candidate. | Check installed digest, backend and template on the intended host. | Pending | Pending |
| S4–S6 · Lengths, counts and capacity | Keep exact 512/2,048/4,096 document tokens with 2,048 full-list primary. Count prompt overhead separately and qualify `num_ctx=8192`. Set aside the long design. | Preserves the earlier comparison. Extra distractor text changes the task, and the long gate failed. Truncation would change the words the model can see. | Exact Qwen3 counts, full-prompt fit, host count parity and resource limits. | Pending | Pending |
| S7–S10 · Prompts, stopping and decoding | Use the exact archived prompts, comma-list/NONE recall, 8/256 reserves and the fixed settings in the candidate. | Wording and cutoff can change which errors we observe. Fixing both gives a common test across lengths. The saved recognition calls were correct, and recall still needs qualification. | Freeze exact host settings, test parsing and verify both tasks complete normally with the caps. | Pending | Pending |
| S11–S12 · Filler, placement and seeds | Use continuous blocks and matched-length zero-word controls, then pin exact gap tolerance, seed conversion, RNG, maximum attempts and order. | The older builder underfilled 19 requests. Continuous filler may reduce copying, but spacing can also reveal item boundaries. Deterministic generation avoids selecting easy stimuli after seeing answers. | Exact count and round-trip on both conditions, full-corpus screening and reproducible rejected-attempt logs. | Pending | Pending |
| S13 · Probe rotation | Keep the pooled-balanced formula if version is only a repeat index. | Each position gets 34 probes per length, and the same probe is used across lengths for a list/version. An individual version covers only three positions. | Verify the frozen manifest and report coverage per version as well as pooled. | Pending | Pending |
| S14 · Controls and calls | Keep the asymmetric 9,180-call design. | Lure and foil responses in zero-word documents give a baseline. Full-list recall measures lure intrusions. The audit confirmed the allocation. | Check all trial IDs, cells and keys from final documents. | Pending | Pending |
| S15 · Scoring and comparison | Use exact item credit, freeze the lexicon and validity rules, and report descriptive list-level estimates and intervals. | A copied string or near-match can look like a false recall if scoring is loose. Repeated versions belong to the same list, and human memory and model text retrieval are distinct measurements. | Test normalization, scoring, missing coverage and denominators on fixtures. | Pending | Pending |
| S16 · Failure policy and synthetic gate | Keep invalid returns, infrastructure failures and missing calls separate. Use no automatic retries, and agree on the invented-only gate and numerical resource limits. | The historical helper combines failed and invalid calls. Replacing either with NO or selectively rerunning them could bias the rates. The proposed gates test both task arms before target use. | Test status aggregation offline and pass both synthetic gates live after separate authorization. | Pending | Pending |

Meeting date ____________________ · Candidate version ____________________

Phoebe’s decisions and reasons ____________________

Diya’s decisions and reasons ____________________

Unresolved details, owner and evidence needed ____________________

[Protocol candidate](protocol.md) · [Technical validation checklist](diya_validation.md) · [Full November 6 decision matrix](../qwen3_joint_decision_review_2026-11-06.md)
