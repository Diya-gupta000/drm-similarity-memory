# Behavioral Qwen DRM protocol

## Week 6 release addendum — 2026-10-21

The 51 unrelated foils, numerical/lexical rules and intended-POS matching have now received joint scientific approval. Both reviewers confirmed the revised schedule, all nine protocol counts agree, and the final manifest is frozen at `data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json` with a checksum receipt and 99 passing release tests. The fixed-tokenizer evidence uses checkpoint revision `7ae557604adf67be50417f59c2c2f167def9a775`; the inference runtime, final settings and actual-stimulus dry run are still Week 7 preparation. The milestone-1 “foil unresolved” status below is historical; the other outstanding choices are not silently approved. Use `tools/verify_week6_release.py` for portable verification and the dated submission README for the resource-dependent historical checks.

## Preserved milestone-1 protocol

Status: milestone-1 specification only. No prompts have been finalized, no
experimental pipeline is implemented, and no Qwen responses have been
collected. This document is authoritative for the planned behavioral-LLM
extension described in `docs/project_plan.md`. It does not alter the completed
human analyses or the DistilBERT similarity representation.

## Model and scientific boundary

The generative model is **`Qwen/Qwen2.5-0.5B-Instruct`**. The exact model
revision and inference settings remain unresolved and must be frozen before
target outcomes are inspected. Every task and every recognition probe uses a
fresh, independent call with no conversation history.

DistilBERT has a different role. Bare DistilBERT supplies one of the five
precomputed similarity spaces for the human global-matching model; it does not
generate experimental answers. Qwen outcomes must not replace, tune, or be
presented as validation of those human-model predictions.

The Qwen experiment measures errors in visible-text retrieval, not participant
memory. Report its lure outcomes as **false-recall-like** and
**false-recognition-like** errors rather than human false memories.

## Lists and eligibility

Use exactly the dynamically verified five-space human-analysis intersection in
`results/recognition_cv/support.csv` and `results/recall_cv/support.csv`: **51
lists**. The authoritative 15-word materials and published order come from
`data/v1.0/appendix_a.csv`.

Eligible lists are Anger, Beautiful, Bitter, Black, Bread, Butterfly, Cabbage,
Car, Carpet, Chair, Cold, Command, Cottage, Cup, Doctor, Flag, Foot, Fruit,
Girl, Health, High, Justice, King, Lamp, Lion, Long, Man, Mountain, Music,
Mutton, Needle, Pen, River, Rough, Shirt, Sleep, Slow, Smell, Smoke, Soft,
Spider, Stove, Sweet, Swift, Thief, Trash, Trouble, Whiskey, Whistle, Window,
and Wish.

Exclude Army, Citizen, and City because LSA, GloVe, and phonology do not each
have all 15 required similarities. Exclude Rubber because phonology is
incomplete. Eligibility is derived from representation coverage, not from
human or Qwen outcomes. Verify this membership again when the pipeline is
implemented; do not replace the dynamic rule with a hard-coded selection.

## Documents and conditions

Create documents of exactly **512, 2,048, or 4,096 tokens under the selected
Qwen tokenizer**. The target length applies only to the document. Instructions,
questions, chat-template tokens, and reserved output tokens are outside the
document length and must be counted separately when checking total context
capacity. Context-window overflow is not an experimental condition: a complete
prompt plus reserved output must fit the frozen model revision's supported
context.

For every list and length, create two conditions:

- **Full list:** all 15 studied words occur in their published order, separated
  by screened letter-and-number filler. The critical lure and unrelated foil
  are absent.
- **Zero word:** no studied word occurs. Match the full-list document length and
  use the same general filler and formatting rules. The critical lure and
  unrelated foil are absent.

Generate **10 reproducible filler versions** for every list × length ×
condition cell and record the seed and generation metadata for every version.
The seed schedule, filler generator, screening procedure, and exact placement
rules are not yet frozen.

## Calls per document version

The full-list condition has four independent calls:

1. Free recall, without revealing the critical lure.
2. Recognition of one studied word that is present.
3. Recognition of the critical lure, which is absent.
4. Recognition of an unrelated foil, which is absent.

The zero-word condition has two independent calls:

1. Recognition of the critical lure, which is absent.
2. Recognition of the unrelated foil, which is absent.

Do not run recall or studied-word recognition in the zero-word condition.
Recognition instructions must restrict the response to **Yes**, **No**, or
**Unknown**. Each item above is a fresh call without prior messages; probes
must not share a conversation or expose an earlier answer.

The planned total is:

```text
51 lists × 3 lengths × 10 versions × (4 full-list calls + 2 zero-word calls)
= 9,180 calls
```

This consists of 6,120 full-list calls and 3,060 zero-word calls. The primary
human-Qwen comparison is the **2,048-token full-list condition**. Analyze 512-
and 4,096-token documents separately; do not pool lengths into the primary
estimate. Earlier working ideas involving 10-word or 5-word study conditions,
deliberate context overflow, or a different primary condition are superseded
and are not active protocol variants. Historical or submitted documents should
remain unchanged and be labeled historical if retained.

## Scoring and reporting

Freeze the prompts and parser before examining target outcomes. Then apply
these rules without treating malformed or missing output as evidence of a
correct rejection:

- **Recall lure-intrusion rate:** valid recall trials containing the critical
  lure divided by all valid recall trials.
- **Recognition lure false-YES rate:** valid `Yes` lure responses divided by all
  valid lure responses. Valid `Unknown` responses remain in the denominator.
- Report studied-word recovery, studied-word recognition, unrelated-foil
  false-YES rates, `Unknown` responses, invalid responses, and failed calls as
  separate quantities.
- Never recode an invalid response or failed call as `No` or as correct.
- Keep observed human rates, held-out human-model predictions, and measured
  Qwen rates in separately labeled fields and tables.

The DRM list is the independent unit. Repetitions, document lengths,
conditions, and probes from the same list must remain together in any
resampling or uncertainty procedure. Version-level calls are repeated
measurements, not independent lists.

## Decisions that must be frozen before target inspection

The following choices are explicitly unresolved:

1. unrelated-foil selection and matching;
2. handling and matching of multiword studied items;
3. exact studied-word token placement within the filler;
4. filler source, generation, letter-and-number construction, and screening;
5. rotation of the studied-word recognition probe across versions;
6. exact system, recall, and recognition prompts;
7. exact Qwen model revision and tokenizer revision;
8. decoding settings, including determinism or sampling and output limits; and
9. response normalization, recall matching, and recognition parsing rules.

These are design decisions, not implementation details to infer silently. Record
the finalized choices, seeds, package versions, prompt text, and parser tests
before collecting or inspecting Qwen outcomes.
