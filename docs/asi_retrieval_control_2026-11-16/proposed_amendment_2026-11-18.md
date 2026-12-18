# Proposed ASI retrieval-control amendment

**November 18, 2026 · For Diya and Dr. Johnson to review**

Keep the [original protocol](protocol.md), [60-call matrix](proposed_trials.csv), and [validated materials](offline_audit.json) as the reference baseline. The recommended minimum is to settle the scoring and retry rules and agree on the scope of the claims before collection. This keeps all 60 planned payloads and their order. The optional modules below answer specific additional questions using separate trial IDs and manifests. Each module can be approved independently.

## Decision summary

| Proposed improvement | Problem addressed | Essential before the baseline? | Extra planned calls | Comparison with the original 60 |
| --- | --- | --- | ---: | --- |
| Freeze response classifications and retry rules | Ambiguous denominators, inconsistent treatment of failures and outcome-dependent retries | Yes | 0 | Same payloads and exact-match scoring. Classifications are more explicit. |
| Limit the claims and report all three seed blocks | Three seeds and repeated identities give coarse estimates and weak generalization | Yes | 0 | Same cells and endpoints, with counts and missing pairs shown. |
| Reverse label roles at 50% for both lengths | Label identity is fixed to presence or absence | Optional for the baseline. Needed before claiming the finding holds when these labels swap roles. | 12 | Paired with six original documents at the same lengths, depths and seeds. Stimulus identities change for the role reversal. |
| Add a second record at 50% for both lengths | Copying the sole visible code can pass the present query | Optional for the baseline. Needed for a direct test of choice between visible codes. | 12 | Keeps the original target and position. Results measure selection with an added competitor. |
| Add a matched-distance placement at 512K | Relative depth, absolute length, and distance to the query move together | Optional for the baseline. Needed for a direct matched-distance comparison. | 6 | Same end-query template and seed blocks. Adds one off-grid position. |
| Add one independent seed block | Three blocks give little information about variation across fillers and identities | Optional | 20 | Repeats the full grid in a fourth block. Keep the original three-block result visible. |

Baseline plus the role-swap and two-record modules would be **84 planned calls**. Adding the matched-distance module would make **90**, and adding the fourth seed as well would make **110**. These are budgets before retries. The 60-call baseline alone is suitable for a descriptive check of this exact one-record setup.

## Required before baseline collection

### Freeze technical and scoring decisions

Retain the original exact-match rule and take the following steps in order.

1. **Check the attempt record.** Save the planned call ID, attempt number, exact request and hash, response or error body, timestamps, returned model ID, prompt-token usage, and finish reason. Verify the payload against the baseline matrix. Require the intended model identifier and matching full prompt-token count. Document any accepted model aliases or usage-field mappings before collection. Classify missing integrity metadata as unverified and mismatches as technical failures. Keep either outside the technically valid denominator.
2. **Classify the stop.** A verified response with a normal completion stop proceeds to scoring. A length-limit stop is an output-limited result even if the visible text matches the expected answer. Filtered responses, unknown or missing finish reasons, and structurally unreadable response objects receive separate unscored technical dispositions. Freeze the mapping from service finish reasons to these categories before collection.
3. **Score the text.** Trim outer whitespace. On a technically valid normal completion, null or empty assistant content counts as an empty incorrect reply when the response otherwise has the expected structure. A nonempty string outside the allowed formats counts as malformed and incorrect. A well-formed present reply is a hit only if it matches the inserted code. Track false absence and other codes separately. A well-formed absent reply is correct only if it is exactly `NOT FOUND`. Track false codes and flag returns of the visible distractor code separately. Keep empty, malformed, output-limited, and infrastructure counts visible.
4. **Retry transient infrastructure failures only.** Allow at most one identical retry for a timeout, transient network failure, HTTP 429 or HTTP 5xx. Respect any wait specified by the service and the approved rate limits. Keep the original attempt record even if the retry succeeds. A local timeout with uncertain server execution is an infrastructure failure for that attempt. Use idempotency support if available and retain any late reply as supplementary evidence. Empty, malformed, wrong, or output-limited answers are terminal for the planned call. Pause collection for persistent failures or an unexpected model or token-count mismatch and document the disposition before resuming.
5. **Reconcile every planned slot.** A terminal response is the first attempt that receives a terminal disposition in the collection log. After the allowed retry is exhausted, an unresolved infrastructure failure is terminal. List unattempted slots explicitly. Report planned slots, attempted slots, total attempts, technically valid replies, well-formed replies and correct replies. Give accuracy as correct over technically valid completions and also report exact success over planned slots. Show unavailable accuracy when the valid denominator is zero. Calculate paired contrasts only for seeds with technically valid replies in all cells used by that contrast and report missing pairs. Allow at most 60 additional attempts if every baseline slot needs its permitted retry. This ceiling is separate from the planned trial count.

### Limit the claims before looking at outcomes

Use the three seed blocks as the units for the position and length contrasts. Report counts and block-level outcomes and keep the two edge positions visible alongside their average. One reply changes a cell with three valid trials by 33 percentage points. Avoid treating 60 calls as 60 independent replications or treating a perfect run as evidence that position never matters. Describe absent-call position as the position of the visible distractor. Discuss the DRM connection as a separate behavioral comparison because one tagged code in digits and semantic recognition among studied words place different demands on the model.

## Optional targeted comparisons

### Swap the label roles · 12 calls

At 50% for each length and each original seed, create one derivative document with that seed's previously absent label and its assigned code as the sole record. Ask for the newly present label and for the formerly present label in separate calls. The original and swapped documents then give each label one present trial and one absent trial per matched cell. Preserve filler streams and recheck exact document length, record start, and prompt counts. The six new documents require two calls each. This checks role sensitivity in the middle only, and because the code travels with its label, it cannot isolate label difficulty from code-copy difficulty.

### Require selection between two visible codes · 12 calls

At 50% for each length and original seed, retain the original record and add one screened reserve label and code fixed within each seed. Put the competitor immediately before the original record in some cells and immediately after in others, using a fixed schedule with three cells per order and opposite orders across lengths for each seed. Replace filler and retune it so the original record start and total token count stay fixed. Ask for each visible label separately using the original prompt. This yields six two-record documents and two present calls per document. Report exact matches and selection of the other code, broken out by record order. This checks whether the model changes its answer with the label on the same document. Competitor order varies with length within a seed, so use this module for within-document selection and report order descriptively. It adds no new absent-query trials.

### Match distance to the final query · 6 calls

Use the original 128K/70% placement as the anchor, with roughly 38,400 document tokens following the record opening. At 512K, place the record near 92.5% and retune to the same token distance from the record opening to the first token covering the query label in the rendered prompt. Verify that match for both query types before collection. If an exact match cannot be built for both, document the measured gaps and return the choice to reviewers before collection. Use the same three seeds and ask both questions, for six calls. Compare with the original 128K/70% anchor and the original 512K placements. This holds one distance constant across lengths while relative depth and preceding filler still differ. It can test whether a difference persists at that distance, with limited ability to identify a mechanism.

### Add one independent block · 20 calls

If the reviewers want more replication across the entire grid, preselect one new filler seed and two screened label/code pairs before collection. Generate all two lengths by five positions and run both queries per document. Use the original single-record layout and the same scoring. Report the fourth block separately and show the four-block summary alongside the original three-block summary. One extra block improves coverage modestly and does not separate code identity from filler seed. Repeating an identical payload can check service variability, but would not count as an independent seed.

## Materials and validation

For any selected module, build separate derivative manifests and payload hashes. Before collection, check expected labels and codes, uniqueness and absence as applicable, exact record locations, document and rendered token counts, and output-budget fit. Check separately that the collector records the required metadata and applies the frozen scoring and retry rules using simulated responses. The original validator remains evidence for the original baseline. This amendment proposes the additional checks and does not supply validated derivatives.
