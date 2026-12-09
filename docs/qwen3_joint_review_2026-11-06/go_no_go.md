# Qwen3 GO/NO-GO checklist

**Current decision: NO-GO for collection.** This checklist authorizes no model calls.

- [x] Freeze the reference foil inventory. October 21 release.
- [x] Record the final binary YES/NO recognition approval. Phoebe and Diya, November 6.
- [x] Complete Phoebe’s desk verification and reconcile the evidence with v0.2. The audit covers saved stimuli, the proposed rotation, the archived builder’s shortfalls and the binary reporting gap.
- [ ] **Scope first.** Both reviewers decide whether to reopen the transformer arm as a separate study. If either declines or defers, keep the study closed.
- [ ] **Approve the candidate.** Record each reviewer’s decision on S2–S16, including disposition of the conditional long proposal and whether the freeze is the sole foil source. Resolve any dissent before implementation or runtime qualification.
- [ ] **Pin the inputs and runner.** Receive Diya’s export and resolve evidence gaps used to justify the candidate. Historical evidence gaps that are unnecessary for the selected design can stay documented as such. Freeze exact prompts, parser/lexicon, scoring, seeds, context and failure policy.
- [ ] **Pass offline verification.** Verify the full candidate corpus and manifest, rebuild twice, check prompt capacity and answer keys, and run response/status fixtures. Record Phoebe’s review of the presampled 18 contexts.
- [ ] **Qualify the host.** With separate authorization, verify the installed model, tokenizer/template parity, allocation and resource limits. Run the fixed invented-only gate with approval, and preserve all statuses, responses and telemetry. Both arms must pass.
- [ ] **Freeze the release and obtain separate authorization.** Bind the decisions, hashes, offline checks, manual review and gate results to one version. Any target pilot or main collection requires explicit authorization. A changed model, prompt, corpus or scoring rule needs a versioned disposition and appropriate revalidation.

The shortest route, if scope reopens, is one pinned short-design candidate using the frozen foils. The offline corpus work and assembly of the invented gate can proceed together after joint signoff. The live gate comes after offline verification. Collection remains closed until every applicable item above is recorded.
