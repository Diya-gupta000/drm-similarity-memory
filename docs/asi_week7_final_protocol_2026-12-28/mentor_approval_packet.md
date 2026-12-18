# Mentor review packet

**The Geometry of Memory · Phoebe Song and Diya Gupta · Dr. Tory Johnson**

Prepared November 22, 2026 for review ahead of Week 7.

We compared five measures of word similarity under a fixed memory model using published human DRM rates. On 51 common lists, BAS led recall (RMSE 0.15207); BAS and bare DistilBERT nearly tied on recognition (0.11143 and 0.11122). A hybrid improved the recognition point estimate, with uncertainty spanning both component differences. The earlier NVIDIA experiments used three lists. The visible-text task gave no exact recall lure intrusions and showed context-sensitive recognition lure endorsements. [Human results](human_memory_results.md) · [Evidence timeline](exploratory_vs_prospective.md)

The proposed NVIDIA extension tests whether published human lure rates track model lure endorsement across 12 new lists at 512K. The frozen plan expects a positive Pearson association, uses equal list weights and reports a list-bootstrap interval. Secondary analyses examine BAS, false recall, seed-matched 128K versus 512K differences, studied hits and unrelated false alarms. The design distinguishes literal word copying and verification from human memory and leaves causal mechanisms unresolved. All human inputs are published list-level data. No new participants are part of this protocol.

Review `asi-nvidia-drm-v1.0.0` under the existing November 19 conditional scientific recommendation. NVIDIA Nemotron Lightning is primary and Qwen3 is optional under a separate protocol. The release fixes 72 documents, 288 target slots and four separately authorized synthetic gates. The target input budget is 92,198,700 tokens. Frozen scoring, hash checks and offline archive analysis are reproducible. Collection still requires a qualified live runner, confirmed account capacity and billing conditions, an approved and passed gate, and explicit target authorization. [Manifest audit](manifest_freeze_audit.md) · [API budget](api_feasibility_and_costs.md)

Please record the exact version, reviewer role, decision, scope and actual date. Fair classification and Adult Sponsor paperwork are separate from mentor scientific review. [Approval checklist](approval_checklist.md) · [Fair requirements](science_fair_deadlines_and_forms.md)
