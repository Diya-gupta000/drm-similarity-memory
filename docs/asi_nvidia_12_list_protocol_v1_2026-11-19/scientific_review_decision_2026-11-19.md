# ASI scientific review decision

**November 19, 2026 · asi-nvidia-drm-v1.0.0**

**CONDITIONAL GO — The proposed protocol is scientifically suitable for an exploratory extension, contingent on final technical validation.**

## Recommended design

- Use the 12 previously validated DRM lists and their frozen unrelated foils.
- Use NVIDIA Nemotron 3.5 Lightning as the primary model. Defer Qwen3 as an optional, separately designed comparison.
- Use 128,000 and 512,000 document tokens with three matched digit seeds per list and length.
- Run one recall and three recognition calls per document, for 288 experimental trials.
- Validate four synthetic gate calls separately from the experimental trials.
- Use the frozen prompts, scoring rules, trial order, analysis plan, and model settings.

This recommendation applies to the offline-validated release identified by the SHA-256 digest of its checksum ledger, `ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531`. The original dataset, manifests, and release ledger remain the reference records. [Checksum ledger](SHA256SUMS) · [Offline validation report](offline_validation_report.md)

## Requirements before collection

Verify the live collector and response archive against the frozen trial ledger. Record Phoebe’s and Diya’s actual adoption of the protocol and model decision when each communicates it. Obtain separate authorization for the four synthetic gate calls, complete the technical gates, and record explicit authorization before collecting target responses.

This record documents the scientific recommendation. Individual adoption and inference authorization remain pending. [Approval checklist](approval_checklist.md)
