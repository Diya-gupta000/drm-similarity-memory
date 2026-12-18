# Validation report

## Published data and stimuli

We verified all 51 complete-case list names, critical lures, 765 ordered study items, and published human and BAS values. We also checked their mapping against the full 55-list source. The printed Appendix A extraction matched the frozen word, BAS, and FAS rows at all 825 positions after removing numeric asterisk markers. We recorded author-normed BAS markers by position and retained the paper's BAS values. The Appendix B recall, recognition, and mean BAS matched the verified records on every row, and every mean BAS is within .0005 of the mean of the 15 printed item values. For all 55 lists, we checked the Appendix B rates against the respective original norm tables. Stadler's rates are from its critical-target columns in Tables 1A/1B and 2A/2B. The 19 other sets come from Gallo and Roediger Experiment 1, Tables 1 and 2, using the overall critical-item rate. That study is cited as 2001 in the compilation and appeared in print in 2002. The nine overlapping lists tested by Gallo and Roediger have a separate set of norms and in some cases different words. We used their Stadler rates as published in Appendix B. [Roediger et al. (2001)](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/9/1627/files/2020/10/2001_roediger.pdf) · [Stadler et al. (1999)](https://psychnet.wustl.edu/memory/wp-content/uploads/2018/04/Stadler-et-al-1999_MemCog.pdf) · [Gallo and Roediger (2002)](https://psychnet.wustl.edu/memory/wp-content/uploads/2018/04/Gallo-Roediger-2002_JML.pdf)

- **Published source caveats.** Foot was tested with *smell* at position 14 in Stadler et al. The published corrected stimulus has *knee*. The authors report possible effects on recognition of the Smell lure in the same group. We held both lists out of the proposal. Stadler's Bread endnote concerns an estimated rate for a mistyped *studied* recognition probe. The Bread *critical-lure* rate remains empirical. Command is missing concreteness, which is outside this audit's required fields. The published Slow appendix image confirms *turtle*, despite the searchable PDF text's extraction error. [Stadler et al. (1999), endnotes and Appendix](https://psychnet.wustl.edu/memory/wp-content/uploads/2018/04/Stadler-et-al-1999_MemCog.pdf)
- **Other stimulus versions.** The prior Chang workbook audit reports four word differences inside the complete-case pool (Flag, High, Lion, and Rough). Lion retains *tamer* at position 4, as printed in both the 2001 and Stadler appendices. The appendix and norm-table checks for this proposal use the 1999/2001/2002 sources. [Chang workbook comparison](../phoebe_asi_results_audit_2026-11-13/evidence/workbook_stimulus_differences.csv)
- **BAS provenance.** The historical five-list raw USF comparison found 14 absent keyed pairs and three numerical differences (Anger *enrage*, Sleep *tired* and *wake*). Its scope is five lists and its results concern the raw norm archive. We preserved the confirmed printed values. [Appendix A BAS cross-check](../../data/qc/appendixA_bas_crosscheck.md)
- **Reconciliation evidence.** The independent entries previously found zero transcription disagreements. The current source-check receipt records a digest per normalized Appendix A list, exact Appendix B values, the cross-checked empirical norm values, and the printed page. [Source-check receipt](published_source_checks.csv) · [Appendix A reconciliation](../../data/qc/appendixA_diff.md) · [Appendix B reconciliation](../../data/qc/appendixB_diff.md)

## Lures, unrelated probes, and freeze

All 51 lures match the published critical-item identifiers. Every lure is absent from its 15 studied entries. The signed October release has an assignment for each of the same 51 lists. All approved foils are unique across the release and differ from the matching lure and 15 studied words. We matched the recorded POS/screening policy and approval rationale, validated the recorded numeric cutoffs and checked the manifest and approval-record SHA-256 values against the freeze receipt. The October 21 stimulus freeze predates the November 7 pilot archive. The tagged recognition manifest independently records the same foil-release digest, and all reviewed recognition manifests use the published lure and frozen recognition foil. The freeze evidence establishes the sequence in the available records. Extension-specific permission and document/probe checks belong to the proposed NVIDIA protocol. [Foil audit](critical_lure_foil_audit.csv) · [Frozen assignments](../../data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json) · [Freeze receipt](../../data/qc/week6_2026-10-19/final_release_2026-10-21/freeze_receipt.json) · [Approval rationale](../../data/qc/week6_2026-10-19/final_release_2026-10-21/approval_records.json)

## Historical NVIDIA coverage

The same three unique lists occur in all completed collections: Sleep (*sleep*, *mayor*), Anger (*anger*, *pizza*), and Sweet (*sweet*, *naval*). The figures below use document tokens and summarize all three lists together. The [per-list history](nvidia_experiment_audit.csv) records each condition, valid and planned counts, mean studied-word recall, exact lure intrusions, and Yes counts by probe class. The [Week 1 inventory](../asi_week1_verification_2026-11-16/experiment_inventory.md) traces them to the historical requests and replies.

| Completed collection | Document tokens | Filler | Scoreable outcomes across all three lists |
| --- | --- | --- | --- |
| Lightning original pilot | 36,000 | Repeated a, seeded digits, choir/edition | 27 recall |
| Lightning @ extension | 36,000 | Continuous @ | 9 new recall. Nine archived a replies were used as comparators |
| Lightning short recall sweep | 16,000 / 32,000 / 36,000 / 48,000 / 60,000 | a, digits, @, choir/edition | 180 recall, including 36 reused replies |
| Lightning short recognition | Same five short lengths | a, digits, @ | 405 valid recognition |
| Nano Omni short recognition | Same five short lengths | a, digits, @ | 404 of 405 recognition, one terminal timeout |
| Lightning matched collection | 128,000 | a, digits, @ | 27 recall and 81 recognition |
| Lightning stress collections | 256,000 / 384,000 / 512,000 / 768,000 | a, digits, @ | 27 recall and 81 recognition per length. Two recovered attempts at 384K |

Choir and edition served as filler words in recall. They are separate from the frozen recognition probe for each list. In the digits-only condition at 768K, Anger, Sleep, and Sweet averaged 5, 5.33, and 7 studied words recalled out of 15, respectively. Each had 3/3 critical-lure Yes and 1/3 unrelated-foil Yes replies. Sleep also had one studied-probe miss. These trials belong to the existing archive. The 12-list extension is a proposal. The separate label-retrieval control produced no additional DRM lists. [Digits-only archive](../../results/nvidia_lightning_digits_only/summary_by_length.csv) · [Matched outcomes by list](../../results/nvidia_extended_context_2026_11/summary_by_list_length_filler.csv) · [Nano Omni outcomes by list](../../results/nvidia_nano_omni_recognition/comparison_list_cells.csv)

## Selection and readiness

BAS and human false recognition were positively related across the 51 lists (Pearson r = .443, Spearman ρ = .462) and the 48 non-pilot lists (r = .412, ρ = .433). The four corner combinations exist. High BAS / low recognition and low BAS / high recognition each occur only three times in the non-pilot pool. Both combinations are represented in the proposal. The table shows non-pilot count / proposed count for each combination.

| BAS | Low recognition | Medium recognition | High recognition |
| --- | ---: | ---: | ---: |
| Low | 9 / 1 | 4 / 1 | 3 / 1 |
| Medium | 4 / 2 | 7 / 1 | 5 / 1 |
| High | 3 / 2 | 6 / 1 | 7 / 2 |

The proposal covers all nine cells with one or two points each and matches the full non-pilot range on both axes. It includes interior cases such as Pen and Needle.

| Measure | 51 lists min / median / max | 48 non-pilot min / median / max | Proposed 12 min / median / max | SD, 48 vs. 12 |
| --- | --- | --- | --- | --- |
| BAS | .002 / .130 / .431 | .002 / .1185 / .353 | .002 / .1355 / .353 | .097 / .120 |
| Human false recognition | .110 / .620 / .840 | .110 / .605 / .840 | .110 / .560 / .840 | .188 / .236 |
| Human false recall | .010 / .310 / .650 | .010 / .295 / .650 | .010 / .325 / .650 | .183 / .200 |

**Ready for experimental approval.** All 12 source and frozen-foil records passed validation, and none duplicates the original NVIDIA lists. Both lists with unresolved historical contamination are absent from the proposal. The manifest records a verified replacement candidate for each slot. Approval still needs to cover the NVIDIA extension protocol and its exact generated documents, probes, filler, positions, and token budgets. This packet contains validated stimulus rows and no new requests or responses. [Manifest](extension_manifest.csv) · [Proposed lists and alternates](proposed_12_lists.csv) · [Exact statistics](selection_checks.json)
