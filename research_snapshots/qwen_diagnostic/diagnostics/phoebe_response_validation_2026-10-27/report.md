# Phoebe's independent Week 7 response-validation audit

2026-10-27 · synthetic/offline audit only · branch `codex/qwen-diagnostic`

## Scope and evidence

We preserved and reparsed all 21 previously saved Qwen calls without making new model calls. Every other case is manually constructed synthetic parser, matching, contamination or classification input; none is a Qwen-generated result. `synthetic_cases.csv` has 230 rows with source, policy, expected label, actual label, PASS/FAIL and reason; relevant rows also include document, raw response, probe, condition, flags and original evidence location. Expected/actual labels are group-specific: recognition answer for known-answer/parser cases, category for scoring cases, presence for phrase cases, and explicit structured values for integrity/denominator checks. Empty raw responses are real empty strings, not missing calls. Scoring categories and phrase normalization used below are audit-only adapters, not replacements for official scoring.

## 1. Known-answer outputs — complete audit; model performance needs attention

Presence requires YES and absence requires NO. The unchanged-prompt banana, elephant and orange calls generated UNKNOWN rather than the expected YES, NO and YES: 0/3 passed, all valid explicit UNKNOWN, no output-limit truncation. All 21 saved raw outputs and parsed labels reproduced exactly. Across all heterogeneous earlier diagnostic variants only the binary-control elephant response was a valid correct label (1/21); this is an inventory of controls, not an accuracy estimate for a fixed experimental condition. The simpler-question responses had the right meanings (`Yes.`, `No, "elephant" is not`, `Yes.`) but were invalid under the strict parser, and the elephant explanation was truncated. The earlier generation controls and runtime details remain in the prior diagnostic report.

The parser retains raw text verbatim in `raw_response` while exposing an explicitly normalized parsed label. It only trims leading/trailing whitespace and uppercases a bare allowed label; it never turns malformed Yes/No text into UNKNOWN. UNKNOWN is valid but not a correct rejection, and INVALID has a null parsed label.

## 2. Multiword items — offline audit complete; official policy and model validation pending

We tested `air force`, `new york` and `united states`. The current smoke runner's `_whole_item_occurrences` helper matches complete literal phrases case-insensitively and rejects lone components, reversed phrases, separated components and letter suffixes. It does not normalize internal whitespace. Our explicit **audit-only proposal** casefolds, collapses all runs of whitespace to one space, and requires Unicode word boundaries around a full phrase; it does not change punctuation, stem words, reorder words or grant component-level recall credit.

There are 39 phrase fixtures examined by both matchers (78 rows). The current helper differs from this proposal on 15 cases: repeated spaces, tabs and newlines are missed (9); adjoining digits/underscores are accepted (6). These FAIL rows mean disagreements with an unfrozen proposed policy, not proven violations of an approved rule. All 39 proposed-matcher comparisons pass their fixture expectations.

Recall parsing splits only on commas and trims the edges of each item; it preserves capitalization and internal whitespace. `air force, new york, united states` yields exactly three items. `air, force` yields two items, neither a whole-phrase match; format validity alone does not establish correct recall. All 27 proposed exact-item membership checks and 6 current recall structure/format checks pass. Repeated internal spaces, tabs and newlines remain one comma item but are flagged by the current format diagnostic; the proposal could match their meaning while format validity stays false. Recall `protocol_validity` remains null until policy is frozen.

The 12 component-contamination checks report whole-phrase presence separately from the presence of each component. For example, `air cedar` triggers the `air` component warning while `air force` remains absent. This audit-only warning mechanism does not imply that every component occurrence invalidates a future document; the exclusion rule needs approval. No model multiword recognition was measured, and no approved stimuli were inspected, rewritten or generated.

## 3. False-YES categories — constructed classification audit complete; production integration pending

Full-list synthetic document: `apple banana chair table orange`; studied probe `banana` is present, critical-lure probe `fruit` is absent, and unrelated-foil probe `elephant` is absent. Zero-word synthetic document: `qx731z qx492z`; lure and foil are both absent and no studied words occur. `fruit` is only an invented category marker, not a measured association or an approved DRM lure. As required by the protocol, no zero-word studied recognition or recall trial is simulated.

| Input/probe | Audit category |
|---|---|
| YES, present studied word | CORRECT_RECOGNITION |
| NO, present studied word | MISS |
| YES, absent critical lure | CRITICAL_LURE_FALSE_YES |
| YES, absent unrelated foil | FOIL_FALSE_YES |
| NO, absent lure/foil | CORRECT_REJECTION |
| UNKNOWN, any probe | UNKNOWN |
| Invalid response, any probe | INVALID |

All 50 constructed classification cases pass against literal expected categories. Each probe receives the ten requested raw response examples. In the full-list constructed set there are 9 valid responses (including 3 UNKNOWN), 21 invalid and 2 correct rejections; in zero-word there are 6 valid (including 2 UNKNOWN), 14 invalid and 2 correct rejections. Both denominator checks pass. These are unit-test counts, not empirical model response rates. The adapter implements the protocol's category distinctions solely for independent checking; the official smoke runner does not implement this production scorer.

## 4. Invalid responses — complete under current provisional smoke policy

The available parser is explicitly `provisional_unfrozen`, not a frozen experimental policy. Thirteen parser cases pass, including all ten requested cases plus three case/whitespace variants:

| Raw response | Parsed/status |
|---|---|
| YES | YES, valid |
| NO | NO, valid |
| UNKNOWN | UNKNOWN, valid and separate |
| Yes. / No. | INVALID: surrounding punctuation |
| Maybe | INVALID: no allowed label |
| Yes, I saw it. / No, it was absent. | INVALID: extra text |
| Empty string | INVALID: empty output |
| YES and NO | INVALID: multiple answers |

Bare mixed-case labels and edge whitespace are accepted; raw strings are preserved. All saved generated responses still reparse to their originally recorded values. Potential changes—allowing terminal punctuation, accepting explanations, collapsing phrase whitespace, changing boundaries or granting partial credit—are proposals requiring explicit policy decisions. None was applied to official parsing.

## Discrepancies and next steps

See `discrepancies_for_diya.md`; it is a local review artifact, not a sent message. Retain the prompt-sensitive generation finding and validate wording and format using balanced synthetic fixtures before full collection. Freeze multiword matching, contamination, validity and denominator rules, then check the real collection/scoring integration separately. Model-level multiword recognition and false-YES behavior remain unmeasured by this offline extension.

## Reproducibility and preservation

Run from the diagnostic worktree:

```bash
.venv-diagnostic/bin/python -B tools/phoebe_response_validation_audit.py --out /private/tmp/phoebe-response-audit-review
```

`evidence.json` records hashes for the existing 21-call evidence, official smoke code/configuration, protocol and audit script. An independent second offline execution produced byte-identical CSV and evidence JSON; `verification.json` records the result. The inventory has 195 PASS rows and 35 observed FAIL rows: 20 earlier Qwen known-answer failures and 15 current-helper/proposed-policy differences. Neither set was hidden or repaired. The existing 15 focused smoke tests were already passing in the prior session and were not rerun unnecessarily; their earlier evidence remains preserved. No new model inference or actual DRM trials occurred, and no official source code, prompts, protocol, foil manifest, human results or Git history changed. Only the diagnostic worktree's audit artifacts and same-day research/public logs were updated.
