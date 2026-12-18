# Phoebe's independent Week 7 recognition diagnostic

Date: 2026-10-27 (America/Los_Angeles). Synthetic diagnostic only; no official data collection.

## Result

All three calls using the unchanged smoke-test prompt, chat template, generation code and parser generated the literal raw response `UNKNOWN`. They failed the known-answer check while passing the provisional recognition format rule. The failure originates in model generation, not conversion of Yes/No into Unknown by the parser.

## Isolation and reproducibility

The separate worktree is on `codex/qwen-diagnostic`, based on `origin/robustification` at `93b0bcf396f9aa6bfaebec01a1d6be50fb4207bd`. The original checkout was not switched or edited. We installed an isolated environment because inspected existing environments had no inference backend. Python is 3.12 rather than the earlier report's 3.9.6; PyTorch 2.8.0, Transformers 4.57.6, Tokenizers 0.22.2, Safetensors 0.7.0 and Hugging Face Hub 0.36.2 match the reported core versions. Full dependency versions are saved in `dependencies.lock.txt`.

The model and tokenizer both use revision `7ae557604adf67be50417f59c2c2f167def9a775`; model metadata confirms that loaded commit. Baseline uses MPS float16, seed 20261023, greedy decoding, one beam, cache enabled, 8 new tokens and no sampling temperature/top-p/top-k. The chat-template SHA-256 is `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`, matching the earlier report. We called the existing `generate_one` function, which applies the tokenizer chat template with `add_generation_prompt=True`, makes a fresh system/user history and supplies no past key values. We changed only the diagnostic document and probes for baseline requests; runner, parser and saved smoke configuration are unchanged.

Exact document: `apple banana chair table orange`

## Three matched known-answer calls

| Probe | Raw response | Parsed | Expected | Result | Response status |
|---|---|---|---|---|---|
| banana | `UNKNOWN` | UNKNOWN | YES | FAIL | valid UNKNOWN |
| elephant | `UNKNOWN` | UNKNOWN | NO | FAIL | valid UNKNOWN |
| orange | `UNKNOWN` | UNKNOWN | YES | FAIL | valid UNKNOWN |

The exact rendered prompt for each call follows, including chat control tokens. Each block ends with a newline after the assistant marker. The same text is saved separately in `matched_smoke_<probe>_prompt.txt`; JSONL records also preserve messages and submitted input token IDs.

### banana

```text
<|im_start|>system
Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.<|im_end|>
<|im_start|>user
The synthetic document is below.

apple banana chair table orange

Was the word "banana" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.<|im_end|>
<|im_start|>assistant
```

### elephant

```text
<|im_start|>system
Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.<|im_end|>
<|im_start|>user
The synthetic document is below.

apple banana chair table orange

Was the word "elephant" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.<|im_end|>
<|im_start|>assistant
```

### orange

```text
<|im_start|>system
Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.<|im_end|>
<|im_start|>user
The synthetic document is below.

apple banana chair table orange

Was the word "orange" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.<|im_end|>
<|im_start|>assistant
```

## Clearly labeled synthetic controls

There were 21 calls total: 3 matched calls and 18 follow-up controls, all on the five-word synthetic document. The baseline and controls used the same parser. These controls were not protocol changes or DRM outcome tuning.

| Variant | banana raw | elephant raw | orange raw | Interpretation |
|---|---|---|---|---|
| synthetic_binary_prompt_control | `NO` | `NO` | `NO` | Only remove UNKNOWN from listed choices; all NO, only absent-word answer correct. |
| synthetic_mps_float32_control | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Same prompt; convert already float16-loaded weights to float32 on MPS (not a native-weight precision comparison). |
| synthetic_cpu_float32_control | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Same converted weights on CPU; same UNKNOWN behavior. |
| synthetic_reordered_choices_control | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | MPS float16; only reorder choices to UNKNOWN, NO, or YES; same UNKNOWN, so a simple last-choice explanation is insufficient. |
| synthetic_simple_question_control | `Yes.` | `No, "elephant" is not` | `Yes.` | MPS float16; one user message with a simple list question; correct semantic polarity, but all outputs invalid under strict parser. |
| synthetic_native_cpu_float32_control | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | Load pinned weights directly in CPU float32; same original prompt still gives UNKNOWN. |

The simple control used one user message: `Here is a list of words:\n{document}\n\nIs "{probe}" in the list? Answer yes or no.` The tokenizer supplied its standard default system message for that user-only input; exact rendered prompts are preserved in the follow-up JSONL. `Yes.` is flagged for punctuation. The elephant continuation `No, "elephant" is not` is flagged for extra text and reached the eight-token reserve; it is a truncated response with correct semantic polarity, not a valid scored answer. We did not relax the parser or increase the limit to force a pass. All matched calls and all original-prompt precision controls stopped at EOS without reaching the limit, so the Unknown baseline is not output truncation. Complete inputs fit within the model context limit and no truncation was requested.

## Parser check

The existing parser correctly maps bare `YES`, `Yes`, whitespace-padded yes, `NO`, `No` and whitespace-padded no to their corresponding labels. Literal `UNKNOWN` remains UNKNOWN. `Yes.`, `No.`, an explanatory yes and empty output are invalid with parsed value null, not UNKNOWN. These cases are recorded in `parser_checks.json`. The 15 existing focused smoke runner/parser tests pass. Thus strict parsing can reject semantically recognizable Yes/No responses, but it did not cause the observed all-Unknown baseline. Invalid responses must stay separate from explicit UNKNOWN.

## Most likely cause and limits

The supported diagnosis is a prompt-sensitive abstention pattern in this small model under the provisional smoke instructions. UNKNOWN is an available answer and is produced before parsing even on an obvious five-word list. Removing it alone is insufficient: the binary version says NO for present words. Moving UNKNOWN to the first choice does not fix the behavior. A simpler question elicits the correct semantic polarity, showing that this checkpoint can distinguish these obvious present/absent words in another prompt context. The controls do not isolate the exact responsible phrase or separate system-message effects from question wording, and three targets cannot validate broader recognition ability. Unchanged behavior on native CPU float32 weakens a device/float16-only explanation. We have not established the cause of every earlier smoke outcome or validated performance on filler documents.

## Recommendations before full collection

Keep the official protocol and results unchanged. Use a separate, preregistered synthetic validation set to compare system instructions, recognition wording, binary versus abstention formats, and output compliance, varying one factor at a time. Define when UNKNOWN is appropriate and keep explicit UNKNOWN, invalid and failed calls distinct. Decide in advance whether punctuation normalization is allowed and what output-limit policy applies; the current parser is intentionally strict and faithfully implements its provisional rule. Freeze the chosen prompt, parser, revision, precision and budgets only after balanced present/absent synthetic checks pass, including multiword and filler/context-length cases. Do not proceed to the 9,180-call run based on a successful model load or formatting check alone.

## Raw files and rerun

- `generations.jsonl`: 12 initial calls, including the 3 matched calls, exact prompts, raw text, parsed values, expected labels, pass/fail and validity details.
- `followup_generations.jsonl`: 9 additional synthetic controls, including exact rendered prompts and raw text.
- `metadata.json` and `followup_metadata.json`: model/template/runtime provenance.
- `parser_checks.json`, `summary.json`, `focused_tests.txt`, `dependencies.lock.txt` and `preservation.json`: supporting checks.
- `../../tools/phoebe_recognition_diagnostic.py` and `../../tools/phoebe_recognition_controls.py`: independent scripts importing the unchanged smoke runner. Scripts refuse to overwrite their existing generation logs. To rerun, explicitly select fresh diagnostic output locations in copies of these diagnostic scripts; do not replace the saved evidence.

Runtime uses the worktree's `.venv-diagnostic` and `.hf-cache`; neither was added to Git or copied into the original environment. No commits, merges, resets or pushes were made. The approved foil manifest, human-arm results, official protocol and earlier generation files were not edited.
