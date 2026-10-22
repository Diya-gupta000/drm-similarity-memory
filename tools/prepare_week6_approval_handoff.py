"""Consolidate completed review evidence; no search or decision generation."""
import json
from pathlib import Path
from week6_approval import ROOT,Q,SOURCE,HANDOFF,DEFAULT_RECORDS,POLICIES,sha

FOCUS={
 'Bitter':'Technical/non-gradable adjective; coarse POS policy.',
 'Black':'Relational adjective; mean near cutoff.',
 'Bread':'Common noun/verb; avoid incidental reply in instructions.',
 'Chair':'Mean near cutoff; no new exclusion margin.',
 'Command':'Confirm order-noun reading; action-verb cues remain.',
 'Foot':'Permit noun; Visa brand is another reading.',
 'Girl':'Direction noun; region/name readings also possible.',
 'High':'Common frank adjective versus personal name; mixed frequency.',
 'King':'Fuel noun/verb; replaces ambiguous cool. Recommendation only.',
 'Long':'Conditional okay only; lexical policy + separate pairing decision.',
 'Music':'Trust replaces rejected labor/work-song association.',
 'Mutton':'Technical noun; familiarity versus mutton frequency.',
 'Sleep':'Confirm state noun rather than action verb.',
 'Smell':'Confirm odor noun; possible reasoning smell-test idiom.',
 'Smoke':'Substance noun strongly favored; verb also possible.',
 'Soft':'Dual adjective; coarse POS, not identical gradability.',
 'Stove':'Ebook/e-book alias and shortening; possible cookbook link.',
 'Sweet':'Naval relational adjective; coarse POS policy.',
 'Swift':'Speed adjective only; Jonathan/Gulliver/author cues remain.',
 'Trash':'Comic noun/adjective; trashy-comics/material association.',
 'Whistle':'Confirm signal/sound noun, not action verb.',
 'Window':'Salary passes; historic skill fails, skills is plural.',
 'Wish':'Explicit proposed noun→verb; blog verb + shortening.',
}
LABELS={
 'strict_pos':'Strict intended POS; no per-list fallback',
 'length':'Length gap ≤1 letter',
 'frequency':'Uniform Zipf gap ≤1.00',
 'max_cosine':'Maximum GloVe cosine ≤0.20',
 'mean_cosine':'Mean GloVe cosine ≤0.10',
 'lexical_exclusions':'55-list exclusions/variants; no name-only or rare-sense rescue',
 'forms':'Base forms, ordinary mass nouns and common mixed-POS uses',
 'shortenings':'Conventional blog/ebook lexicalizations; spelling aliases',
 'coarse_pos':'Coarse POS despite syntax, count/mass and gradability differences',
 'long_content_pos':'Uniform content-POS clarification before considering okay',
 'schedule_verified':'Actual separate revised schedule checked against plan/spec',
}


def main():
    HANDOFF.mkdir(exist_ok=True)
    records=json.loads(DEFAULT_RECORDS.read_text())
    if records['history'] or any(row[who]['decision'] for section in ['policies','assignments'] for row in records[section].values() for who in ['Phoebe','Diya']):
        raise RuntimeError('Preserve actual decisions; do not regenerate blank meeting documents after review begins.')
    checksums=HANDOFF/'generated_document_checksums.json'
    if checksums.exists():
        for name,h in json.loads(checksums.read_text()).items():
            if sha(HANDOFF/name)!=h:raise RuntimeError('Preserve human edits to '+name)
    rows=json.loads(SOURCE.read_text())
    assert records['source_manifest_sha256']==sha(SOURCE)
    ambiguous=json.loads((SOURCE.parent/'ambiguous_lure_recommendations.json').read_text())
    lines=['# Week 6 final approval — Phoebe and Diya', '',
        '**Audit documentation: COMPLETE. Experimental stimuli: NOT APPROVED, NOT FROZEN.**', '',
        'One meeting goal: decide the policies and seven lure readings, then record a separate **approve / reject / defer** for each person on each row. Blank means no decision. ACCEPT is a recommendation only. Written reasons are required for rejection or a modified selection. Use `approval_records.json` through the companion recording guide; this meeting sheet does not create approvals.', '',
        '**Current proposal:** 51 verified lists; 50 unique, numerically valid assigned foils; Long unresolved. Recommendations: 40 ACCEPT and 11 NEEDS JOINT DECISION rows, including Long. Window–salary, King–fuel and Music–trust remain recommendations. No new candidates were generated for this handoff.', '',
        '## Policy decisions', '',
        '| Record ID | Joint decision needed | Phoebe | Diya |',
        '|---|---|---|---|']
    for key,label in LABELS.items():lines.append(f'| {key} | {label} |  |  |')
    lines += ['', '## Seven intended-POS decisions', '',
        'These are working interpretations, not source-provided grammatical annotations. Smoke has the strongest noun preference; the remaining readings are moderate or mixed, especially Swift. Wish noun→verb is an explicit proposal, not an approved change.', '',
        '| Record ID / lure | Recommended POS | Context and concern | Phoebe | Diya |',
        '|---|---|---|---|---|']
    reasons={'Command':'Order/obey favors noun; do/tell/shout also support verb.',
        'Sleep':'Rest/state noun; wake/snore/doze leave action reading.',
        'Smell':'Aroma/scent/stench favor noun; sensory verbs remain.',
        'Smoke':'Pollution/ashes/fire favor substance noun strongly.',
        'Whistle':'Train/signal/sound favor noun; blow/sing favor action.',
        'Wish':'Want/hope/desire support verb; noun/compound readings remain.',
        'Swift':'Fast/rapid favor adjective; Jonathan/Gulliver/author remain.'}
    for name,row in ambiguous.items():lines.append(f'| pos_{name} / {name} | {row["recommended"]} | {reasons[name]} |  |  |')
    lines += ['', '## All 51 assignments', '',
        'Blank reviewer cells are intentional. Full studied-word lists, numerical scores and detailed reasons remain in the preceding final review; they are not repeated here. For any change, both reviewers must decide the same recorded word and POS.', '',
        '| List / critical lure | Intended POS | Proposed foil / POS | Recommendation | Review focus | Phoebe | Diya |',
        '|---|---|---|---|---|---|---|']
    for r in rows:
        name=r['DRM list'];word=r['Proposed foil']
        value=(word+' / '+r['Foil POS']) if word else '**UNRESOLVED**; conditional okay / adjective'
        lines.append(f'| {name} / {r["Critical lure"]} | {r["Recommended intended POS"]} | {value} | {r["Review recommendation"]} | {FOCUS.get(name,"Prior reviewed; no specific outstanding pairing concern.")} |  |  |')
    lines += ['', '**Long:** okay is not an assigned foil. Considering it requires explicit approval of the uniform content-POS lexical policy; selecting it and approving that exact pairing are separate human steps. Existing numerical rules are unchanged. No silent exception, noun fallback or frequency widening is authorized.', '',
        '**Before final export:** all 18 scientific/policy items (11 above + seven POS readings), all 51 assignments and both reviewers must be complete. Obtain the actual revised schedule, identify its authoritative version and compare it with the plan/spec. A read-only validator is available; final export is a separate explicit command and is not executed in this handoff.', '',
        'References: `how_to_record_approvals.md`; `approval_records.json`; `../final_pos_review_2026-10-21/final_human_review.md`; `../final_pos_review_2026-10-21/final_scientific_decisions.md`.']
    (HANDOFF/'week6_final_approval_for_phoebe_diya.md').write_text('\n'.join(lines)+'\n')

    instructions='''# Recording the actual joint decisions

No decisions have been entered. `approval_records.json` preserves the original recommendations and holds separate Phoebe/Diya decisions, reasons and selection fingerprints. This is a local audit record, not authenticated signatures. Each person must explicitly supply their own actual approve, reject or defer decision; Codex must not infer or batch-create approvals.

Use the existing Python environment from the repository root:

```sh
APPROVAL_PY=data/transformer/.cache/week7-qwen/venv/bin/python
```

The meeting sheet shows the policy IDs and exact list names. Record one decision at a time. This **example is not executed** and records only a deferral:

```sh
"$APPROVAL_PY" tools/week6_approval.py decide --scope assignment --id Long --reviewer Phoebe --decision defer --reason "Lexical-policy discussion pending"
```

Replace the reviewer and decision with what that person actually decided. Allowed decisions are `approve`, `reject`, `defer`; blank remains pending. Use `--scope policy` and its policy ID to record scientific decisions, including each `pos_...` interpretation. Reasons are required for rejects and for any decision on a modified selection. No approval is copied between people or inferred from an ACCEPT recommendation.

The selected word is shared, but the two decisions are independent and tied to its exact word/POS/source/policy fingerprint. Changing a selection makes previous approvals stale without deleting their history. The handoff permits only the existing reviewed assignments plus conditional Long–okay; other replacements require a new documented scientific review and are blocked here.

If both people decide to consider okay, first record the actual `long_content_pos` policy decisions, then explicitly select the word with a written reason:

```sh
"$APPROVAL_PY" tools/week6_approval.py select --list Long --foil okay --reason "REPLACE with the actual joint scientific rationale"
```

This selection command is an example only and is not executed now. It neither approves the pairing nor overrides a policy rejection. Each person must subsequently record a separate assignment decision on Long, with a written reason. Do not approve a blank Long row.

The actual revised schedule is currently missing. Once supplied, compare it with the research plan and transformer specification and attach the actual separate file, authoritative version label and comparison note:

```sh
"$APPROVAL_PY" tools/week6_approval.py attach-schedule --path PATH_TO_ACTUAL_REVISED_SCHEDULE --version AUTHORITATIVE_VERSION --comparison-note "ACTUAL comparison findings against the plan and specification"
```

Then each reviewer must separately decide `schedule_verified`, explaining why that schedule version is authoritative. The file, plan and specification hashes are checked; changes invalidate the corresponding attestations. The tool checks existence/checksums, not document meaning or authority: both people remain responsible for the comparison. The plan/spec cannot stand in for the separate schedule.

Read-only readiness check (does not freeze or alter approvals):

```sh
"$APPROVAL_PY" tools/week6_approval.py validate
```

Exit 2 is expected while decisions, Long or the schedule are missing; it reports blockers, not successful approval. A reason alone is not an approval, a blank is not an approval, and any reject/defer blocks final export. The validator also checks exact source identities, preserved recommendations, unique selections, documented POS, existing numerical/lexical guards and frozen-source hashes. Semantic suitability is attested by the explicit joint decisions, not proved by GloVe.

**Future explicit export only — DO NOT RUN NOW:**

```sh
"$APPROVAL_PY" tools/week6_approval.py validate --emit-approved data/qc/week6_2026-10-19/approval_handoff_2026-10-21/approved_foil_manifest.json
```

Only after both people approve every necessary policy and every exact assignment, and schedule evidence plus checks pass, can this separate command write a new JSON manifest. It refuses an existing output and never overwrites frozen human inputs/results. It does not launch Qwen, change Git history or silently freeze existing files. No approved manifest has been generated in this handoff.
'''
    (HANDOFF/'how_to_record_approvals.md').write_text(instructions)
    technical='''# Week 7 technical handoff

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
'''
    (HANDOFF/'week7_technical_handoff.md').write_text(technical)
    names=['week6_final_approval_for_phoebe_diya.md','how_to_record_approvals.md','week7_technical_handoff.md']
    checksums.write_text(json.dumps({name:sha(HANDOFF/name) for name in names},indent=2)+'\n')
    baseline=HANDOFF/'preservation_baseline.json'
    if not baseline.exists():
        preserved=json.loads((SOURCE.parent/'preservation_baseline.json').read_text())
        for folder in [SOURCE.parent,Q/'qwen_technical_preparation_2026-10-20']:
            preserved.update({str(p.relative_to(ROOT)):sha(p) for p in folder.rglob('*') if p.is_file()})
        baseline.write_text(json.dumps(preserved,indent=2)+'\n')
    print('Meeting checklist, decision-recording guide and Week 7 handoff created; all actual decisions remain blank.')


if __name__=='__main__':main()
