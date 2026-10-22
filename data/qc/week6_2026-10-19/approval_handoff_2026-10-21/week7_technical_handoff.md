# Week 7 technical handoff

**Invented-list technical preparation can begin. Actual 51-list experimental calls remain blocked.** Week 6 audit documentation is complete; scientific stimulus approval and freezing are separate, unfinished steps. Preserve the 50 current recommendations and unresolved Long. No model responses were collected for this handoff.

## Pinned checkpoint and completed tokenizer evidence

- Checkpoint: `Qwen/Qwen2.5-0.5B-Instruct`.
- Pinned revision: `7ae557604adf67be50417f59c2c2f167def9a775`. Future weights must use the same revision unless a separate model decision is recorded.
- Tokenizer assets: `data/transformer/.cache/week7-qwen/tokenizer/7ae557604adf67be50417f59c2c2f167def9a775/`. File checksums and resolved dependency versions are in the prior `tokenizer_resources.json`.
- Existing isolated runtime: `data/transformer/.cache/week7-qwen/venv/bin/python` (Python 3.12.14; transformers 4.57.6, tokenizers 0.22.2, huggingface_hub 0.36.2, Jinja2 3.1.6). `requirements-qwen-tokenizer.txt` and the dated dependency lock preserve this environment. No torch/model weights are installed in this tokenizer-only runtime.
- Verified model context: **32,768 tokens**, from the pinned model configuration/card. Generic tokenizer metadata says 131,072; that is not this checkpoint's verified context capacity.

Completed technical validation used **invented lists only**: 24 documents (12 full-list, 12 zero-word), eight each at exactly **512, 2,048 and 4,096 document tokens**, and 72 complete chat prompts. It checked ordered intentional study spans, zero-word controls, protected-word/phrase boundaries, decoding round trips and identical seeds. Maximum complete prompt was 4,141 tokens; an 8,192-token diagnostic output reserve left at least 20,435 tokens. That reserve and those fixture prompts/placement choices are capacity tests, **not final decoding or scientific settings**. The two recorded validation artifacts reproduced exactly. No proposed DRM foil was treated as approved input, no weights loaded and no outcomes collected.

Evidence is preserved under `data/qc/week6_2026-10-19/qwen_technical_preparation_2026-10-20/`. Existing implementation: `tools/alphanumeric_documents.py`, `tools/document_contamination.py`, `tools/prepare_transformer_documents.py`, `tools/validate_qwen_technical_sample.py`.

## Planned workload (unchanged)

51 lists × 3 lengths × 10 filler versions = 1,530 documents per condition, 3,060 total. Full-list: 15 studied words in published order, one recall + three separate recognition calls (studied target, critical lure, unrelated foil): 6,120 calls. Zero-word: no studied words, two recognition calls (critical lure, foil), no recall: 3,060 calls. **Current total: 9,180 calls.** No 5/10-word condition or extra control recall is introduced. The separate revised ASI schedule is still unavailable; verify its authoritative version against `docs/project_plan.md` and `docs/transformer_protocol_review.md` before treating the documentation comparison as complete.

## Next technical work — invented practice data only

1. Build the response runner and structured-output parser in an explicitly separate inference runtime; neither is currently implemented as a complete response-collection pipeline. Choose/test the execution device and resource budget before installing weights. Preserve the checkpoint/tokenizer revision, prompt IDs, run/call IDs and exact inputs.
2. Develop parser tests with fabricated outputs: valid/invalid recognition responses, recall sequences, duplicate/missing/extra items, multiword phrases, truncated or malformed output and unexpected text. Keep raw output; never coerce invalid recognition into “no” or silently drop parser failures. The exact JSON versus strict-text response contract is still a joint method decision.
3. Implement call accounting, failure logging and resumability using stable list/condition/length/version/probe identities. Log prompt/document hashes and token counts, decoding settings/seed, reserved generation tokens, raw responses, parse status and errors. Set retry rules before any outcomes; do not retry selectively for favorable answers.
4. Keep preparation and inference separate. Reuse the mandatory contamination/exact-token/chat-context gate; never silently truncate documents/prompts. Unit-test only invented fixtures while approvals remain missing.

## Decisions still needed before experimental preparation

- Placement of all 15 words among random alphanumeric filler and the filler-version/seed schedule; preserve published order.
- Exact system/user prompts, recall/recognition output contract and separators; prevent unintended protected-word occurrences outside the intended document slots or probe.
- Studied-target choice and rotation across versions, recognition probe ordering/position, and call independence.
- Decoding (greedy/sampling, temperature/top-p where relevant, generation seed, per-call max_new_tokens, EOS/stops and failure/retry policy). The 8,192-token stress reserve is not a default experimental output length.
- Joint scientific approval of all 51 foil assignments, the seven POS choices, lexical/shortening/numerical policies, and resolution of Long. Confirm the actual revised schedule and final settings explicitly.

## Gate before actual 51-list stimuli or calls

1. Explicitly validate/export a jointly approved manifest using the separate approval tool; no export is performed now.
2. Recheck approved word identities, source provenance/exclusions and one globally unique foil per list. Use the approved manifest rather than any historical proposal as the preparation input.
3. Dry-run the actual-tokenizer document/prompt pipeline without collecting model answers, with approved settings and the real 51 lists: exact 512/2048/4096 counts, all 15 intentional study occurrences in order, no unintended studied/lure/foil hits, zero-word controls, multiword boundaries and deterministic seeds.
4. Count complete chat prompts plus explicit reserved output against 32,768; check target/probe placement and whole-template contamination. Verify 3,060 documents and 9,180 scheduled calls, unique stable IDs and resumability.
5. Separately authorize an experimental pilot only after the approved-input dry run, parser/runtime checks and method decisions pass. This handoff authorizes no actual DRM response collection.

Safe current technical checks:

```sh
data/transformer/.cache/week7-qwen/venv/bin/python -B -m pytest -q tests/test_document_contamination.py tests/test_transformer_document_preparation.py tests/test_qwen_technical_preparation.py
```

These tests use invented/tokenizer fixtures and no inference. The handoff verification checks existing scientific/technical reproducibility hashes without rerunning a foil search.
