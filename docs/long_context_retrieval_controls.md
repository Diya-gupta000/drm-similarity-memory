# Synthetic long-context retrieval controls

The authoritative transformer protocol specifies Qwen2.5 documents of 512,
2,048 and 4,096 tokens; it does not define a single-marker control or the new
128K–768K positions.  This package is therefore a separate **synthetic local
control design**, not a change to the approved DRM/Qwen protocol.  It reuses the
later NVIDIA tagged-retrieval pipeline's exact-token construction, continuous
digit filler, pinned tokenizer and chat template, full-prompt budgeting, and
fail-closed validation conventions.

`K` is not defined for these positions in the repository protocol, so this
design uses decimal K: 128K = 128,000, 256K = 256,000, 512K = 512,000 and 768K
= 768,000.  Positions are zero-based and document-relative.  The target is the
first token in the complete assembled document that overlaps the first
character of the marker span; the generator never derives offsets by adding
separately tokenized pieces.

Every document is exactly 900,000 local tokens.  All four positions reuse one
seeded continuous digit stream.  In each pair the positive document contains
`ZXQMARKER314159ZXQ` exactly once and the negative document substitutes
`ZXQABSENT314159ZXQ`, which has the same UTF-8 byte length and the same 15-token
span under the pinned tokenizer.  Prefix and suffix filler bytes, total document
length, retrieval query, output reservation and request settings are identical
within each pair.  The deepest target retains 131,985 tokens after its span.

The protocol's named model is `Qwen/Qwen2.5-0.5B-Instruct`; it leaves the exact
experimental revision and endpoint unresolved.  Its official 32,768-token
context cannot reach any requested position, so all four are incompatible with
that model and actual-experiment API compatibility and pricing remain pending.
The technical smoke-test tokenizer revision is recorded separately and is not
silently promoted to an approved experimental revision.

For local construction, the configured compatibility target follows the
existing NVIDIA Lightning pilot: model
`nvidia/nemotron-3.5-lightning-30b-a3b`, endpoint
`https://integrate.api.nvidia.com/v1/chat/completions`, and tokenizer
`nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4` pinned at revision
`bee7596271d1495f6992ae224aefde4410e816b8`.  The tokenizer files are checked by
SHA-256 before construction.  This is an explicit assumption, not a protocol
amendment.  The tokenizer's local metadata says 262,144 while
the current NVIDIA model page advertises 1M context; this mismatch is preserved
as an explicit hosted-compatibility caveat rather than silently overridden.

Run both local phases with:

```bash
.venv/bin/python tools/prepare_long_context_retrieval_controls.py prepare
.venv/bin/python tools/prepare_long_context_retrieval_controls.py verify
```

The generated `output/long_context_retrieval_controls_2026-11-16/report.md`
contains the compact validation table, SHA-256 hashes, prompt budgets,
compatibility evidence and cost assumptions.  `prepare` performs an independent
same-process regeneration before writing; `verify` rebuilds all eight documents
and request payloads in a fresh process and compares exact bytes and metadata.
Neither command includes an HTTP or inference path, so no Qwen or NVIDIA model
request is made and no provider usage count is claimed.

## Approved hosted experiment

The approved hosted matrix used NVIDIA Nemotron 3.5 Lightning for one new
request per marker condition and target position: eight planned requests in
total.  The earlier 768,000-position positive compatibility check was kept
separate.  Because the protocol did not define a retry policy, the experiment
made one attempt per case and no automatic retries.

Six requests returned scorable labels and four were correct, giving **4/6
accuracy among scorable responses**.  Counting every planned case, including
the failed calls, **4/8 were correct**.  The 128,000-position absent control and
the 768,000-position absent control were false positives; both 512,000-position
controls were correct.  The 128,000-position present case and 256,000-position
absent case each ended in a 1,800-second read timeout and returned no provider
usage or response.

All approved documents contained exactly **900,000 tokens**, so the analysis
compares target positions and cannot estimate a document-length effect.  All
six successful calls reported 900,099 input tokens, exactly matching the local
request count, and ended after four output tokens without evidence of input or
output truncation.  Provider-managed prompt caching varied across the later
calls and remains an infrastructure caveat.

Document-length comparisons are pending approval of additional lengths.  The
two timeout cases remain unresolved, and any repeat attempts are pending an
explicit retry policy and approval.  Reproduce the saved analysis without new
requests using:

```bash
.venv/bin/python tools/run_long_context_retrieval_controls.py \
  --run-dir output/long_context_retrieval_controls_experiment_2026-11-16 analyze
```

The final report and per-case CSV are in
`output/long_context_retrieval_controls_experiment_2026-11-16/`.
