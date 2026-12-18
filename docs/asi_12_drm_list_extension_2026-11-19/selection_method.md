# How we selected 12 additional DRM lists

We started with the 51 rows marked `primary_included` in the November 13 [human list inventory](../phoebe_asi_results_audit_2026-11-13/evidence/human_list_inventory.csv). Complete case refers to eligibility for the existing human similarity analysis. The four other published lists are Army, Citizen, City, and Rubber. We used the exact three-decimal Appendix B columns for mean BAS, false recall, and false recognition. BAS averages the strength from each studied word **to** the critical lure. The human false-recall rate is the proportion who produced the unstudied lure on list recall, and false recognition is the proportion who endorsed that lure as old on recognition. The latter uses overall old responses, including both confidence levels, in the respective human norming studies. We used these empirical criterion values throughout. [Roediger et al. (2001), pp. 388–389, 406](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/9/1627/files/2020/10/2001_roediger.pdf)

We excluded Sleep, Anger, and Sweet from selection using archived list identities. The resulting 48 lists define the descriptive comparison pool and the category cutoffs. We held out Foot and Smell from selection because of the original norming contamination, leaving 46 selectable candidates. Both held-out points remain in the descriptive pool. All selectable candidates have verified Appendix A stimuli, both human rates, and frozen foils. The historical outcome audit is a separate script. The selection script reads historical stimulus identities but uses no historical response scores.

## Categories and tie handling

For each axis, sort the 48 values and use the 16th and 32nd observations as cutoffs (nearest rank at 1/3 and 2/3). All values equal to a cutoff enter the lower category. This keeps identical observations together, so marginal counts may differ from 16.

| Variable | Low | Medium | High | Counts in the 48-list pool |
| --- | --- | --- | --- | --- |
| Mean BAS | ≤ .038 | > .038 and ≤ .159 | > .159 | 16 / 16 / 16 |
| Human false recognition | ≤ .530 | > .530 and ≤ .690 | > .690 | 16 / 17 / 15 |

[51-list audit with category memberships](51_list_audit.csv) · [Descriptive statistics and cell counts](selection_checks.json)

## Deterministic selection

1. Min–max scale both axes using the minimum and maximum of the full 48-list pool. Use squared Euclidean distances on these two scaled axes.
2. From the selectable pool, take the lowest and highest value on each axis, retaining each list once. Ties go to the alphabetically first list. Mutton anchors both minima, and Cold anchors maximum BAS and ties for maximum recognition.
3. Visit the nine cells in low-to-high BAS order, then low-to-high recognition order. In each occupied cell that still lacks a selected list, take the eligible point closest to the cell's coordinate-wise median. Break distance ties alphabetically.
4. Fill to 12. Give priority to candidates in the cells with the fewest selected lists. Among those candidates choose the list that maximizes its distance to the nearest selected list. Break any remaining ties alphabetically.
5. For each selected list, record the closest selectable, unselected point, preferring the same cell and breaking ties alphabetically. These are individual contingency options. If more than one slot changes or a replacement changes cell coverage, rerun selection with the revised eligibility rules. Shared alternates are possible.

We chose a coverage sample because the original NVIDIA lists all had human false recognition of .780 or above. The new subset lets us compare model lure endorsements against human tendencies at a wider range of BAS and recognition values, including places where the two human measures point in different directions. Compare outcomes at the list level within matched model conditions. Repeats can characterize condition variability for a list. They do not increase the number of independent lists, and the design does not establish an independent or causal BAS effect. Human measurements and the model's literal recognition prompt come from different tasks, so agreement would describe an association across stimuli. The subset was selected for coverage and does not provide a probability sample of DRM lists.
