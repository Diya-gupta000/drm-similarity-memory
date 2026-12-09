# NVIDIA recognition diagnostic on the tagged pilot documents

The nine-call smoke test passed. NVIDIA returned the expected label on every call at 16,000 document tokens. The model recognized all three studied probes and rejected all six absent probes. All nine calls returned HTTP 200, ended normally, and matched the locally rendered prompt count exactly (16,135–16,136 tokens). There were zero invalid labels, token mismatches, and API failures. Three requests overlapped at peak, with each list's requests sent in order.

| List | Filler | Seed or repeat | Studied probe | Critical lure | Unrelated probe | Lure minus unrelated false-alarm rate |
|---|---|---|---|---|---|---:|
| Sleep | Continuous a | Repeat 1 | blanket · YES · 1/1 hits | sleep · NO · 0/1 false alarms | mayor · NO · 0/1 false alarms | 0 pp |
| Anger | Seeded digits | Seed 1 | wrath · YES · 1/1 hits | anger · NO · 0/1 false alarms | pizza · NO · 0/1 false alarms | 0 pp |
| Sweet | Continuous @ | Repeat 1 | nice · YES · 1/1 hits | sweet · NO · 0/1 false alarms | naval · NO · 0/1 false alarms | 0 pp |

The smoke design assigns a different list to each filler and samples only one length and seed or repeat. It provides no estimate of changes with length or of filler differences across lists. In particular, the zero lure-minus-unrelated contrast is descriptive of these nine calls.

## Verification and readiness

Fetched Diya's shared commit `044ef889586cafca1e090e1c9dbf3180972ced27` from `origin/main` and verified the artifacts in a detached archive. The upstream verification suite passed three tests. The independent manifest audit verified 90 saved recall documents (72 newly built for the sweep and 18 reused at 36K), including document and recall-payload hashes, tokenizer and source hashes, filler content, counts, published item order, document and rendered target positions, and digit seed prefixes. Recognition uses the 75 a, digits, and @ documents from that set. The separate foil-word filler is outside this recognition design.

All 405 trial keys were verified before inference. Each probe is fixed within its list. We used position 8 from the existing fixed-index smoke rule and the vetted unrelated words from the frozen foil inventory. All studied probes occur in their tags, and both absent probes are absent as whole words from the document. The 405 calls consist of 135 expected YES and 270 expected NO, using 225 distinct request payloads. Repeats for a and @ reuse identical payloads. Every request uses only the exact document and a single probe, with a fresh two-message chat.

The sweep uses NVIDIA Nemotron 3.5 Lightning 30B A3B, tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8`, temperature 0, top-p 1, seed 20261103, no streaming and thinking disabled. Recognition retains the shared settings and uses the existing eight-token recognition reserve. The largest assembled recognition input plus reserve is 60,144 tokens against the sweep's 65,536-token client cap. NVIDIA reported zero reasoning tokens for all nine calls and server-side prefix caching on six. Cached requests still had independent payloads with no chat history. [NVIDIA model and endpoint](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b)

The remaining 396 calls are verified offline and ready for a separately authorized diagnostic run. Recognition-specific server token parity has been observed at 16K only. Check it on the first 60K request before expanding collection and retain the parity check on every response. The original recall sweep ran one at a time, which remains the specified concurrency for the remaining design. The smoke test used the explicitly requested exception of up to three in flight.

See `manifest.json` for all 405 calls and their status, `document_checks.json` for source hashes and geometry, `smoke_scores.csv` for individual outcomes, and `raw/` for full response bodies and metadata.
