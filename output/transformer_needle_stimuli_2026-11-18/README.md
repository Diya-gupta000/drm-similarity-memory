# Frozen DRM needle-in-a-haystack stimulus plan

Status: **offline stimulus preparation complete; no model inference was launched**.

## Frozen decisions

All 51 lists in the exact recall/recognition five-space intersection are retained; there is no sampling seed because no eligible list is sampled out. The authoritative word order is Appendix A positions 1–15 from release `data/v1.0` (Appendix A SHA-256 `baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1`). Eligible IDs: Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage, Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit, Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music, Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft, Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window, Wish.

Excluded lists: Army (incomplete required space(s): lsa,glove,phonological); Citizen (incomplete required space(s): lsa,glove,phonological); City (incomplete required space(s): lsa,glove,phonological); Rubber (incomplete required space(s): phonological). These are representation-coverage exclusions fixed before the transformer work, not exclusions based on transformer behavior.

Each document contains all 15 words as separately distributed tagged needles in published order. Opening `<word>` tags begin at zero-based document-token offsets `floor(L*i/16)` for `i=1..15`, so relative placement is exactly paired across 32,000, 128,000 and 512,000 tokens and all filler types. Every tag has exactly one ASCII space before it and exactly one ASCII space after its closing tag before the next filler segment; the tags, separators, words and filler all count toward the document budget.

The four filler conditions are continuous `a`, a deterministic continuous digit stream, continuous `@`, and the separately labeled `choir edition` foil-word control. There are no spaces inside the `a`, digit or `@` blocks. The foil control uses one ASCII space between complete foil words, restarts with `choir` in every segment, and records a one-word partial final cycle when needed. Ten protocol repetitions are retained per list × length × filler cell: fixed fillers deliberately reuse one identical document across repetitions, while numeric repetitions use ten distinct deterministic seeds paired across lengths.

The target is NVIDIA Nemotron 3.5 Lightning with the pinned local tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8`. Documents are encoded with `add_special_tokens=False`, no truncation and no padding. The complete saved recall message is also rendered through the pinned chat template with `add_generation_prompt=True` and thinking disabled; a 256-token generation reserve is added outside the document budget.

## Counts and offline fit

The manifest has 6,120 planned rows: 1,530 per filler condition, or 510 per length × filler. It represents 1,989 unique documents because the three fixed filler documents are reused for their ten inference repetitions; all 1,530 numeric rows are unique.

Realized total filler-character ranges across the 16 segments (minimum–maximum across lists/repetitions):

| Document tokens | `a` | digits | `@` | foil words |
|---:|---:|---:|---:|---:|
| 32,000 | 63,758–63,782 | 31,864–31,876 | 63,728–63,752 | 223,122–223,202 |
| 128,000 | 255,758–255,782 | 127,864–127,876 | 255,728–255,752 | 895,122–895,202 |
| 512,000 | 1,023,758–1,023,782 | 511,864–511,876 | 1,023,728–1,023,752 | 3,583,122–3,583,202 |

The per-row JSONL records every segment count (and any partial foil cycle), realized tag/word token offsets, boundary token IDs, document hash, lure/foil checks, full rendered input count and remaining context headroom. All complete rendered inputs plus the 256-token reserve are below the configured 1,000,000-token limit. The tokenizer's local metadata still says 262,144 while the endpoint advertises 1M; the repository previously observed exact local/provider parity at 900,099 input tokens, but these new payloads were not sent, so exact runtime acceptance remains a pre-inference check rather than an offline claim.

## Reproduction

```bash
.venv/bin/python tools/prepare_transformer_needle_stimuli.py prepare
.venv/bin/python tools/prepare_transformer_needle_stimuli.py verify
```

`prepare` generates only manifests and validation records; it never sends a request. `verify` regenerates every unique document in a fresh process and requires every complete manifest row and SHA-256 hash to match. Literal documents are intentionally not committed because the full corpus is several gigabytes; any one document can be reconstructed from its manifest row, the frozen config and the generator.

## Files

- `selected_lists.json`: source versions/checksums, eligibility, exclusions, list order, 15 words, lures and approved recognition foils.
- `stimulus_manifest.jsonl`: one row per planned stimulus/repetition.
- `validation_summary.json`: aggregate counts, filler ranges, hashes and fit caveat.
- `../../experiments/transformer_needle_stimulus_plan.json`: frozen machine-readable procedure.
- `../../tools/prepare_transformer_needle_stimuli.py`: offline generator/verifier.
