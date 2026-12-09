# Proposed final scoring specification

We propose these rules for the original 60 slots. The exact-match rule comes from our [original protocol](../protocol.md). We need to adopt this specification before collection.

## Decide whether an attempt is technically completed

Apply these rules in order. Log all observed issues even when one takes priority.

1. An unattempted slot is `MISSING`. A timeout, HTTP 429, transient network error, or HTTP 5xx is an infrastructure failure with a separate subtype. Other HTTP errors, including request rejection or authentication failure, are technical failures. None have a scored answer.
2. A successful HTTP response must parse as the expected completion object with exactly one assistant choice and valid usage metadata. Require the exact requested model ID, the exact locally rendered prompt-token count, and an integer completion-token count between zero and eight. Missing integrity fields make the result unverified. A model mismatch, token discrepancy or structurally unreadable response is a technical failure. Preserve actual reported values and pause on mismatches. A present content field with null is allowed at a normal stop. An absent content field or unexpected content type is a schema issue. Unexpected tool calls or exposed reasoning are technical anomalies to review.
3. Treat `stop` as the normal completion reason. Treat `length` as `OUTPUT LIMIT` even if the text looks correct. A filter stop, a tool stop, or an absent or unknown stop reason is a separate unscored technical disposition. If the service uses different values, review and document the mapping before experimental collection.

## Score the text

For a technically completed reply, treat null as empty and trim only outer whitespace using Python `str.strip()`. Preserve case, internal whitespace, and all other characters. Use a full-string match against the ASCII pattern `[A-Z][0-9][A-Z][0-9][A-Z][0-9]` for codes. Do not apply Unicode normalization or substitutions. Unicode recognized by `str.strip()` is allowed only as outer whitespace. Full-width letters or digits, lookalikes, zero-width characters, unexpected punctuation, partial codes, explanations, and lowercase codes fail the format check.

| Trimmed reply | Present query | Absent query |
| --- | --- | --- |
| Exact expected code | CORRECT | FALSE ALARM if the reply is a code |
| Exact `NOT FOUND` | MISS | CORRECT |
| Any other well-formed code | WRONG CODE | FALSE ALARM |
| Null, empty, or whitespace only | EMPTY | EMPTY |
| Other nonempty text | INVALID FORMAT | INVALID FORMAT |

Absent calls have no expected code. Within false alarms, flag an exact copy of the inserted record's code. Keep these flags separate from the general false-alarm count.

## Retries and duplicate attempts

Use at most one identical retry per slot, only after a timeout, HTTP 429, transient transport error or HTTP 5xx. Honor any service wait instruction and the approved rate cap. Record the payload hash, attempt order, timing, error or raw response, and disposition. Never retry an answer because it is wrong, empty, malformed, or output-limited. Pause on persistent service failures, unexpected model or usage mismatch, authentication errors, or systemic request rejection.

The collector records a timeout when the local deadline expires. A late reply to that timed-out attempt is retained and flagged, and cannot replace the terminal response. For unexpected duplicates, select the first non-retryable disposition in the recorded attempt sequence, with ties resolved by the attempt number assigned before dispatch. Once that terminal disposition is recorded, quarantine additional responses from scoring, flag the duplicate, and retain its raw evidence. An exhausted retry leaves an infrastructure failure. Keep one terminal disposition per slot.

## Denominators

Report planned slots, attempted slots, actual attempts, technically completed replies, well-formed replies, exact successes, and all error categories by condition. Accuracy among technically completed replies is exact successes divided by technically completed replies. MISS, WRONG CODE, FALSE ALARM, EMPTY, and INVALID FORMAT contribute to that denominator as incorrect. Infrastructure, integrity, output limit, abnormal stop and missing outcomes stay outside that denominator. Accuracy is unavailable if that denominator is zero.

Also show exact successes over **all planned slots**, with separate reasons why any slots did not yield a correct scored answer. An API failure reduces this planned-slot yield and remains explicitly labeled as infrastructure. Show present and absent results separately. For paired contrasts use only blocks with scored technical completions for all terms of that contrast, count empty and malformed as incorrect, and show which pairs are missing.
