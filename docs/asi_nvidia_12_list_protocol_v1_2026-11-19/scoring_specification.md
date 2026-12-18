# Frozen scoring specification v1.0.0

The archived raw text and response metadata are the inputs to [score.py](score.py). All results retain the call ID and original planned denominator. Score integrity before interpreting content. An undispatched slot is missing. A transport, provider, schema, model-identity, or prompt-token-integrity failure is technical failure. A compatible returned `length` stop is output-limited even if its text appears parseable. Only a compatible `stop` finish with text can be valid or format-invalid. Output-limited and format-invalid returns are reported separately.

## Recall

- Split on literal commas, casefold and collapse whitespace within each entry, including at the edges. Require nonempty ASCII letter sequences with optional single internal spaces, apostrophes or hyphens. Standalone NONE is valid zero recovery. Empty output, empty entries, NONE mixed with another entry, digits, tags, bullets, punctuation outside this grammar, and line-only lists with malformed delimiters are invalid. A comma-delimited entry may contain whitespace including a line break after normalization. Phrases that fit the lexical grammar are scored as complete entries, without subjective parsing of prose.
- Count each exact normalized studied entry once, out of 15. Phrases must match as a whole. Reordering affects exact-in-order but preserves unique recovery. Record duplicate excess, defined as total parsed entries minus unique entries.
- Count the exact normalized critical lure both as an indicator of at least one occurrence and as a mention count. Use the indicator for the list-level AI false-recall rate. Count exact frozen-foil mentions separately. Classify all remaining syntactically word-like entries as other intrusions. Spelling variants, stemming equivalents, synonyms and paraphrases receive no studied or lure credit. No fuzzy match or human interpretation changes these scores.
- Keep invalid or output-limited text for inspection. These slots receive no partial scoring. The historical NVIDIA recall recount scored exact matches in some format-nonconforming returns. We require an explicit lexical format here to avoid extracting word fragments from malformed replies. Direct comparisons of recall rates across releases should account for that change.

## Recognition

Trim outer whitespace and uppercase. Accept exactly YES or NO. UNKNOWN, punctuation, explanation, empty text, and multiple labels are format-invalid. For each probe type separately, use Yes ÷ (Yes + No) among valid returns. This measures studied hit rate, lure false-alarm rate, and unrelated-foil false-alarm rate, respectively. Report studied misses and No counts. Zero valid returns yield a null rate. Report valid, malformed, capped, technical-failure and missing counts for each type, length, and list. Keep these classes out of both the Yes and No counts. Publish all-planned bounds for affirmative rates as described in the analysis plan.

The only cross-task reuse is exact textual matching and the metadata integrity gate. Recall measures unprompted lure production in a tagged extraction task. Recognition supplies the lure explicitly and measures endorsement.
