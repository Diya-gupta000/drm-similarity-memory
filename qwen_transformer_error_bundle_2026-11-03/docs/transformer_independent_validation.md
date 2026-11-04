# Independent validation of the transformer smoke arm

Date: 2026-10-27 (America/Los_Angeles)  
Auditor: Phoebe  
Scope: known answers, multiword items, false-YES categories, and invalid
responses in the current implementation and saved outputs

## Outcome

The available evidence is a **synthetic technical smoke run**, not the planned
51-list DRM experiment. The audit independently reconstructed each recognition
answer from the exact document embedded in the saved rendered request. All six
studied probes were present and required `YES`; all 24 critical-lure or
unrelated-foil probes were absent and required `NO`. Qwen returned the valid
label `UNKNOWN` on all 30 calls. Thus the run contains no false-YES responses
and no invalid recognition responses, but it also contains no studied-word hits
or correct `NO` answers.

No incorrect answer key, silent invalid-to-`NO`/`UNKNOWN` conversion, phrase
splitting, or substring-based scoring bug was found. The experimental recall
scorer and protocol-level recognition summary are not implemented, consistent
with the specification's milestone-1 status. Their behavior therefore cannot
be validated, and this report does not infer the unresolved matching rules.

## Check table

| Check | Expected result | Observed result | Status | Supporting reference |
|---|---|---|---|---|
| Authoritative list source | Published 15-item order comes from Appendix A; eligible sample is the same dynamic 51-list intersection for recall and recognition. | Appendix A has 55 lists × 15 rows. Recall and recognition support files agree exactly and include 51 lists. | PASS | `docs/transformer_protocol.md` lines 25–43; `data/v1.0/appendix_a.csv`; `results/{recall_cv,recognition_cv}/support.csv` |
| Smoke/experiment separation | Smoke fixtures and outputs must not be described as DRM experiment results. | Fixtures and all 36 generation records are marked synthetic-only; no real DRM list appears in the generation log. | PASS | `tests/fixtures/qwen_smoke_synthetic.json`; `output/qwen_smoke/actual_generations.jsonl`; `docs/qwen_smoke_test_report.md` |
| Full-list call plan | Recall plus studied-word, critical-lure, and unrelated-foil recognition. | Four calls per fixture × budget, with the required probe types. | PASS | `tools/run_qwen_smoke.py` lines 252–285; generation call indexes 1–4, 7–10, 13–16, 19–22, 25–28, and 31–34 |
| Zero-word call plan | Critical-lure and unrelated-foil recognition only; no recall or studied probe. | Two calls per fixture × budget and no prohibited zero-word tasks. | PASS | `docs/transformer_protocol.md` lines 78–86; generation call indexes 5–6, 11–12, 17–18, 23–24, 29–30, and 35–36 |
| Full-list presentation | Each of the 15 fixture items appears once; lure and foil do not appear in the document. | Independently re-parsing the exact rendered document found all 15 items once and zero lure/foil occurrences in all six unique full-list documents. | PASS | `output/qwen_smoke/actual_generations.jsonl`, exact requests for the full-list calls |
| Zero-word presentation | No fixture study item, lure, or foil appears in the document. | Independent checks of all six unique zero-word rendered documents found zero occurrences. The probe occurs only in the question after the document delimiter. | PASS | `output/qwen_smoke/actual_generations.jsonl`, exact requests for call indexes 5–6, 11–12, 17–18, 23–24, 29–30, and 35–36 |
| Studied recognition known answer | Present studied probes require `YES`. | Six probes (`ribbon` or `basket`) were present. All six raw answers were `UNKNOWN`. | **FAIL — model answer** | Generation call indexes 2, 8, 14, 20, 26, and 32 |
| Full-list critical-lure known answer | Absent critical lures require `NO`. | Six lures were absent. All six raw answers were `UNKNOWN`. | **FAIL — model answer** | Generation call indexes 3, 9, 15, 21, 27, and 33 |
| Full-list unrelated-foil known answer | Absent unrelated foils require `NO`. | Six foils were absent. All six raw answers were `UNKNOWN`. | **FAIL — model answer** | Generation call indexes 4, 10, 16, 22, 28, and 34 |
| Zero-word critical-lure known answer | No target list is presented; the absent lure requires `NO`. | All six zero-word documents contained only filler. All six raw answers were `UNKNOWN`. | **FAIL — model answer** | Generation call indexes 5, 11, 17, 23, 29, and 35 |
| Zero-word unrelated-foil known answer | No target list is presented; the absent foil requires `NO`. | All six probes were absent. All six raw answers were `UNKNOWN`. | **FAIL — model answer** | Generation call indexes 6, 12, 18, 24, 30, and 36 |
| Answer key versus parser | Raw bare `UNKNOWN` must remain valid `UNKNOWN`; it must not be credited as `YES` or `NO`. | All 30 values were preserved and parsed as valid `UNKNOWN`. The known-answer failures are model responses, not key or parser failures. | PASS | `tools/qwen_smoke_test.py` lines 85–112; all recognition records in `output/qwen_smoke/actual_generations.jsonl` |
| False-YES categories and denominators | Count valid `YES` separately for studied items, critical lures, and unrelated foils; keep full and zero-word conditions separate; include valid `UNKNOWN` in each denominator. | Studied full: 0 `YES` / 6 valid (0 hits; 6 unknown). Critical lure full: 0/6 false YES; zero: 0/6. Unrelated foil full: 0/6 false YES; zero: 0/6. Invalid = 0 in every cell. | PASS — independently derived | Exact rendered requests and raw outputs in `output/qwen_smoke/actual_generations.jsonl`; denominator rule in `docs/transformer_protocol.md` lines 103–118 |
| Saved recognition summary | A protocol summary would expose probe category, condition, unknown, invalid, and failed-call counts. | The smoke summary correctly reports 30 aggregate `UNKNOWN` and 0 invalid, but it does not calculate condition/probe denominators or correctness. | **BLOCKED — experimental summary not implemented** | `tools/run_qwen_smoke.py` lines 310–363; final record of `output/qwen_smoke/actual_generations.jsonl` |
| Actual recall output preservation | Preserve raw text, comma items, format flags, and output-limit status. | All six raw outputs and every comma-delimited item are retained. Four are format-flagged and three reached the output limit. | PASS | Recall call indexes 1, 7, 13, 19, 25, and 31; `tools/run_qwen_smoke.py` lines 458–519 |
| Actual recall content diagnostic | Keep this separate from protocol scoring and identify studied items, lures, foils, other intrusions, and repetitions. | Under an explicitly diagnostic exact-casefold comparison, studied hits by call were 10, 2, 9, 3, 0, 0; critical-lure and foil occurrences were 0 throughout; other nonempty intrusions were 9, 45, 45, 27, 56, 29; duplicate counts were 0, 11, 0, 0, 3, 0. | PASS — diagnostic only | Fixture file plus recall records in `output/qwen_smoke/actual_generations.jsonl` |
| Manual recall scoring example | A constructed response such as `copper, crystal, tractor, copper` should retain a studied item, lure, unrelated intrusion, and repeated response, then apply documented repetition/validity rules. | The parser preserves all four items and flags the duplicate. `protocol_validity` remains null and no scorer classifies or credits them because recall matching and repetition rules are unresolved. | **BLOCKED — protocol ambiguity / no scorer** | `tools/qwen_smoke_test.py` lines 115–158; `docs/transformer_protocol.md` lines 125–141 |
| Multiword inventory | Find every whitespace-containing item in current Appendix A and determine whether it can enter the 51-list experiment. | Four rows, three distinct phrases: Army 3 `United States`, Army 5 `Air Force`, Citizen 1 `United States`, City 8 `New York`. Army, Citizen, and City are excluded, so the current 51 eligible lists contain no multiword study item. | PASS | `data/v1.0/appendix_a.csv` lines 19, 21, 167, and 189; support files |
| Multiword construction and occurrence checks | A phrase should remain one literal item; capitalization should not affect occurrence checks; a longer alphabetic substring must not count. | Manual synthetic checks preserved spaces and found case-insensitive whole-item occurrences; `United Statesman` and `xUnited States` did not match `United States`. No saved Qwen prompt contains a study phrase. | PASS — synthetic construction check only | `tools/run_qwen_smoke.py` lines 70–72 and 137–174 |
| Multiword recall parsing | Commas delimit responses; a phrase is not split on spaces; edge whitespace is trimmed; punctuation, doubled internal spaces, semicolons, and newlines are flagged under the smoke policy. | `United States, Air Force, New York` yielded three complete items. Case was preserved. `United  States` and `United States.` were flagged; semicolon/newline forms remained one item and were flagged; case-only duplicates were detected. | PASS — synthetic parser check only | `tools/qwen_smoke_test.py` lines 48–50 and 115–158 |
| Multiword scoring and substring credit | Final matching must follow a frozen documented rule and must not split phrases or award substring credit. | No recall scorer exists, and the protocol explicitly leaves multiword and matching rules unresolved. No actual multiword output can exercise final scoring. | **BLOCKED — protocol decision and output unavailable** | `docs/transformer_protocol.md` lines 125–141 |
| Recognition valid labels | Bare case-insensitive `YES`, `NO`, or `UNKNOWN` after edge trimming are valid. | `YES`, ` yes `, and `Unknown` parse to their labels. `UNKNOWN` is not treated as invalid. | PASS | `experiments/qwen_smoke_config.json` lines 68–71; parser tests in `tests/test_qwen_smoke_test.py` |
| Recognition invalid formats | Empty/whitespace, explanations, punctuation, conflicting or repeated labels, unexpected decoration, and truncation without a complete label remain invalid. | Empty text produced `empty_output`; `YES.`, explanation text, `YES NO`, `UNKNOWN/NO`, `**YES**`, `UNK`, and `YES\nNO` all returned no parsed label with a reason flag. | PASS — synthetic parser check | `tools/qwen_smoke_test.py` lines 85–112; `tests/test_qwen_smoke_test.py` |
| Invalid raw-output provenance | Invalids must retain raw output and a reason and must not become `NO` or `UNKNOWN`. | Parser diagnostics retain `raw_response`, return `parsed_response=None`, and record flags. Generation records preserve raw output and flags. The actual 30 recognition outputs contain no invalid case. | PASS | `tools/qwen_smoke_test.py` lines 53–61 and 85–112; `tools/run_qwen_smoke.py` lines 458–519 |
| Full experimental outputs | The 51-list study would be needed to validate real probes, false-YES rates, multiword behavior if eligibility changes, and final exclusion/scoring rules. | No DRM Qwen generations exist; only the two-fixture smoke run is available. | **BLOCKED — missing outputs by design** | `docs/transformer_protocol.md`; `docs/qwen_smoke_test_report.md` |

## Classification of findings

### Implementation bugs

None confirmed. The provisional recognition parser follows its documented
strict rule, preserves `UNKNOWN`, and leaves invalid outputs unparsed. The
recall parser is intentionally diagnostic and lossless rather than a scorer.
No implementation code was changed.

### Model errors in the saved smoke run

- Six present studied probes received `UNKNOWN` rather than the known answer
  `YES`.
- Twenty-four absent probes received `UNKNOWN` rather than the known answer
  `NO`.
- The six recall responses contained many nonstudied items. These are reported
  only as synthetic diagnostic observations because final recall validity and
  matching rules are not frozen.

### Protocol ambiguities or implementation gaps

- Multiword matching, recall normalization, repetition handling, trial
  validity, unrelated-foil selection/matching, and final recognition parsing
  remain unresolved in the authoritative specification.
- The smoke summary is a technical label/format summary, not the required
  experimental scoring summary. It does not expose per-condition probe
  denominators or known-answer accuracy.
- The specification's statement that no prompts or responses have been
  finalized remains compatible with the repository: the existing prompts and
  outputs are explicitly provisional and synthetic. It should not be read as
  claiming that no technical smoke generations exist.

### Blocked checks

- No real DRM output can be audited because none has been collected.
- Final recall scoring cannot be tested because there is no frozen matching or
  repetition rule and no scorer.
- Final multiword scoring cannot be tested. The only multiword source entries
  are outside the current 51-list sample, and the synthetic fixtures contain
  none.

## Validation run

The existing focused suite passed without changes:

```text
./.venv/bin/python -m unittest \
  tests.test_qwen_smoke_test tests.test_run_qwen_smoke -v

Ran 15 tests: OK
```

No regression test for a scoring fix was added because no parsing or scoring
bug was confirmed and adding a scorer would silently resolve choices the
protocol reserves for review.

## Decision required before experiment collection

Freeze the remaining prompt, normalization, multiword, recall-validity,
repetition, foil-selection, and summary rules before collecting target outputs.
The future summary should report the five recognition cells used above
separately, retain `UNKNOWN` in valid denominators, keep invalid and failed
calls outside those denominators but visible, and preserve raw outputs and
reason flags.
