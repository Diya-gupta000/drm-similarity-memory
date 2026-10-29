# Final approval preparation and document integration audit

**Proposal ready for joint scientific review; no decisions approved or frozen.**
**Actual Qwen-tokenizer document validation BLOCKED; Week 7 pilot NOT READY.**

## Deliverables

- [Scientific approval sheet](scientific_approval_sheet.md): nine scientific
  decisions plus all 51 assignments, with separate blank approval checkbox and
  notes for Phoebe and Diya on every item (120 blank checkboxes total). It includes
  every lure, length/Zipf gap, maximum/mean cosine and lexical concern; full studied
  words and full precision remain in the checksum-linked provisional CSV.
- [Integration report](integration_report.json): machine-readable before/after,
  inspected resources, explicit actual-Qwen blockers and mock-only scope.
- [Mock integration evidence](mock_document_preparation_checks.json): 18 deterministic
  character-tokenizer fixtures, not experimental documents or Qwen token counts.
- [Tests](focused_tests.txt), [reproduction](reproducibility.json) and
  [file inventory](file_manifest.json): commands, scope, hashes and exact files.

## Validator integration review

Exclusion-policy sources for the approval decision:
[base lexical exclusions](../foil_lexical_exclusions.json) and
[proposed refinement exclusions](../sensitivity_lexical_exclusions.json).

Before this session, `experiments/transformer_comparison.py` contained only a
placeholder docstring. There was no document generator or call to the standalone
validator. We did not find an existing hidden natural-filler generator to certify.

The transformer entry point now exposes `prepare_documents`, which delegates to
`tools/prepare_transformer_documents.py::prepare_batch`. Every prepared record
must go through `prepare_document`, which directly invokes the existing lexical
validator. A batch returns only when every requested cell succeeds; it rejects
duplicate cells and empty batches. There is no model loading, inference API or
response collection. Actual natural filler/placement generation remains a supplied
callback, not an invented or approved corpus/placement rule.

The mandatory preparation path checks:

1. The complete final supplied document against global original studied words,
   lures and all provisional foils, with only the current list's exact 15 trusted
   published-order insertion spans exempt. Zero-word has no exemptions.
2. Exact 512/2,048/4,096 **document-only** token counts using supplied tokenizer
   `encode(..., add_special_tokens=False)`, and exact decode equality. It never
   silently crops, pads or guesses a character-to-token conversion.
3. The exact decoded document again against the lexical gate with the trusted
   spans. Missing, reordered, merged, truncated, duplicate or untracked studied
   occurrences are rejected. If decoding changes text or offsets, it fails.
4. The full-list allocation of recall/studied-target/lure/foil calls and the
   zero-word allocation of lure/foil calls. Wording and studied-target choice are
   supplied for review, not automatically claimed to be scientifically correct.
5. Every supplied complete chat prompt, with `add_generation_prompt=True`, exact
   document occurrence once, consistent chat-template tokenization/decoding and
   unchanged prompt text. The token count comes from the chat template itself;
   no duplicate special-token addition is assumed.
6. A positive explicit per-call `max_new_tokens` reservation, and
   `prompt_tokens + max_new_tokens <= context_window`. No default real-Qwen context
   limit or generation budget is invented. Every returned call includes counts
   and remaining capacity, ready for audit before a future response runner exists.
7. Deterministic retry seeds using root seed/list/condition/length/version/attempt,
   detailed lexical/token/prompt-capacity errors and no returned rejected document
   on exhaustion. Malformed drafts fail; missing tokenizer/factory/prompt/capacity
   inputs fail before any approved result is claimed.

The tokenizer interface follows the official
[Hugging Face chat-template API](https://huggingface.co/docs/transformers/chat_templating).
Its use is mock-tested here, not tested with installed Qwen assets. Prompt/probe
questions are outside the document; the global document-only ban must not be
misrepresented as a ban on intentional recognition probes in questions.

### Multiword and token-boundary scope

All 51 matched study lists have single-token entries. The original excluded lists'
multiword items (for example United States and Air Force) and their components
remain globally protected. Tests reject case/whitespace/hyphen-separated forms,
cross-assembly phrases, whole-token accidental appearances, possessives and known
ebook spelling aliases, while allowing unrelated tokens merely containing a
protected substring. No original phrase was split to expand the scientific sample.
Intentional multiword-study-list insertion support is not certified; adding those
excluded lists would require separate coverage and span-exemption work.

## Actual document-generation validation: blocked, not passed

The project Python and bundled Python lack `transformers`, `tokenizers` and
`torch`. The repository has no Qwen tokenizer assets, `HF_HOME` is unset in the
inspected runtime, and the default Hugging Face hub cache is absent. The existing
`data/transformer` vectors describe the human arm's bare DistilBERT representation,
not a generative Qwen tokenizer. No alternate pinned local tokenizer was supplied.

Additional missing inputs are a selected/implemented natural filler source and
placement factory, finalized prompt wording/studied-target rotation, pinned model/
tokenizer revision, verified context limit and per-call generation reservations.
We did not download assets, invent these scientific settings, or substitute a
test tokenizer for the requested actual-Qwen validation.

| Actual-Qwen sample check | Result |
|---|---|
| Exact tokenizer lengths at 512/2,048/4,096 | BLOCKED / NOT RUN |
| Published study order and exactly 15 intentional entries after actual decoding | BLOCKED / NOT RUN |
| Actual document lure/foil/study contamination | BLOCKED / NOT RUN |
| Actual zero-word controls | BLOCKED / NOT RUN |
| Actual-tokenizer repeated-seed identity | BLOCKED / NOT RUN |
| Complete Qwen chat-prompt counts and reserved capacity | BLOCKED / NOT RUN |

**Zero actual Qwen documents and zero responses were produced.** The code-level
integration is implemented and mock-tested; end-to-end operational integration
is incomplete until the missing inputs are supplied and real-tokenizer tests pass.

## Focused tests and reproducibility

The 18 mock fixtures cover Long, Man and Slow × full/zero × all three lengths.
They use an explicitly named character tokenizer; counts and the fixture context
limit/reservation are **not** recommended experimental settings. Each fixture is
prepared twice and its complete data result matches exactly. Extra tests inject
global studied words, lures, foils, multiword phrases, missing spans, wrong length,
decode changes, duplicated documents, truncated chat templates, wrong call
allocation, missing resources and context overflow. Retry success/exhaustion and
error logs are tested without responses.

All **94 focused tests passed**. The new approval sheet and both mock/resource reports reproduce byte-for-byte
across complete rebuilds. Earlier 62-test/four-artifact evidence is preserved.
See `focused_tests.txt` for the final combined test count; no mock check is recorded
as an actual-tokenizer pass.

## Protocol comparison and decisions still needed

The research plan and transformer protocol review agree on 51 matched lists,
15-word versus zero-word, 512/2,048/4,096 document tokens and ten filler versions.
There are 1,530 documents per condition: full-list 1 recall + 3 recognition calls
gives 6,120; zero-word 2 recognition gives 3,060; total **9,180 calls**. The current
human `models/SPEC.md` agrees on matched support/15 contributions but is not a Qwen
behavioral spec. The separate latest revised ASI schedule is still unavailable;
no older schedule is treated as authoritative. Documentation agreement is not
implementation/actual-tokenizer validation.

Phoebe and Diya still need to decide the proposed uniform ±1.00 frequency rule,
four numerical thresholds, lexical exclusions, common shortenings (app/blog/ebook),
all 51 individual assignments and remaining document-generation settings. Both
reviewers' fields remain blank. Obtain/pin the actual assets, implement/provide
the reviewed filler/placement and prompts, and validate an actual deterministic
sample including complete-prompt capacity before the pilot. Freezing requires
explicit decisions and an approved artifact/checksum, not this preparation step.

**Week 6 incomplete; Week 7 pilot not ready.** No frozen human datasets/results,
existing foil assignments or screening policies were changed; no Qwen experiments,
commits, pushes, branch switches or Git-history changes occurred.
