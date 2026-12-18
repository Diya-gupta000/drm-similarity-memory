# Offline validation report

**Version asi-nvidia-drm-v1.0.0. Ready for joint review. Collection remains pending.** This packet records offline generation and validation. No NVIDIA or Qwen inference ran.

## Source and construction checks

- We reran the earlier 51-list audit and selection validator. We matched all 180 ordered studied entries, 12 lures, 12 unrelated foils and 36 human/BAS values in this release to the verified appendices and the SHA-256-bound October foil release. The manifest carries the source references for each row.
- The full document text for each list, seed and length contains exactly 15 study tags in published order and exactly 16 digit gaps. We checked the absence of lures and foils anywhere inside their documents, matched digit prefixes at each length and verified exact opening tag and studied-word token positions. We separately reproduced the archived Sleep seed-1 digit documents at 128K and 512K byte for byte with the reused builder.
- We removed Command's studied words *do* and *order* from the fixed wrappers. The builder checks for any remaining whole-item match with a studied word, lure or foil in the fixed text, validates that the document appears exactly once in the rendered prompt, and derives the recognition key from document membership. The intended probe appears in its own question field.
- We checked the four tokenizer files against their archived SHA-256 values, rendered every prompt with the pinned template and counted the entire rendered input and correct completion. The correct completion budget includes the stop token and measures boundary retokenization. All expected answers fit with spare tokens.
- We ran 20 offline scorer checks using invented replies. The checks cover capitalization, duplicates, exact lure/foil matching, spelling variants, malformed output, explicit NONE, capped replies, missing slots, and technical failure. No target outcomes were used to set the rules.

## Counts and reproducibility

| Document tokens | Recall full prompt | Recognition full prompt |
| ---: | ---: | ---: |
| 128,000 | 128,135 | 128,134–128,136 |
| 512,000 | 512,135 | 512,134–512,136 |

All 72 document hashes and all 288 payload hashes are unique. Correct responses fit in 30–36 tokens for recall and 2 for recognition, including the stop token. Planned input totals 92,198,700 tokens and the combined output reserves total 20,160 tokens. The largest rendered prompt plus reserve is 512,391 tokens.

An independent roster check matched the exact list × length × seed × task/probe Cartesian product, validated the probe and answer mapping for every row, and matched the four literal protocol messages to the machine configuration. All 12 published-order recall strings received full credit in a separate offline scorer check.

The trial manifest binds each slot to one unique payload, one immutable document and one rendered prompt. It stores the exact dispatch order and expected recognition key. Two scratch builds independently regenerated the five machine artifacts byte for byte. The substantive protocol, analysis and scorer are covered by the release checksum ledger. The prior 51-list data and historical archives were read as inputs.

From the repository root, use Python 3.9.6, tokenizers 0.22.2 and Jinja2 3.1.6 with the pinned historical Git object available.

```sh
release=docs/asi_nvidia_12_list_protocol_v1_2026-11-19
scratch=$(mktemp -d)
python "$release/build_offline.py" --output "$scratch" --verify
(cd "$release" && shasum -a 256 -c SHA256SUMS)
```

Add `--materialize-documents` to save the 72 study documents in the scratch directory. The release stores document and payload hashes rather than duplicating the full digit-filled texts. [Offline evidence and input hashes](offline_evidence.json) · [Document manifest](document_manifest.csv) · [Trial manifest](trial_manifest.csv) · [Checksum ledger](SHA256SUMS)

Offline validation does not measure the current hosted tokenizer, billed quota or response behavior. Joint review, runner qualification on mocks, explicit gate authorization, a passing synthetic gate, and target collection authorization remain open. [Approval checklist](approval_checklist.md)
