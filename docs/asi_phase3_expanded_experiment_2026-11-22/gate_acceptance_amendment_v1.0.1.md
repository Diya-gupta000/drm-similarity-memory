# ASI NVIDIA gate acceptance amendment v1.0.1

**Final text for adoption · November 22, 2026 · Inactive**

This amendment governs technical release only. The parent is `asi-nvidia-drm-v1.0.0` with ledger SHA-256 `ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531`. The gate roster SHA-256 is `b0a11cde3d371dd8aa23ae01e8d030fd3d16ef36a515455032474bcb0f4d79cf`. This amendment was developed after observing the first gate failure and before collecting any target trials. The 288 target trials, model, frozen stimuli, prompts, decoding settings, scientific scoring rules and analysis plan remain governed by the parent release.

## Technical acceptance

Each gate receipt must establish all of the following.

1. The canonical request bytes, study document and locally rendered prompt match their frozen SHA-256 digests. The response reports HTTP 200 and the exact frozen model ID.
2. The server reports exactly the frozen full rendered input-token count, with no input-truncation signal in the available response metadata. These are the observable checks for full-input processing. The service’s internal handling of each input token is unobservable.
3. The response has the expected completion schema, including a single choice with string content and a recognized `stop` or `length` finish. The reported completion count is an integer within the frozen cap. Reconcile any reported total with input plus completion tokens.
4. The protected archive contains the canonical request, raw response and matching start and finish records, with call identity, attempt number, usage, stop reason and recorded hashes. A separate validation receipt records the disposition and the supporting evidence.

Apply the existing scientific scorer to report recall counts, omissions, unmatched entries, exact order, studied-probe answers, malformed outputs and output-cap stops. These outcomes are diagnostics. Technical response validity refers to the API response and its metadata. A compatible `length` finish is an output-cap diagnostic and an input-truncation signal is a technical failure. Exact ordered recall and studied-probe YES are no longer technical acceptance requirements under this amendment.

## Historical failure and release sequence

The completed 128K recall gate remains **FAILED under v1.0.0**. Preserve its original request, raw response, attempt journal, and validation receipt. Its archived HTTP status, model, canonical payload, token parity, response structure and digests are candidate evidence for the 128K recall technical path. Any acceptance under v1.0.1 must appear in a separate dated technical assessment referencing both versions and the immutable original record. The 128K recall slot must not be dispatched again.

After adoption, qualify the revised acceptance logic offline with the archived response and simulated technical failures. After separate live authorization, attempt only the three previously undispatched gates in frozen order, using their original payloads and one attempt per slot. Link the protected archive to the original run and stop on the first technical failure. Release target collection only after all four required technical paths are supported and separate explicit authorization for the 288 target calls is recorded.

This final text is pending documented adoption by Phoebe and Diya, applicable mentor review under the team’s agreed process, and corresponding account and dispatch authorization. Prior v1.0.0 approvals and dispatch permissions remain specific to that version. The existing runner still implements v1.0.0. This amendment is inactive. [Adoption record](gate_acceptance_adoption_v1.0.1.md)
