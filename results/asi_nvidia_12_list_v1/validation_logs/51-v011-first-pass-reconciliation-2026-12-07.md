# Lightning v0.1.1 first-pass reconciliation

Verified 4,253 distinct valid slots against the frozen 4,284-slot manifest. The 586 historical and 3,667 parallel valid receipts are disjoint. Every valid receipt matched the frozen request hash. The 31 unresolved slots are precisely the remaining manifest slots. No trials were dispatched for this review.

| Slot | Original attempt | Failure | Provider outcome | Recommended action |
|---:|---|---|---|---|
| 903 | `river-256000-s3-studied_word.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 1116 | `justice-768000-s3-critical_lure.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 1162 | `mutton-256000-s3-recall.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 1492 | `pen-64000-s2-unrelated_foil.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1493 | `thief-256000-s1-critical_lure.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1494 | `bread-128000-s1-unrelated_foil.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1495 | `spider-32000-s1-studied_word.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1618 | `soft-16000-s2-unrelated_foil.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 1633 | `wish-128000-s1-studied_word.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1634 | `trouble-128000-s1-unrelated_foil.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 1635 | `mutton-128000-s2-recall.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. The older HTTP 200 uses a different payload. |
| 2639 | `trouble-128000-s2-critical_lure.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 2643 | `doctor-32000-s3-critical_lure.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 2645 | `black-32000-s3-unrelated_foil.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 2647 | `trash-128000-s2-unrelated_foil.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 2651 | `flag-16000-s3-recall.1` | HTTP 429 | rejected | Provider-cleared, authorized replacement. |
| 2691 | `bread-128000-s1-critical_lure.1` | HTTP 502 | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 2707 | `king-768000-s1-unrelated_foil.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 2713 | `bread-512000-s1-critical_lure.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 2715 | `doctor-64000-s2-critical_lure.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 3205 | `spider-256000-s1-recall.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 3238 | `lion-128000-s1-studied_word.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. The older HTTP 200 uses a different payload. |
| 3239 | `trouble-256000-s2-studied_word.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 4107 | `sweet-768000-s1-critical_lure.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 4112 | `doctor-768000-s2-unrelated_foil.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 4124 | `lion-768000-s2-unrelated_foil.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 4143 | `trouble-64000-s3-recall.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 4180 | `trouble-256000-s2-critical_lure.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 4195 | `butterfly-512000-s3-studied_word.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. |
| 4199 | `king-256000-s2-critical_lure.1` | Connection failure, outcome unknown | unknown | Reconcile provider outcome or approve duplicate-use risk. |
| 4244 | `justice-512000-s2-unrelated_foil.1` | Pre-send connection failure | not sent | Eligible for explicit replacement approval. The older HTTP 200 uses a different payload. |

## Failure types and minimum replacements

| Failure type | Slots | Input tokens | Reserved output tokens |
|---|---:|---:|---:|
| Connection failure, outcome unknown | 12 | 5,633,642 | 592 |
| Pre-send connection failure | 12 | 2,401,644 | 592 |
| HTTP 429 | 6 | 352,821 | 296 |
| HTTP 502 | 1 | 128,137 | 8 |

One replacement for each unresolved slot would require 31 attempts, 8,516,244 input tokens and 1,488 reserved output tokens. The existing authorization has 8 attempts, 7,409,118 input tokens and 2,792 reserved output tokens left. It used 3 of its 11 parallel retry allowances. Existing first-pass permissions do not authorize these replacements.

## Alternate archives

The repository results and historical output, other registered worktree results, local Codex research exports, and the November 30 review ZIP were searched for matching attempt names and JSONL ledger records. Three earlier successful requests share trial IDs and the model name. All three differ from the frozen v0.1.1 request in the parsed JSON and the byte hash. The November 30 ZIP also contains their older copies. The staged slot 903 replacement is a request file only. No compatible alternate success was found.

| Trial | Earlier request SHA-256 | Frozen v0.1.1 SHA-256 | Differing request fields |
|---|---|---|---|
| `justice-512000-s2-unrelated_foil` | `ba34651d3e267d69a540a3ac12445810a8afde5d23b6deed099d870d33bad013` | `da044ecbf949391feb1fc2c229ceeeaaf989c37b032d29fd496e6ad4fb8b84c5` | messages |
| `lion-128000-s1-studied_word` | `7a41562284fafefcc04dba9bb9f674707329b501904e2f570a7045f58fe1508c` | `b92bfb8514cb79b6d2695db70db67a94127bd9eeee148f8a2a7600e3e88692d6` | messages |
| `mutton-128000-s2-recall` | `c145ac6ed391311bbf347309723a9f91f81061339f4dc59b6ec4e7050a829d45` | `478dd8004b1dd81fdd02c3bf7d3107108b89a6f354fb3a1e61791796485ae76d` | messages |

## Missingness by analysis group

- Context length — 16000 2/612, 32000 3/612, 64000 3/612, 128000 8/612, 256000 7/612, 512000 3/612, 768000 5/612.
- Probe or task — recall 5/1071, critical_lure 10/1071, studied_word 6/1071, unrelated_foil 10/1071.
- DRM list — Black 1/84, Bread 3/84, Butterfly 1/84, Doctor 3/84, Flag 1/84, Justice 2/84, King 2/84, Lion 2/84, Mutton 2/84, Pen 1/84, River 1/84, Soft 1/84, Spider 2/84, Sweet 1/84, Thief 1/84, Trash 1/84, Trouble 5/84, Wish 1/84.

Every affected list × context × probe cell loses at most 1 of its three planned repetitions. Missing observations can shift hit and false-alarm rates and recall estimates, particularly within affected cells, even though the overall missing fraction is small. Keep missing slots visible in any interim denominators and run the frozen final analysis only after the complete verified roster closes.

## Recovery sequence

1. First confirm whether NVIDIA can locate compatible archived responses for the 13 provider-outcome-unknown attempts. Verify the exact frozen payload binding and full response before counting a recovered result. A network failure or an HTTP 502 does not establish that inference never happened.
2. Approve a protected, slot-specific replacement batch. Prioritize locally confirmed pre-send failures. For HTTP 429 rejections, follow current provider limits. For unknown outcomes, require explicit account-owner acceptance of possible duplicate processing or billing if response retrieval fails.
3. Preserve each original attempt, use one new attempt ID per approved slot and verify byte-identical frozen request hashes before dispatch. Apply the existing pacing and stop safeguards, validate each archived result and count at most one valid receipt per slot. Obtain separately approved ceilings before exceeding any remaining allowance.
