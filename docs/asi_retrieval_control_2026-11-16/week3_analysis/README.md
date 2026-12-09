# ASI Week 3 retrieval-control readiness

Reviewed November 17, 2026, ahead of the November 30–December 6 work window.

**Status: awaiting documented approval and collection.** The available records verify 60 planned calls and contain no completed calls, saved requests as transmitted, raw model responses, or attempt logs for this baseline. The protocol marks the design as proposed. No approval from Diya or Dr. Johnson for this specific baseline was found in the available project records. The status check covered the local project files, registered checkouts and local Git history. The earlier DRM runs and approvals for other protocols do not establish collection or approval for these controls.

## Short version

We want to see whether an AI can find a short code hidden near the start, middle, or end of a long page of random digits. We also ask about a label that was never put on the page to see whether the AI answers `NOT FOUND` or gives a code anyway. We checked the planned materials offline. We still need approval and saved model replies before we can tell how well the AI did.

## Design and evidence for Dr. Johnson

The question is whether Nemotron 3.5 Lightning can recover an exact code from long digit-filled documents, whether recovery varies by record position or document length, and whether it returns a code for an absent label. The [protocol](../protocol.md) fixes two document lengths (128,000 and 512,000 tokens), five opening-record positions (10%, 30%, 50%, 70%, 90%), and three paired seed blocks per length and position. Each of the 30 documents has one inserted record and two standalone prompts using the same document bytes. The prompt asks either for the inserted record's code or for a format-matched absent label. The expected answers are the exact inserted code and `NOT FOUND`, respectively.

| Document length | Planned documents | Planned present calls | Planned absent calls | Verified completed calls |
| ---: | ---: | ---: | ---: | ---: |
| 128,000 | 15 | 15 | 15 | 0 |
| 512,000 | 15 | 15 | 15 | 0 |
| Total | 30 | 30 | 30 | 0 |

Each length and position has three planned trials of each query type, one per seed. Attempt totals, retries, infrastructure failures, and invalid responses are unknown because there are no attempt records for these trials. The planned call IDs cannot be reconciled against submitted attempts or terminal outcomes yet.

## Offline verification

The [original validator](../validate_controls.py) completed with Python 3.12.14, tokenizers 0.22.2, and Jinja2 3.1.6. The [document manifest](../document_manifest.csv), [trial matrix](../proposed_trials.csv), [candidate list](../candidates.csv), [archived document audit](../archived_documents_audit.csv), and [collision receipt](../offline_audit.json) matched byte for byte. An additional check independently hashed all 30 materialized documents, checked the exact recorded character span and uniqueness of the positive record, and verified absence of each negative label and withheld code. It reconciled all 60 unique proposed slots with the full factorial design and document hashes, labels, and expected answers.

The replay checked exact document token lengths and record offsets with the pinned tokenizer and reproduced all 60 proposed payload and rendered prompt hashes. Full rendered counts were 128,101 or 512,101 tokens with an eight-token output reserve. We also reproduced zero detected lexical collisions across the recorded scope of 26,767 normalized vocabulary terms and 675 references to 165 distinct historical documents. These checks cover the proposed inputs. Actual transmitted prompts, hosted token counts, returned model IDs, decoding behavior, and raw response validity await collection.

## Outcome status

At 10%, 30%, 50%, 70%, and 90% for both lengths, exact-code accuracy and `NOT FOUND` accuracy are unavailable. There are zero verified completed calls in every cell, so there is no observed accuracy denominator. Positive misses and negative false alarms, including returns of the inserted distractor code, cannot be counted. There is no observed 128K–512K difference and the lost-in-the-middle hypothesis is untested. Outcome tables and figures are deferred until there are audited responses.

## Implications and limitations

The offline evidence establishes that the proposed documents and messages can be constructed and checked locally. After collection, exact-code hits would demonstrate literal retrieval under the tested conditions. Misses could indicate difficulty with the lookup, and codes returned for absent labels could reveal an erroneous association with the inserted record or another code. Depth and distance from the final query vary together at fixed length. The record tags, query wording, or code format could also affect performance.

Three seed blocks per length and position give limited precision, and the same code identity is reused within each seed across conditions. Treat individual seeds and paired contrasts as descriptive evidence. Seeded random digits are artificial, and hosted generation may vary even with temperature zero and a fixed decoding seed.

In the earlier [digits-only DRM benchmark](../../../results/nvidia_lightning_digits_only/README.md), absent critical lures drew 0/9 false YES responses at 128K and 8/9 at 512K, with 9/9 studied probes recognized at both lengths. This motivates checking whether literal retrieval also becomes harder. Code lookup and semantic word recognition use different documents, prompts, and response formats. Successful lookup would leave semantic explanations for the DRM errors open. Failed lookup would leave the contribution of context length uncertain. Neither outcome identifies the model's internal memory mechanism or establishes the cause of the earlier errors.

## Completion and next steps

| Phoebe's Week 3 task | Status |
| --- | --- |
| Independently inspect raw prompts and responses | Pending saved requests, responses, and attempt records. Offline stimulus and prompt checks are preparatory. |
| Analyze retrieval accuracy by position | Pending auditable outcomes for both conditions. |
| Summarize what the controls establish and their limitations | Readiness and limitations documented. The outcome-based summary remains pending. |

1. Obtain documented approval from Diya and Dr. Johnson for the proposed 60-call baseline before collection. The optional matched DRM follow-up would require its own approval if pursued.
2. After approval, collect or obtain the full archive. Preserve each actual request, complete raw response, returned model ID, server token usage, finish reason, settings and per-attempt records tied to the planned call ID. Record request order and batching, and keep retries tied to the original payload.
3. Audit against the frozen manifests and apply the protocol's integrity and output-limit checks before scoring. Trim only outer whitespace, then use exact-code or exact `NOT FOUND` scoring. Keep malformed technically valid replies in the accuracy denominator as incorrect. Report planned, attempted, technically valid, well-formed and correct counts, as well as exact success over all planned calls. Reconcile each slot with its attempts and terminal disposition.
4. Report hits, misses, exact abstentions, false codes, invalid responses and infrastructure failures by length, position and seed. Plot positive accuracy by position with separate lines by length, and negative false alarms by length. Show both edges individually, compare their mean with 50% within each seed and length, and report paired 512K minus 128K differences at fixed depths and differences in the edge–middle contrasts. For absent queries, position refers to the inserted distractor. Show missing pairs and interpret the pattern descriptively.
