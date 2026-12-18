# ASI NVIDIA v0.1.1 suffix interruption

2026-11-23, America/Los_Angeles

Account-owner authorization was recorded. The collector resumed at slot 28. Slots 28–35 completed on their first attempts with HTTP 200 and normal stop reasons, including one 768K recognition trial. The archived request and response hashes, token accounting, technical checks, and independent scoring reconciled for all eight. They added 2,033,097 reported input and 16 output tokens. The full expanded archive now contains 35 confirmed trials, 12 recall and 23 recognition, with 7,172,785 reported input and 369 output tokens across those trials.

At slot 36, `black-256000-s2-recall`, the wrapper supplied a frozen manifest row without its scoring metadata. The collector reached recall classification and raised `KeyError: 'studied'` before writing the response or finish event. The original request and start record are intact. Its response and token usage are unavailable, and the collector stopped for reconciliation. No restriction or billing error was recorded on the eight archived completions.

The wrapper now attaches the frozen study, lure, and foil metadata for collection and replay. A mock run through the first nine suffix slots, including the affected recall slot, completed and replayed successfully. A separate offline replay confirmed that the actual incomplete journal still blocks dispatch. The journal SHA-256 is `60a0adeaa08949875ba38b021a0353b7c2c5bc6e62725374cbb4f767d3abc0a7`. The reconciliation receipt and 4,248-slot undispatched manifest are in protected validation logs. Slot 37, `wish-512000-s3-studied_word`, is the first definitely undispatched slot.

Recover the original response and usage from NVIDIA if available, or obtain a documented protocol decision on how to handle this dispatched trial with a missing response. The [authorized resume command](suffix_checkpoint.md) is unchanged and remains blocked until the journal is reconciled. Full-study analysis and figures require the resulting collection closeout. The earlier 288-trial archive and this release's frozen scientific files were preserved.
