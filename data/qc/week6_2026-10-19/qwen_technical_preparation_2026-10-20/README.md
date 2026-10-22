# Actual Qwen tokenizer preparation and Week 6 handoff

**Tokenizer and random-filler technical blockers resolved for an invented-list
dry run. Scientific policies/foils remain unapproved; no experimental responses.**

## What was preserved

The completed 51-list/foil audits were not reopened. The provisional manifest,
all assignments, screening thresholds, frozen human data/results and existing
Phoebe/Diya approval sheet are unchanged. All approvals remain blank. See the
[concise scientific handoff](scientific_handoff.md); it links the original sheet.

## Tokenizer infrastructure

Existing `requirements-transformer.txt` pins transformers 4.57.6 and torch 2.8.0
for the human-arm DistilBERT cache. We left it and the project environment alone.
The new tokenizer-only runtime is isolated under the already ignored
`data/transformer/.cache/week7-qwen/venv/`, using **Python 3.12.14**.

Core versions: **transformers 4.57.6, tokenizers 0.22.2, huggingface_hub 0.36.2,
Jinja2 3.1.6**. See `tokenizer_dependencies.lock.txt` for every resolved dependency
and `requirements-qwen-tokenizer.txt` at repository root for the small bootstrap
specification. Torch, TensorFlow and Flax are not installed in this runtime.

Official repository: [Qwen/Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
Immutable revision: **7ae557604adf67be50417f59c2c2f167def9a775**.
The official model API response resolving that revision is preserved in
`official_model_metadata.json`. The acquisition tool downloads only eight explicit
tokenizer/config/license/documentation files, skips existing files and verifies
previously recorded checksums on reuse. `tokenizer_resources.json` records every
official immutable URL, SHA256, size, dependency version and acquisition-code hash.
The assets total 11,504,783 bytes and are cached separately from tracked scientific
data. No safetensors/model-weight file was downloaded or loaded.

**Context discrepancy resolved conservatively:** tokenizer metadata advertises
131,072, but this 0.5B checkpoint's model card and pinned `config.json` specify
**32,768** positions. We use 32,768, not the generic tokenizer ceiling or series-wide
headline. The model card documents up to 8,192 generation tokens; the dry run reserves
all 8,192 for every prepared prompt to stress available capacity. This is a
diagnostic reservation, not final recognition/recall generation settings.

## Reproducible random alphanumeric generation

`tools/alphanumeric_documents.py` supplies the existing mandatory preparation
gate with a deterministic factory. It draws seeded ASCII letters/digits in
whitespace-separated chunks, inserts the 15 supplied items in their declared order
into 15 slots and leaves a final filler gap. Token budgets for the earlier gaps
are approximate placement quotas, but the final **document** length is exact:
the factory finds an actual tokenizer boundary in the tail and re-encodes and
roundtrips to prove the requested count. Only filler is cut; no studied insertion
can be trimmed. The existing gate still checks exact length, spans, contamination,
decode preservation, call allocation and all complete prompt capacities.

Every factory seed is derived by the existing pipeline from root seed 20261019,
list, condition, length, version and retry attempt. Failures are rejected and
logged rather than silently relaxing counts or exclusions. The candidate placement
scheme and fixture prompt wording are recorded technical choices requiring
scientific review before a pilot; no frozen methods were changed.

## Successful actual-tokenizer validation

`tools/validate_qwen_technical_sample.py` loads **Qwen2TokenizerFast** locally,
offline and with `trust_remote_code=False`. It never loads a causal model or
calls an inference API. It constructs two invented lists, both conditions, all
three lengths and two filler versions: **24 actual-tokenizer documents**.

| Check | Result |
|---|---|
| Document-only counts | Eight documents each at exactly 512, 2,048 and 4,096 |
| Full-list examples | 12; all 15 intended items present exactly once and in order |
| Zero-word examples | 12; no protected invented study/lure/foil items |
| Whole-item/multiword behavior | Intentional phrase retained; case/whitespace/hyphen phrase contamination rejected; embedded substrings are not whole-item matches |
| Seed/version behavior | Complete identical-seed rebuilds match; both versions differ for every cell |
| Prepared prompts, no responses | 72 (four/full-list, two/zero-word) |
| Largest complete prompt | **4,141 tokens** including chat framing and generation prefix |
| Output reservation | **8,192 tokens** per diagnostic call |
| Minimum remaining context | **20,435 tokens** after prompt plus reservation |
| Reproduction | Documents JSONL and validation summary byte-identical across full reruns |

The single-word fixture has 15 ordinary invented-list words. The phrase fixture
has 15 items including one two-word entry, only to test whole-item handling; it
does not change the scientific 51-list dataset, whose entries are single-token.
The fixture policy protects its complete invented items globally. The existing
scientific policy's global original-55 phrase/component exclusions remain unchanged;
no intentional multiword scientific lists were added or approved. The successful
multiword test must not be read as clearance for expanding the frozen matched sample.

`invented_documents.jsonl` contains final document text, exact spans, seeds,
validation logs, prompt counts and prompt/token-ID hashes. `actual_tokenizer_validation.json`
contains summary counts and code/resource identity. Actual sample validation had
**no remaining failures**. Negative tests intentionally reject contamination,
insufficient filler, bad item counts and context overflow. No scientific foil
assignment was used as a finalized experimental input; no Qwen answers were generated.

## Run and reproduce

From the repository root after bootstrapping the isolated runtime:

```sh
data/transformer/.cache/week7-qwen/venv/bin/python -B -m tools.acquire_qwen_tokenizer
data/transformer/.cache/week7-qwen/venv/bin/python -B -m tools.validate_qwen_technical_sample
data/transformer/.cache/week7-qwen/venv/bin/python -B -m tools.validate_qwen_technical_sample --reproduce
```

Asset acquisition needs official-source network access only when files are absent;
generation and validation load only pinned local assets and explicitly disable
model backends/network access. No scientific generation runner is invoked.
The actual-tokenizer tests require this separate environment; a project-runtime
skip due to missing transformers is not reported as a tokenizer pass.

**67 relevant technical tests passed**, covering the new actual-tokenizer tests
and existing contamination/preparation integration tests. Earlier scientific audits
were not rerun. See `focused_tests.txt`, `reproducibility.json` and `file_manifest.json`.

## Week 7 readiness

Completed Week 6 audit work: structural/foil screens and human-review preparation,
unchanged. Newly completed technical work: pinned tokenizer infrastructure,
alphanumeric factory, exact-length invented-list validation, whole-item checks,
repeatability and conservative full-prompt capacity tests.

Pending joint approvals: [scientific handoff](scientific_handoff.md), all 51 foils,
uniform frequency/lexical-shortening rules, the existing semantic/length/exclusion
policy, filler placement, prompt/target decisions, revision and decoding budgets.

Remaining technical pilot work: load the explicitly approved manifest and finalized
settings into a new versioned dry run; validate that approved configuration; install
the separate response-runtime dependencies/weights and implement/review the response
collection runner before running any authorized pilot. The tokenizer-only environment
intentionally cannot run Qwen inference. Schedule-file reconciliation remains blocked
on the missing separate latest revised ASI schedule. The current research plan and
protocol still agree on 51 lists, 15/full versus zero, three lengths, ten versions,
and 9,180 calls. No older schedule is assumed authoritative.

**Ready for joint scientific handoff and further technical preparation, not yet
for Week 7 experimental trials.** No approvals, freezes, human-data edits, Qwen
trials, commits, pushes or branch switches occurred.
