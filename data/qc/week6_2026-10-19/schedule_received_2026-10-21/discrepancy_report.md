# Schedule received: comparison and release status — 2026-10-21

**Core protocol agreement: PASS. Scientific approvals preserved. Final release: PENDING two explicit schedule attestations; NOT FROZEN.**

Source: `docs/schedules/Diya + Phoebe ASI Schedule — revised.pdf`, title “ASI Research Schedule — Revised Transformer Plan,” **Working revision: October 2026**, supplied by the user. The original PDF is copied byte-for-byte; checksum and four-page extraction are retained here. The document is evidence to compare, not an instruction authorizing Qwen runs, signatures or frozen-data changes.

| Requirement | Schedule evidence | Plan / protocol comparison |
|---|---|---|
| 51 matched lists | Page 1, human/AI arm and Lists row: 51 shared lists; 55 original distinguished | MATCH |
| 15 studied words, published order | Page 1, Main condition row | MATCH |
| Full-list and zero-word controls | Page 1, AI arm / Main / Zero-word rows | MATCH |
| 512, 2,048, 4,096 document tokens | Page 1, Documents row under Qwen model; excludes instructions/question, reserves output separately | MATCH; actual Qwen tokenizer evidence is in repository |
| 10 filler versions per list × length × condition | Page 1, Repetitions row: independent, fixed recorded seeds | MATCH |
| Full-list: 1 recall + 3 recognition calls | Page 1, Recall/Recognition and Workload rows | MATCH |
| Zero-word: 2 recognition calls, no recall | Page 1, AI arm, Recognition and Workload rows | MATCH |
| Critical lure and unrelated foil | Page 1 recognition probes; page 2 requires foil absent from every matched document | MATCH; these are question targets, not inserted document words |
| Total 9,180 calls | Page 1, Workload row | MATCH: 51 × 3 × 10 × (4 + 2) = 9,180 |

There are 1,530 documents per condition, 3,060 overall; 6,120 full-list calls plus 3,060 zero-word calls. Full-list recognition targets are studied item, lure and foil; controls use lure and foil. No design-count conflict was found.

## Superseded instructions and genuine ambiguities

- Page 1 explicitly states this schedule replaces conflicting October 13 “realigned design” transformer instructions and excludes 10-/5-word conditions. The older document itself is unavailable, so no additional historical contents are inferred.
- The plan/protocol retained earlier foil assignments, unapproved statuses, missing-schedule statements and prior POS targets. New dated addenda now identify those as historical and point to the existing approved 51-row scientific receipt (Long–okay, Slow–bare; 39 noun / 11 adjective / one verb targets). This corrects status presentation without altering approved science or original review artifacts.
- The schedule uses Week 6 = October 12–18 and Week 7 = October 19–25. The audit's `week6_2026-10-19` folder names the audit package and does not change those calendar dates; do not infer a protocol disagreement from its name.
- Page 1 prioritizes 2,048-token full-list human–AI comparisons. Pages 2–4 condition additional lengths on pilot feasibility and allow primary-length priority under schedule pressure. The planned total remains 9,180; any actual reduction needs an explicit documented deviation rather than silently changing the manifest.
- Page 4 leaves multiword handling, separator token accounting, checkpoint/decoding/parser and final retention of three lengths to be fixed before target outcomes. The repository has pinned tokenizer and invented-list validation evidence, but final placement, prompts, target rotation, scoring/parser details and actual-input dry run still belong to Week 7/8 preparation. No new settings are approved here.
- Page 4 specifies Unknown in valid recognition denominators and invalid responses kept separate, with list-level resampling. These are documented schedule requirements for the future scorer; this comparison does not claim they have been implemented or collect outcomes.
- “Working revision: October 2026” is the PDF's only revision label. Each reviewer must explicitly confirm its authority; neither the user supplying the PDF nor this automated comparison substitutes for that attestation.

## Unsigned attestations and next command

Separate Phoebe/Diya forms in this package are blank, with source and compared-document hashes prefilled as evidence only. Both `schedule_verified` decisions in the current schedule-attached `approval_records.json` remain blank. Earlier scientific-approval files and histories are unchanged; this package adds source evidence to a copied decision record.

After each reviewer explicitly completes their own decision, record it using the existing `decide --scope policy --id schedule_verified --reviewer Phoebe|Diya --decision approve|reject|defer --reason ACTUAL_REASON` command. Use `--records data/qc/week6_2026-10-19/schedule_received_2026-10-21/approval_records.json` before the subcommand, with the existing tokenizer Python environment. Reasons must state why this supplied schedule revision is authoritative. Do not infer approval or sign the forms automatically.

Then run existing `validate` on that same record. Only if all checks pass may the explicit `--emit-approved data/qc/week6_2026-10-19/schedule_received_2026-10-21/approved_foil_manifest.json` option produce the final release. No export/freezing is executed while attestations are missing. The prior missing-source blocker is resolved; two unsigned verification decisions remain.
