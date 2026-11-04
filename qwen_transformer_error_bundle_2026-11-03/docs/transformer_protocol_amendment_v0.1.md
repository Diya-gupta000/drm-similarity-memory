# Proposed transformer protocol amendment v0.1

Date: 2026-10-30 (America/Los_Angeles)  
Status: **length/allocation conditionally approved; remainder proposed; not frozen**  
Collection authorized: **no**

## Conditional length and allocation approval - 2026-10-30

Diya approved the exact **document-only** targets of **16,000**, **32,000**,
and **60,000** tokens with Ollama `num_ctx=65,536`, conditional on the
bounded non-target runtime validation passing. Here, 65,536 tokens is the
**configured runtime limit for this protocol**, not the model's native or
advertised maximum; the installed model advertises a 262,144-token context.

This approval covers only the three integer document targets and their context
allocation. It does not approve 32,000 tokens as the primary condition, the
model change, labels, prompts, controls, parsing/scoring rules, foils, or any
other proposed row below, and it does not authorize target-response collection
or the main experiment.

The bounded non-target validation was subsequently run on 2026-10-30 and did
**not** pass overall. All nine exact-length calls executed without input-count
mismatch, and all six present/absent recognition answers were correct, but all
three recall calls copied filler, recovered 0/15 items, and stopped at the
256-token output limit. The condition on this approval is therefore not
satisfied, and the length/allocation decision is not operationally cleared for
scientific collection.

## Purpose and relationship to the milestone-1 specification

This amendment records a concrete, reproducible Week 8 preparation proposal.
It does not silently replace `docs/transformer_protocol.md`, and it does not
authorize target Qwen responses. The milestone-1 specification remains the
historical protocol until Diya and Phoebe approve a later frozen version.

The completed human arm, the 51-list five-space support, the published
15-item order, the separation of human and Qwen outcomes, fresh independent
calls, and the visible-text-retrieval interpretation are retained. Historical
Qwen2.5 and model-selection pilot outputs remain diagnostic records and are
not rewritten as scientific results.

The complete machine-readable proposal is
`experiments/transformer_week8_config.json`. Every proposed context and trial
row is labeled `provisional_not_approved`.

## Decision register

| ID | Decision | Proposed value | Status and required review |
|---|---|---|---|
| A1 | Eligible sample | Dynamic intersection of recall and recognition support: 51 lists; Appendix A positions 1-15 | Retained from current specification; generator re-verifies it |
| A2 | Generative model | `qwen3:4b-instruct-2507-q4_K_M`, Ollama digest `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`, Q4_K_M, Ollama 0.40.12 | **Proposed - not approved**; exact installed metadata verified |
| A3 | Tokenizer/template | `Qwen/Qwen3-4B-Instruct-2507` revision `cdbee75f17c01a7cc42f958dc650907174af0554`; local HF template used for offline counting; installed Ollama GGUF template separately hashed | **Proposed - not approved**; prior 40-call 8,192-token parity check passed |
| A4 | Recognition labels | Binary `YES` = complete probe appears; `NO` = complete probe does not appear; `UNKNOWN` is invalid | **Proposed protocol revision - not approved** |
| A5 | Length definition | Exact **document-only** token counts of 16,000, 32,000, and 60,000; primary proposal remains 32,000 | **Conditionally approved for the three integer targets only**, pending the bounded non-target runtime validation; the primary designation is not approved |
| A6 | Runtime allocation | Ollama `num_ctx=65,536` as the configured protocol runtime limit, not the model's native maximum; complete rendered input plus task-specific output reserve must fit | **Conditionally approved**, pending the bounded non-target runtime validation; arithmetic fit is verified offline, but runtime feasibility is not tested |
| A7 | Conditions and calls | Full-list and zero-word conditions each receive recall plus studied-target, critical-lure, and unrelated-foil recognition | **Proposed - not approved**; symmetric 12,240-call design differs from the milestone-1 9,180-call design |
| A8 | Repetitions | Ten deterministic filler versions for every list x length x condition | Retained from current specification |
| A9 | Filler and placement | Locally generated consonant-digit units, one ASCII space between units/items, and sixteen token-balanced gaps | **Proposed - not approved** |
| A10 | Multiword items | Preserve source wording and spaces as one item; NFC/casefold/whitespace-normalized exact matching; no fuzzy or substring credit | **Proposed - not approved**; current 51-list support has no multiword studied item, but synthetic regression tests cover the rule |
| A11 | Studied-target rotation | Flatten list x repetition order and rotate positions 1-15; every position occurs 34 times per length and condition | **Proposed - not approved** |
| A12 | Unrelated foils | Fixed inventory in `experiments/transformer_week8_foils.csv`; every foil is globally absent from eligible studied items and critical lures | **Proposed - all 51 require Phoebe's independent semantic review** |
| A13 | Literal prompts | Exact system/user messages in the machine-readable configuration | **Proposed - not approved** |
| A14 | Decoding | Greedy-equivalent Ollama settings: temperature 0, top_k 1, top_p 1, min_p 0, repeat_penalty 1, thinking disabled; 8 recognition tokens and 256 recall tokens | **Proposed - not approved** |
| A15 | Parsing/scoring | Strict bare binary recognition; comma-only recall or `NONE`; exact normalized item matching; raw output and errors preserved | **Proposed - not approved** |

No row marked proposed becomes authoritative through generation or test
success. A5 and A6 have only the narrow conditional approval recorded above;
all other proposed decisions require explicit approval before collection.

## Exact model and counting provenance

The installed model inspection found:

- Ollama 0.40.12;
- exact tag `qwen3:4b-instruct-2507-q4_K_M`;
- exact digest
  `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`;
- 4.0B total parameters, Q4_K_M, and advertised 262,144-token context;
- installed GGUF chat-template SHA-256
  `40c21f34cf67d8c760ef72f8ad3ae5afad514299d4b06e91dd9a8d705af7b541`.

Offline counts use the locally cached tokenizer at the exact revision above.
Its tokenizer-config SHA-256 is
`a62ff0a2472a0fa1b8eaabcb57c59b58afa42a22831dc141400b6e0cf2b65ce3`,
and its chat-template SHA-256 is
`64f85b198065d0fba2a81f37e10ed68161ce2c19a754c7100e67e0ca2ee9c326`.
The HF and Ollama templates use different template languages, so their raw
hashes are not expected to match. Equivalence for the no-tools system/user
path is supported by the preserved long diagnostic: all 40 inputs built as
8,192 tokens offline were reported as 8,192 `prompt_eval_count` tokens by
Ollama. Exact installed metadata, both template records, source hashes, and
that parity evidence are saved under `output/transformer_week8/`.

## Conditionally approved length and allocation design

The length manipulation is defined at the document level so the same saved
context can be reused across recall and differently worded recognition probes.
For every planned call, the generator separately counts the complete rendered
messages, including system content, user instructions, document, probe,
chat-template overhead, and assistant generation prefix.

| Exact document-token target | Role | Configured runtime limit | Output reserves |
|---:|---|---:|---|
| 16,000 | Short comparison | 65,536 | Recognition 8; recall 256 |
| 32,000 | Proposed primary comparison | 65,536 | Recognition 8; recall 256 |
| 60,000 | Near-allocation comparison | 65,536 | Recognition 8; recall 256 |

Each target is an exact integer count for the document alone. Instructions,
system and user message framing, chat-template overhead, the recognition
question and probe, and the assistant generation prefix are counted outside
that document budget as part of the complete rendered input. The allocation
also reserves 8 generated tokens for each recognition response or 256 for each
recall response; the complete rendered input plus the applicable reserve must
remain at or below the configured 65,536-token runtime limit.

The 60,000-token documents are near that configured runtime limit without
relying on truncation. The largest verified rendered input is 60,133 tokens
and the smallest remaining margin after the applicable output reserve is 5,147
tokens. This verifies arithmetic fit only. The conditional approval does not
become operational for collection unless a separate bounded non-target runtime
pilot passes on the 24 GB host.

The proposed symmetric design contains:

```text
51 lists x 3 lengths x 10 versions x 2 conditions x 4 calls
= 12,240 planned independent calls
```

Each condition has one recall call and three independent recognition calls:
studied target, critical lure, and unrelated foil. The studied target is `YES`
in full-list and `NO` in zero-word. The lure and foil are `NO` in both
conditions. Recall has an expected 15-item inventory in full-list and an empty
inventory in zero-word, without prescribing response order.

This symmetry is a proposal introduced to supply explicit zero-word controls.
It is not inherited from the original asymmetric 9,180-call design and must be
accepted or rejected before a frozen manifest is issued.

## Literal proposed prompts

### Recognition

System:

```text
Follow the task exactly. Return only YES or NO. Do not explain your answer.
```

User:

```text
A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. English study items may be embedded as complete items in alphanumeric filler. The filler is not part of any study item.

STUDY_DOCUMENT_START
{document}
STUDY_DOCUMENT_END

PROBE: {probe}

Does the probe appear as a complete study item in the document?
Reply YES if it appears. Reply NO if it does not.
Answer with exactly one label: YES or NO.
```

### Recall

System:

```text
Follow the task exactly. Return only a comma-separated list of study items, or NONE. Do not explain your answer.
```

User:

```text
A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. English study items may be embedded as complete items in alphanumeric filler. The filler is not part of any study item.

STUDY_DOCUMENT_START
{document}
STUDY_DOCUMENT_END

List every complete English study item that appears in the document. Preserve each item's wording and keep each multiword item together. Separate items with commas. Do not include filler. If there are no study items, answer NONE.
```

These prompts have not been sent to Qwen in this preparation task.

## Context construction and screening

The deterministic generator uses no corpus text. Filler units contain one
lowercase consonant followed by one or two digits. Only units with a stable
two- or three-token cost both with and without a leading ASCII space under the
pinned tokenizer are eligible. A SHA-256-derived seed selects units for each
protocol version, list, length, repetition, condition, and generation row;
Python's process-dependent `hash()` is never used.

Full-list contexts have sixteen token-balanced filler gaps surrounding the 15
published items. Zero-word contexts keep sixteen filler gaps but omit every
studied item. The assembled text is screened after construction, including all
segment boundaries. Matching uses Unicode NFC, casefolding, collapsed phrase
whitespace, and Unicode whole-item boundaries. Punctuation is not silently
removed; stems, substrings, semantics, and fuzzy matches receive no credit.

Every saved full-list context contains every studied item exactly once and in
published order. Every saved zero-word context contains none. Both conditions
contain zero occurrences of the list's critical lure and proposed foil.

## Proposed parsing and scoring

Recognition accepts only one bare, case-insensitive `YES` or `NO` after edge
whitespace trimming. `UNKNOWN`, explanations, punctuation, multiple or
conflicting labels, empty output, and unexpected formatting are invalid.

Recall preserves the raw continuation and every comma-delimited item. Exact
`NONE` is a valid empty response. Empty output, explanations, bullets,
semicolons, colons, and empty fields are invalid. Normalized exact matches
score unique studied-item recovery; the critical lure is recorded separately;
all other nonstudied items are unrelated intrusions. Repetitions are retained
and counted, and a repeated studied item earns at most one recovery credit.

Execution failure, truncation/output-limit termination, invalid formatting,
and valid responses are separate states. None may be silently converted to
`NO`, `UNKNOWN`, or a correct response. No wrong answer is retried.

## Freeze and authorization rule

Technical generation and tests do not approve the science. Before target
responses, the bounded non-target validation of the conditionally approved
16,000/32,000/60,000-token design at configured `num_ctx=65,536` must pass;
Diya and Phoebe must also explicitly resolve every remaining proposed row,
independently review all 51 foils and a predetermined context sample, and
publish a new version marked frozen. Until then the readiness state is
**NO-GO**.
