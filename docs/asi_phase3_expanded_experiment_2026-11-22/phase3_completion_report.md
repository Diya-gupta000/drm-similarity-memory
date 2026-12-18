# Phase 3 completion report

**COMPLETE · November 22, 2026**

All 288 frozen target trials were dispatched once in manifest order and produced technically compatible, scorable responses. The independent replay matched the primary score, list-level rates, Pearson estimate, and bootstrap endpoints. No retries, missing slots, capped replies, malformed answers or technical failures occurred. The four initial target trials and the synthetic gate records were preserved, including the first gate’s original v1.0.0 FAILED verdict.

NVIDIA reported 92,198,700 input tokens and 2,291 output tokens for the 288 target calls. No provider quota, rate-limit or billing errors were recorded. Actual charges remain unverified. This run used the existing authorized account arrangement.

The planned 512K human–AI Pearson correlation was 0.442 across 12 lists, with a 95% list-bootstrap interval from −0.298 to 0.907. Recall declined with length and both lure and unrelated-foil YES rates rose. The 512K lure-minus-foil interval spans zero. There were no exact lure intrusions in recall. See the [AI results section](completed_results/ai_results.md) for denominators, all secondary comparisons and limitations.

- [Final technical and replay receipt](completed_results/final_validation.json)
- [Complete trial audit](completed_results/complete_trial_audit.csv), [recall](completed_results/recall_results.csv), [recognition](completed_results/recognition_results.csv), [list-level summary](completed_results/list_level_summary.csv)
- [Human–AI comparison](completed_results/human_ai_comparison.csv), [BAS comparison](completed_results/bas_ai_comparison.csv), [matched length and probe contrasts](completed_results/length_comparison.csv), [frozen estimates](completed_results/frozen_analysis/estimates.json)
- [Six figures and captions](completed_results/figure_captions.md), [Phase 4 handoff](completed_results/phase4_handoff.md)

The new results are local. The team can now use the handoff to draft its paper and poster. Separate publication authorization is needed before a Git push of the new experimental results.

To regenerate the validated package from both protected journals, use a new destination.

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/asi_phase3_expanded_experiment_2026-11-22/finalize_remaining.py NEW_OUTPUT_DIRECTORY
```
