# ASI NVIDIA 51-list seven-length protocol v0.1.1

**November 22, 2026 · Uniform Option B amendment · Offline design**

This version supersedes the [v0.1.0 candidate](../asi_nvidia_51_list_seven_lengths_2026-11-22/README.md) as the proposed design. The earlier candidate and completed 288-trial Phase 3 release remain separate and preserved. All Phase 3 target requests have different canonical payload hashes from this version, so no Phase 3 outcome is pooled or reused.

## Only approved experimental change

Keep “Consult only the supplied study document.” as the recall system opening. In the recognition user wrapper, omit “English” before “study items,” ask “Is the probe present as a complete study item in the document?” and use “Respond YES if the probe is present. Respond NO if the probe is absent.” Apply the same wrapper across every list, length, seed and recognition probe type. The system wrapper, exact probe insertion field, study and recall instructions, decoding and answer keys remain fixed. This change removes the Command `do` / `does` and King `England` / `English` cues recorded in v0.1.0. [Configuration](configuration.json) · [Lexical audit](lexical_audit.json)

## Design and collection sequence

- Use the same 51 lists and original 15 words per list, word order, lures, approved foils and published human values. Retain the documented Foot and Smell norming caveats. At **16K, 32K, 64K, 128K, 256K, 512K and 768K**, use three seeded digit documents with the unchanged relative placement and matched digit streams.
- Run one recall, one positional studied-word recognition (item 8), one lure recognition and one unrelated-foil recognition query per fresh document context. This yields **1,071 documents and 4,284 target slots**. The planned order and payload hashes are in the manifest. Use the original scoring rules and decoding settings.
- Before dispatch, qualify the 4,284-slot collector and archive projection offline with inline responses, technical failures, retries and restart cases. Confirm hosted support for the largest context and body and the account’s applicable rates, quota and billing. Archival behavior and capacity should be checked with an independently approved technical preflight or provider confirmation. Require model-ID parity, exact prompt-token parity, compatible response metadata, and no input-truncation indicators. Preserve behavioral performance as diagnostics. A failed 768K path blocks collection at this version.
- Obtain separate explicit authorization. Dispatch serially in saved order, using at least the frozen 2.05-second spacing or the slower account rate. Persist the start, request bytes, raw response, usage and finish receipt for every attempt. Use the parent retry and stop rules, including one retry per slot and 12 overall. Reconcile interrupted requests before resuming. Never silently shorten prompts or alter the model, decoding, list or probe.
- Reconcile the run to all planned slots, retain missing and invalid reasons, and export only reconciled terminal receipts for scoring. Keep raw bodies and credentials out of Git. [Parent retry and archival rules](../asi_nvidia_12_list_protocol_v1_2026-11-19/proposed_nvidia_protocol.md) · [Manifest](trial_manifest.csv)

## Analysis

The offline scorer uses the frozen parent response definitions. The notebook produces seven-length list means, valid denominators, list-bootstrap intervals and descriptive human/BAS associations. Eligibility is at least two of the three seed replies per cell. Resample lists using the parent bootstrap seed and interval rules. Before collection, confirm any new primary estimand, length-contrast family and multiplicity treatment for the 51-list study. Phase 3’s 512K primary result remains an earlier, separate result. The data compare selected list-level norms to visible-text behavior.
