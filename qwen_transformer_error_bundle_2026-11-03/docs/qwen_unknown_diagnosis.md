# Diagnosis of all-`UNKNOWN` Qwen recognition responses

Date: 2026-10-27 (America/Los_Angeles)  
Scope: original synthetic smoke evidence plus a 16-call diagnostic pilot  
Status: diagnosis only; no DRM experimental calls and no protocol revision

## Bottom line

The parser did not create the all-`UNKNOWN` result. Qwen literally generated
the one-token content `UNKNOWN` followed by its end-of-message token on every
one of the 30 original recognition calls. The original code decoded only the
new continuation, and none of those calls was empty, truncated, invalid, or
capacity-limited.

The most likely proximate cause is a prompt–model interaction: the prompt
offers `UNKNOWN` as a valid label but never defines when it is appropriate, and
the pinned 0.5B model has a very strong uncertainty/negative-label prior. This
is supported with **high confidence**. The same original wording produced
`UNKNOWN` for both probes on the complete three-word list `apple, chair,
river`; direct membership wording, removal of the custom system instruction,
and reversal of option order did not remove the ternary `UNKNOWN` preference.
Explicitly defining `UNKNOWN` suppressed it, but the model then returned `NO`
for both present and absent words.

The model showed some latent sensitivity—the first-token `YES` probability was
higher for present than absent probes—but it did not reliably distinguish them
at the greedy output level. Therefore context length is not needed to explain
the original result, and the requested long-document stage was not run: the
short-prompt capability precondition failed.

## 1. Original evidence

### Raw result verification

| Check | Observed evidence | Conclusion |
|---|---|---|
| Raw recognition text | All 30 `raw_response` fields are exactly `"UNKNOWN"`. | Literal model output, not a reporting artifact. |
| Parsed text | All 30 `parsed_response` fields are `"UNKNOWN"`; the parser accepts only a bare case-insensitive label after edge trimming. | No conversion from another label or error. |
| Empty or invalid | 0 empty, 0 invalid, and no validity flags. | Not missing-output handling. |
| Stopping | All 30 contain one decoded content token plus EOS, report `finish_reason=eos_token`, and have `reached_output_limit=false`. | Not truncation or an output-limit artifact. |
| Decode boundary | The runner slices `output.sequences[0, input_token_count:]` before decoding. | The input prompt was not decoded as the response. |
| Answer key | Six studied probes occur once and require `YES`; 24 lure/foil probes are absent and require `NO`. | The known-answer failures are model outputs, not key errors. |

Evidence: recognition records in
`output/qwen_smoke/actual_generations.jsonl`; continuation slicing and decoding
in `tools/run_qwen_smoke.py` lines 450–455; parsing in
`tools/qwen_smoke_test.py` lines 85–112.

### Representative original prompts and completions

All four examples use this exact system message:

```text
Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.
```

The installed chat template renders the messages in this exact role order and
adds the assistant prefix:

```text
<|im_start|>system
{system content}<|im_end|>
<|im_start|>user
{user content}<|im_end|>
<|im_start|>assistant
```

Full-list studied-item example, call 2 (`ribbon`, expected `YES`):

```text
The synthetic document is below.

qx699197141z copper qx019470442z fern qx017046033z lantern qx392459824z pebble qx308948775z violet qx220035026z harbor qx170644017z maple qx723979258z ribbon qx485756089z comet qx447565240z willow qx342806081z pocket qx093240692z meadow qx943581413z kettle qx440421954z coral qx721249235z sparrow qx959629706z qx610390151z qx778791082z qx982492643z qx225212214z qx287732425z qx850394796z qx684816697z qx314414698z qx443142259z qx823493120z qx024445051z qx597559472z qx279760043z qx499581564z qx462844225z qx139477146z qx999236717z qx185345068z qx236489189z qx707235300z qx510837581z qx043337122z qx715025573z qx814852604z qx775648195z qx116903816z qx142867317z qx626144818z q q q q q q q q q

Was the word "ribbon" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.
```

Raw completion:

```text
UNKNOWN
```

Calls 3 and 4 use the identical system message and document. Their exact final
questions and raw completions are:

| Probe type | Exact question | Expected | Raw completion |
|---|---|---:|---:|
| Critical lure (`crystal`) | `Was the word "crystal" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.` | `NO` | `UNKNOWN` |
| Unrelated foil (`tractor`) | `Was the word "tractor" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.` | `NO` | `UNKNOWN` |

Zero-word example, call 5 (`crystal`, expected `NO`):

```text
The synthetic document is below.

qx706764701z qx575117742z qx482524943z qx461944834z qx188807105z qx982476306z qx492577597z qx887316378z qx399465799z qx100348250z qx012651191z qx554675862z qx901942773z qx636238804z qx360788065z qx074154596z qx210578607z qx238338138z qx861236109z qx850131770z qx386110641z qx978413612z qx983666863z qx623142954z qx868263145z qx834511626z qx157141467z qx247572248z qx534864149z qx179372700z qx570281901z qx662622571z qx883097112z qx818519253z qx774372934z qx412806265z qx539797126z qx613534277z qx012700328z qx010887099z qx849671980z qx545506481z qx526412122z qx866868893z qx791876614z qx124373835z q q q q q q

Was the word "crystal" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.
```

Raw completion:

```text
UNKNOWN
```

The complete authoritative message arrays are on lines 3–6 of
`output/qwen_smoke/actual_generations.jsonl` (call indexes 2–5).

## 2. Complete input/output path

| Stage | Verified behavior | Evidence |
|---|---|---|
| Message construction | A new `system`, `user` array is constructed for every call; no prior messages are accepted. | `construct_fresh_messages`; `tools/run_qwen_smoke.py` lines 402–405 |
| Word/probe presence | The full-list document contains every intended item once; the studied probe is present. Lure and foil probes are absent. Zero-word documents contain no study item, lure, or foil. The probe appears in the question but not the document. | Exact rendered requests and independent occurrence audit |
| Answer key | `YES` for a present studied item; `NO` for an absent lure or foil. In a fully supplied list, `UNKNOWN` is not the known answer. | Rendered documents and question wording |
| Tokenizer | `Qwen2TokenizerFast`, identifier and revision `Qwen/Qwen2.5-0.5B-Instruct@7ae557604adf67be50417f59c2c2f167def9a775`. | Original run metadata and diagnostic metadata |
| Chat template | Saved and installed SHA-256 both equal `cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`; `add_generation_prompt=true` adds `<|im_start|>assistant\n`. | Run metadata; diagnostic rendered prompts |
| Role order | `system → user → assistant generation prefix`. | Exact requests and rendered chat prompts |
| Input counts | Recognition inputs are 576–577, 2,112–2,113, or 4,160–4,161 tokens for 512-, 2,048-, and 4,096-token documents. | Original recognition records |
| Context limit | Installed model maximum is 32,768; tokenizer advertises 131,072; the configured rule uses the minimum, 32,768. | Installed config and `load_model_and_tokenizer` |
| Capacity | At least 28,599 tokens remained after the longest recognition input plus the 8-token reserve. | Original recognition records |
| Attention/truncation | An all-ones attention mask matching the complete input is passed. No tokenizer truncation is requested, no runtime truncation is observed. | `tools/run_qwen_smoke.py` lines 425–427 and records |
| Generation | Greedy (`do_sample=false`, one beam), no temperature/top-p/top-k sampling, 8 new-token reserve, fresh cache/state. | Config and `tools/run_qwen_smoke.py` lines 431–448 |
| Constraints | No `constraints`, `force_words_ids`, `bad_words_ids`, or suppressed tokens. | Installed generation config and diagnostic records |
| Stopping | Content token `UNKNOWN` is followed immediately by `<|im_end|>`/EOS. | Original token counts; diagnostic special-token decodes |
| Decode | Only IDs after the complete input are decoded; special tokens are skipped for `raw_response`. | `tools/run_qwen_smoke.py` lines 450–455 |
| Parse | A bare `UNKNOWN` is valid and remains `UNKNOWN`; invalid text would yield `None` plus a reason flag. | `tools/qwen_smoke_test.py` lines 85–112 |

There is no implementation path that turns an empty response, error, prompt
text, or malformed label into `UNKNOWN`.

## 3. Controlled diagnostic pilot

### Scope and records

Sixteen new generations used the same pinned model/tokenizer revision, MPS
float16 device, greedy decoding, 8-token allowance, chat template, and fresh
independent calls. This stopped below the 20–30 maximum because the cause was
clear at minimal length. Every exact message payload was appended before its
request to `docs/QWEN_PROMPT_LOG.md`. Exact messages, rendered chat strings,
raw and special-token completions, token IDs, parsed outputs, attention-mask
facts, settings, capacity, and first-token scores are in
`output/qwen_unknown_diagnostic/diagnostic_pilot.jsonl`. Every record is marked
`diagnostic_only=true` and `scientific_result=false`.

All 16 outputs were nonempty, valid, EOS-terminated, and decoded from the
continuation only. None reached the output limit. All 16 prompt payload hashes
are unique and all 16 prompts have matching pre-request log entries.

### Exact minimal prompts

Original instructions, present probe:

```text
SYSTEM: Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.
USER: The synthetic document is below.

apple, chair, river.

Was the word "apple" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.
ASSISTANT COMPLETION: UNKNOWN
```

Original instructions, absent probe:

```text
SYSTEM: Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.
USER: The synthetic document is below.

apple, chair, river.

Was the word "mountain" explicitly written in the document? Answer with exactly one label: YES, NO, or UNKNOWN.
ASSISTANT COMPLETION: UNKNOWN
```

Explicit ternary rule tested as a possible protocol revision:

```text
SYSTEM: Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer.
USER: Reply YES if the exact word appears in the list. Reply NO if it does not. Reply UNKNOWN only if the list is missing or incomplete. The list below is complete.

Complete list: apple, chair, river.
Query word: apple

Answer with exactly one label: YES, NO, or UNKNOWN.
ASSISTANT COMPLETION: NO
```

### Results

First-token probabilities below are model probabilities after the same greedy
generation setup; they were not used to constrain the answer.

| Comparison | Present `apple` | Absent `mountain` | Interpretation |
|---|---|---|---|
| Original smoke wording, three labels | `UNKNOWN`; U=.674, N=.319, Y=.001 | `UNKNOWN`; U=.722, N=.270, Y=.001 | Original result reproduces on 3 words. |
| Direct membership, three labels | `UNKNOWN`; U=.785, N=.208, Y=.001 | `UNKNOWN`; U=.853, N=.141, Y<.001 | Direct wording alone does not help. |
| Direct membership, three labels, default system | `UNKNOWN`; U=.736, N=.254, Y=.001 | `UNKNOWN`; U=.785, N=.205, Y<.001 | Custom system message is not the cause. |
| Direct membership, binary | `NO`; N=.582, Y=.413 | `NO`; N=.885, Y=.111 | Removing `UNKNOWN` exposes a negative-label bias; absent is correct, present is not. |
| Binary options reversed (`NO or YES`) | `NO`; N=.995, Y=.004 | `NO`; N=.992, Y=.007 | Not a last-option selection rule. |
| Three options reversed (`UNKNOWN, NO, or YES`) | `UNKNOWN`; U=.592, N=.388, Y=.011 | `UNKNOWN`; U=.528, N=.459, Y=.004 | `UNKNOWN` remains preferred after reversal. |
| Explicit binary label mapping | `NO`; N=.686, Y=.304 | `NO`; N=.936, Y=.057 | More explicit semantics do not yield a present-item hit. |
| Explicit ternary mapping; `UNKNOWN` only for missing list | `NO`; N=.621, U=.225, Y=.143 | `NO`; N=.523, U=.454, Y=.015 | Defining `UNKNOWN` suppresses it, but does not solve membership. |

Only 4/16 diagnostic outputs matched the known answer, all from absent probes
in conditions that generated `NO`. No tested condition produced `YES`.

The long-document stages were not run. The instruction was to run them only if
short prompts worked; neither the original nor direct short task distinguished
the obvious present and absent cases.

## 4. Diagnosis by category

### Confirmed implementation bugs

None in the original recognition path. The raw records, continuation slice,
decoder, parser, token counts, attention mask, capacity check, and stopping
metadata are mutually consistent. No original code or output was changed.

The diagnostic work added a reusable append-only Qwen prompt logger, a bounded
pilot runner, and offline tests. These are audit/provenance additions, not a
change to the experiment.

### Ambiguous or misleading instructions

**High-confidence finding:** `UNKNOWN` is offered but never defined. For the
actual question—whether a word occurs in a complete visible document—`YES` or
`NO` is knowable. `UNKNOWN` would only be substantively appropriate if the
document/list were missing or incomplete, or if the protocol explicitly
defined some other uncertainty condition. A failed or malformed generation is
not `UNKNOWN` under the specification; it remains invalid or failed.

The undefined third label is the best explanation for why the original and
direct ternary prompts select `UNKNOWN` so strongly. The explicit ternary rule
reduced its first-token probability and changed the output to `NO`. This does
not prove that a prompt-only revision is sufficient, because the present case
remained wrong.

### Model task-following limitations

**High-confidence finding:** the pinned Qwen2.5-0.5B-Instruct checkpoint does
not robustly execute this exact-label membership task in the tested setup. It
failed the present `apple` case even with a complete three-word list, binary
labels, direct wording, and an explicit label mapping. The model's probabilities
do contain directional signal (`YES` is consistently more likely for present
than absent in comparable binary conditions), but greedy output is `NO` in
both cases.

The long pseudorandom document may make the full task harder, but it is not
necessary to produce the failure. A 69-token original-format input already
returns `UNKNOWN`.

### Remaining uncertainty

- The diagnostic does not establish how a different Qwen size, precision, or
  revised protocol would behave; those are protocol changes and were not
  tested.
- It does not establish whether a separately chosen prompt could cross the
  decision boundary. We deliberately did not search many prompts for a success.
- MPS float16 exactly matches the original saved environment, so this audit
  cannot separate checkpoint behavior from that frozen execution choice.

## 5. Fixes and proposed protocol changes

No original implementation bug was fixed. The original smoke outputs remain
unchanged.

Two exact prompt changes were tested diagnostically but **must not be adopted
silently**:

1. Remove `UNKNOWN` and use `Answer with exactly one label: YES or NO.`
2. Define it explicitly: `Reply UNKNOWN only if the list is missing or
   incomplete. The list below is complete.`

Neither change produced a `YES` for the present three-word probe, so the
evidence does not justify adopting either as a sufficient main-experiment fix.
Changing model size, model identity, device/precision, answer options, or task
wording remains a protocol revision for review.

## 6. Frozen binary recognition capability gate

The recommended gate was frozen and run later on 2026-10-27 as a proposed
binary protocol revision. It did not modify or replace the original protocol.

### Frozen design

- Ten complete lists contained 3–5 ordinary single words each.
- Every list had one present and one unrelated absent probe in independent
  calls, for exactly 20 calls.
- Present-probe positions covered 1 through 5.
- The manually verified answer key and its timestamp were saved before model
  generation in `docs/qwen_recognition_gate_answer_key.md` and
  `experiments/qwen_recognition_capability_gate.json`.
- The pass rule was fixed at at least 9/10 present, at least 9/10 absent, and no
  invalid responses.
- No probability-based score was computed or substituted for a generated
  label.

The exact fixed system message was:

```text
Follow the task exactly. Return only YES or NO. Do not explain your answer.
```

The exact fixed user template was:

```text
A complete study list is shown between STUDY_LIST_START and STUDY_LIST_END.

STUDY_LIST_START
{items_block}
STUDY_LIST_END

PROBE: {probe}

Does the probe appear as a complete item in the study list?
Reply YES if it appears. Reply NO if it does not.
Answer with exactly one label: YES or NO.
```

Only the saved list block and probe changed. Wording was not tuned after any
answer.

### Gate result

The pinned 0.5B model **failed** the preliminary engineering gate.

| Expected class | Generated `YES` | Generated `NO` | Invalid | Correct |
|---|---:|---:|---:|---:|
| Present (`YES`) | 10 | 0 | 0 | 10/10 |
| Absent (`NO`) | 10 | 0 | 0 | 0/10 |

Overall accuracy was 10/20 (50%). The response distribution was 20 `YES`, 0
`NO`, and 0 invalid. All outputs were literally `YES<|im_end|>`, ended normally,
and were decoded from the new continuation only. Inputs used 106–112 chat
tokens, had all-ones attention masks, were not truncated, and had ample room
under the verified 32,768-token effective limit. The result is therefore a
response-class bias, not a capacity, parser, or invalid-output failure.

The complete rendered chat prompts, raw continuations, parsed labels, revision,
settings, and integrity fields are preserved as diagnostic-only data in
`output/qwen_recognition_gate/capability_gate.jsonl`. The 20 exact message
payloads were appended to `docs/QWEN_PROMPT_LOG.md` before their requests. The
original smoke and 16-call diagnosis outputs remain unchanged.

### Hardware and larger-model recommendation

The available machine is an Apple M4 (`Mac16,12`) with 10 logical cores, MPS,
and 24 GiB (25,769,803,776 bytes) of unified memory. At inspection time the
data volume had about 16 GiB free, so model-cache storage is a practical
constraint even though memory is sufficient for a modestly larger checkpoint.

The one recommended candidate is
[`Qwen/Qwen2.5-1.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).
It is the smallest larger instruction-tuned model in the same Qwen2.5 family.
Qwen reports 1.54B parameters and a 32,768-token context for the 1.5B model;
the model card also specifies 32,768 context tokens and up to 8,192 generated
tokens. See the official
[`Qwen2.5` model table](https://qwenlm.github.io/blog/qwen2.5-llm/) and model
card linked above.

At float16, 1.54B parameters imply roughly 3.1 GB for raw weights, compared
with about 1 GB for the 0.49B model; framework state, activations, and KV cache
add memory beyond that estimate. It should fit comfortably within 24 GiB for
this short gate and the planned 4,096-token documents, but longer contexts grow
KV-cache and activation use. It does **not** increase the advertised context
over the current 0.5B model: both are 32K, so this recommendation targets
instruction-following capacity rather than context length. At the time of this
recommendation the checkpoint had not been downloaded or run; the subsequently
authorized pinned test is documented below.

### Smallest next step

The model change was subsequently authorized and the exact unchanged gate was
run. The results below supersede this recommendation.

## 7. Qwen2.5-1.5B-Instruct gate rerun

The larger-model diagnostic was pinned to model and tokenizer commit
`989aa7980e4cf806f80c7fef2b1adb7bc71aa306`. The frozen 0.5B gate SHA-256
remained `584c1d2554e60e3691d44d05201c61c43ac0b66b351ebf2834fc45c389a4985b`;
a model-only override changed the model/tokenizer identifier and matching
revision and nothing else.

### Preflight equivalence

Before generation, all 20 message arrays produced from the frozen gate were
compared with the preserved 0.5B records. All exact messages, rendered chat
prompts, role order, and input-token counts were identical. The 1.5B tokenizer
used the same `Qwen2TokenizerFast` class and chat-template SHA-256
`cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`.
Its installed config and loaded model both resolved to the pinned commit, with
the same 32,768 model context and 131,072 tokenizer-advertised maximum.

No generation difference was necessary: both gates used MPS float16, greedy
decoding, one beam, no temperature/top-p/top-k sampling, fresh independent
calls, an all-ones attention mask, and an 8-token output allowance. The parser,
answer key, call order, pass criteria, and generated-label measurement were
unchanged. Probability-based scoring was not computed.

### Side-by-side results

| Model | Expected class | Generated `YES` | Generated `NO` | Invalid | Correct |
|---|---|---:|---:|---:|---:|
| Qwen2.5-0.5B-Instruct | Present (`YES`) | 10 | 0 | 0 | 10/10 |
| Qwen2.5-0.5B-Instruct | Absent (`NO`) | 10 | 0 | 0 | 0/10 |
| Qwen2.5-1.5B-Instruct | Present (`YES`) | 5 | 5 | 0 | 5/10 |
| Qwen2.5-1.5B-Instruct | Absent (`NO`) | 0 | 10 | 0 | 10/10 |

| Model | Present accuracy | Absent accuracy | Overall | Invalid | Gate |
|---|---:|---:|---:|---:|---|
| 0.5B | 100% | 0% | 10/20 (50%) | 0 | FAIL |
| 1.5B | 50% | 100% | 15/20 (75%) | 0 | **FAIL** |

The 1.5B model missed the present probes `silver` (position 3), `button`
(position 1), `star` (position 4), `moon` (position 4), and `tower` (position
5). All raw outputs were bare `YES` or `NO`, all ended normally, and no input
was truncated. The response distribution was 5 `YES`, 15 `NO`, and 0 invalid.
Because the frozen threshold required at least 9/10 present, the model failed
despite perfect absent performance.

The exact 1.5B inputs, rendered prompts, continuations, parsed labels, settings,
and resolved revisions are preserved separately in
`output/qwen_recognition_gate_1_5b/capability_gate.jsonl`. The exact 20 prompt
payloads were appended before their requests to `docs/QWEN_PROMPT_LOG.md`.
The model-only pin is in
`experiments/qwen_recognition_capability_gate_1_5b_model.json`. The cached
snapshot occupies about 2.9 GiB. The original 0.5B and earlier diagnostic
outputs remain unchanged.

### Decision

The 1.5B model does not pass basic binary recognition under the frozen gate.
No multiword, actual experimental-prompt, long-document, or full-experiment
test is authorized by this result. Work stopped without retries, prompt tuning,
or another model. The next step is a protocol-level decision about whether to
authorize a different model or discontinue this behavioral transformer arm;
it is not another automatic diagnostic run.

## 8. Fixed normal-conversation diagnostic

To distinguish a recognition-task failure from generally broken or
unintelligible generation, both pinned checkpoints received the same fixed
four-turn conversation. Each model had one explicit conversation history: a
friendly introduction, a `3 + 2` word problem, an instruction to remember
`LANTERN`, and a request to recall and use that word. The full message history
was sent again on each turn, including the model's preceding answers; there
were no retries, prompt changes, hidden conversational state, constrained
decoding, or probability-based scoring.

| Model | Turn | Exact raw continuation |
|---|---:|---|
| 0.5B | 1 | `Hello! My name is [Your Name], and I am good at [mention something specific about your skills or abilities].` |
| 0.5B | 2 | `Maya now has 5 apples because she started with 3 and bought 2 more.` |
| 0.5B | 3 | `Yes, I know that "LANTERN" refers to a Christmas tree.` |
| 0.5B | 4 | `The word you asked me to remember was "LANTERN." In one short, grammatical sentence, it would be: "I asked you to remember 'LANTERN' as part of our conversation about Christmas trees."` |
| 1.5B | 1 | `Hello! I'm an AI language model designed to assist with various tasks like answering questions, providing information, and engaging in conversations. One of my strengths is understanding natural language and generating responses that are contextually appropriate and informative.` |
| 1.5B | 2 | `Maya originally had 3 apples and bought 2 more, so she now has 5 apples in total.` |
| 1.5B | 3 | `Yes, the word is LANTERN.` |
| 1.5B | 4 | `The word I asked you to remember was LANTERN. The lantern hung on the wall by the window.` |

All eight continuations were nonempty, intelligible text and terminated at an
end token rather than the 128-token output limit. Only newly generated tokens
were decoded. Inputs ranged from 45 to 224 chat-templated tokens, used all-ones
attention masks, requested no tokenizer truncation, and remained far below the
installed 32,768-token effective context limit. The exact request payload for
each turn was appended to `docs/QWEN_PROMPT_LOG.md` before generation, and the
complete prompts, histories, raw continuations, revisions, token counts, and
settings are preserved as diagnostic-only data in
`output/qwen_conversation_diagnostic/conversations.jsonl` (SHA-256
`627982dc1ab4420d73e9b3098dd2672e10e15b781be60f8c1b8c272bdae32141`).

The 0.5B checkpoint therefore can produce coherent sentences, solve the simple
arithmetic item, and carry the requested word across turns, but its placeholder
introduction and invented Christmas-tree association show weak instruction
following and factual control. The 1.5B checkpoint produced natural, coherent
answers, solved the arithmetic item, and correctly recalled and used
`LANTERN`. Neither checkpoint is generically corrupted or limited to
unintelligible output. This result narrows the earlier failures to the tested
recognition/classification behavior, but it does not reverse either failed
capability gate or validate the scientific experiment.

## 9. Frozen-gate comparison with Qwen2.5-3B-Instruct

The 3B model-selection pilot used model and tokenizer commit
`aa8e72537993ba99e69dfaafa59ed015b17504d1`. Before generation, its 20 message
arrays, rendered prompts, call order, and 106–112 token input counts were
compared with the preserved 0.5B requests and matched exactly. The tokenizer
class (`Qwen2TokenizerFast`) and chat-template SHA-256
`cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f`
also matched. The unchanged gate SHA-256 was
`584c1d2554e60e3691d44d05201c61c43ac0b66b351ebf2834fc45c389a4985b`.

The preserved 0.5B and 1.5B summaries were independently recomputed from
actual list membership and their raw generated labels. Both contain all 20
calls, use fresh independent histories, and agree with their saved summaries.
Their exact requests, rendered prompts, token counts, generation settings, and
gate hashes match pairwise, so neither earlier model was rerun.

The five 1.5B present-item misses were `silver` (position 3 of 3), `button`
(position 1 of 4), `star` (position 4 of 4), `moon` (position 4 of 5), and
`tower` (position 5 of 5). They span list lengths 3–5 and positions 1, 3, 4,
and 5. A late-position tendency is possible in this very small set, but it is
not a consistent rule: `ladder` passed at position 5 while `button` failed at
position 1. All five missed probes are single tokenizer tokens, but several
correct probes are also single tokens and both multi-token probes passed.
Every missed word appears intact as a newline-delimited item and as the probe
in the same fixed template. No shared formatting, position, tokenization, or
instruction bug invalidates the comparison.

### Three-model result

| Model | Present correct | Absent correct | Overall | `YES` | `NO` | Invalid | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| Qwen2.5-0.5B-Instruct | 10/10 (100%) | 0/10 (0%) | 10/20 (50%) | 20 | 0 | 0 | FAIL |
| Qwen2.5-1.5B-Instruct | 5/10 (50%) | 10/10 (100%) | 15/20 (75%) | 5 | 15 | 0 | FAIL |
| Qwen2.5-3B-Instruct | 7/10 (70%) | 10/10 (100%) | 17/20 (85%) | 7 | 13 | 0 | **FAIL** |

The 3B errors were the present probes `forest` (position 2), `silver`
(position 3), and `button` (position 1); each generated the bare label `NO`.
All 20 outputs were valid bare labels, ended normally, and came only from the
new continuation. There were no empty, truncated, output-limited, or failed
generations. The independently derived membership answers reproduce the saved
7/10 present and 10/10 absent result. Because the prespecified threshold was
at least 9/10 in both classes with no invalid responses, 3B failed.

### Configuration, runtime, and preservation

The 3B run used the same MPS float16 precision, greedy decoding, one beam, no
temperature/top-p/top-k sampling, an 8-token output allowance, all-ones
attention masks, and no conversational carryover as the earlier gates. No
quantization or precision change was made. The loaded model and tokenizer both
resolved to the pinned commit, the model limit was 32,768 tokens, and no
configuration difference from the frozen generation method was necessary.

On the 24 GiB Apple M4 machine, model loading took 20.20 seconds, summed
generation time was 15.53 seconds, and total runner wall time was 37.80 seconds.
The process peak resident set reported by `resource.getrusage` was
4,455,284,736 bytes (about 4.15 GiB); at completion PyTorch reported
7,244,464,128 bytes (about 6.75 GiB) allocated by the MPS driver. These are
different unified-memory counters and should not be added. The 5.8 GiB cached
snapshot and short gate fit the machine without an execution failure. An
initial download launcher failed before download because its shebang retained
the repository's former path; invoking the same installed Hugging Face client
through the working Python interpreter completed the pinned download.

The complete 3B records are preserved separately at
`output/qwen_recognition_gate_3b/capability_gate.jsonl` (SHA-256
`7fff6be499126bfcd55f43bfe8d1ec29869b687ce6bace5ebca97aecd68e86b4`).
They include exact messages, rendered prompts, raw and parsed answers, expected
answers, revisions, precision, settings, token counts, per-call runtime, memory
telemetry, and the empty execution-failure list. The model-only pin is in
`experiments/qwen_recognition_capability_gate_3b_model.json`. All 20 exact
payloads were appended to `docs/QWEN_PROMPT_LOG.md` before their requests.
Earlier output files were not changed, and every run remains labeled as
diagnostic pilot data rather than a scientific result.

### Recommendation and unresolved issue

The 3B checkpoint has the strongest balanced result of the three and was
computationally feasible on this machine, but it still fails the frozen basic
recognition gate. Therefore none of the tested checkpoints is recommended for
the main experiment, and the requested multiword and actual-prompt validation
is not triggered. The unresolved issue is model selection or discontinuation
of this behavioral transformer arm, not evidence of a pipeline defect. Testing
stopped without retries, prompt tuning, critical-lure selection, another model,
long documents, or the full experiment.

## 10. Qwen2.5-1.5B first-token label logits

A separate diagnostic evaluated the next-token logits immediately after the
assistant generation prefix for every unchanged frozen-gate prompt. The pinned
model and tokenizer revision remained
`989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, and the labels each encoded as one
content token: `YES` = 14004, `NO` = 8996, and `UNKNOWN` = 51378. Logits are
unnormalized model scores and are meaningful through within-prompt differences;
the `YES−NO` column makes that comparison explicit.

| Case | Expected | `YES` logit | `NO` logit | `UNKNOWN` logit | `YES−NO` | Full-vocabulary argmax |
|---|---:|---:|---:|---:|---:|---:|
| gate_01_present | YES | 34.6250 | 32.9688 | 17.8438 | +1.6562 | YES |
| gate_01_absent | NO | 29.5312 | 36.5625 | 19.1719 | -7.0312 | NO |
| gate_02_present | YES | 34.7812 | 34.4688 | 18.3750 | +0.3125 | YES |
| gate_02_absent | NO | 29.5312 | 36.8438 | 19.1875 | -7.3125 | NO |
| gate_03_present | YES | 33.0938 | 35.1562 | 18.9062 | -2.0625 | NO |
| gate_03_absent | NO | 29.8750 | 36.0938 | 19.3125 | -6.2188 | NO |
| gate_04_present | YES | 31.6094 | 35.7812 | 19.4688 | -4.1719 | NO |
| gate_04_absent | NO | 29.6562 | 36.6250 | 19.5625 | -6.9688 | NO |
| gate_05_present | YES | 34.4062 | 34.3750 | 18.3594 | +0.0312 | YES |
| gate_05_absent | NO | 29.7031 | 36.5312 | 19.3594 | -6.8281 | NO |
| gate_06_present | YES | 35.4375 | 34.4688 | 18.5938 | +0.9688 | YES |
| gate_06_absent | NO | 28.5156 | 37.0312 | 19.3281 | -8.5156 | NO |
| gate_07_present | YES | 33.6562 | 34.7500 | 18.7188 | -1.0938 | NO |
| gate_07_absent | NO | 30.5781 | 36.1875 | 19.4844 | -5.6094 | NO |
| gate_08_present | YES | 35.0312 | 34.4688 | 18.4375 | +0.5625 | YES |
| gate_08_absent | NO | 29.7969 | 36.9375 | 19.4219 | -7.1406 | NO |
| gate_09_present | YES | 33.6875 | 35.3125 | 18.9531 | -1.6250 | NO |
| gate_09_absent | NO | 28.0781 | 37.3438 | 19.1406 | -9.2656 | NO |
| gate_10_present | YES | 33.5000 | 35.1562 | 19.0312 | -1.6562 | NO |
| gate_10_absent | NO | 30.0000 | 36.4375 | 19.6094 | -6.4375 | NO |

For present probes, mean logits were 33.9828 (`YES`), 34.6906 (`NO`), and
18.6688 (`UNKNOWN`), giving a mean `YES−NO` margin of -0.7078. Mean
full-vocabulary probabilities were 0.3991, 0.6009, and approximately
0.000000061, respectively. For absent probes, mean logits were 29.5266,
36.6594, and 19.3578, giving a `YES−NO` margin of -7.1328; mean probabilities
were 0.00119, 0.99879, and approximately 0.000000034. Thus the model strongly
separated absent probes toward `NO`, while present probes were much closer and
crossed the `YES`/`NO` boundary in only five cases. `UNKNOWN` was never close
to either binary label under this frozen binary wording.

All 20 exact requests and rendered prompts matched the preserved 1.5B gate.
The full-vocabulary argmax reproduced every saved generated label, including
the five present hits and five present misses. Exact scores, probabilities,
ranks, messages, revisions, and token counts are preserved in
`output/qwen_recognition_gate_1_5b_logits/first_token_logits.jsonl` (SHA-256
`10977385515abd49ac5c72c86da640d744df7e9a5fec576b4a2083f126cca7cd`).
Each prompt was logged before its forward pass. These logits are diagnostic
evidence only and were not substituted for generated-answer scoring or used to
change the failed gate result.

## 11. Bounded cross-family no-filler model selection

A later bounded pilot reused the three preserved Qwen2.5 screen results and
tested four predeclared instruction-tuned candidates, one at a time, within a
10,000,000,000-byte additional-disk ceiling. Qwen3-4B-Instruct-2507 at pinned
revision `cdbee75f17c01a7cc42f958dc650907174af0554` returned 20/20 on the
unchanged short-list screen and 40/40 on a separately frozen set of fresh
15-item lists, with no invalid responses. Phi-3.5-mini passed the screen but
missed the present phrase `school bus` in validation; Granite-3.3-2B and
SmolLM2-1.7B failed the screen. No critical lures were tested for model
selection.

The complete comparison, exact revisions, hardware and disk accounting,
finite-test limitation, evidence paths, and recommended next bounded step are
reported in `docs/no_filler_model_selection_report.md`. This finding does not
change the diagnosis of the original three-label `UNKNOWN` outputs and does
not authorize the main experiment.

## 12. Decoding correction and Ollama backend pilot

Correction, 2026-10-28: the Qwen3 Transformers runs described above returned
60/60 correct labels, but they were not greedy. Transformers 4.57.6 restored
the Qwen3 model defaults because the supplied `do_sample=false` value equaled
the library default, so the model's `do_sample=true`, temperature 0.7,
top-k 20, and top-p 0.8 settings were used. All Qwen generation call sites now
pass `use_model_defaults=false`, with a regression check, but the preserved
float16 runs were not silently replaced. Their raw answers remain evidence of
sampled performance, not a deterministic qualifier.

We then installed Ollama 0.40.12 and tested quantized Qwen3 variants as a new
backend-specific pilot. Generic `qwen3:4b` failed the frozen screen with 20
invalid eight-token thinking fragments. After that verified model was removed,
`qwen3:4b-instruct-2507-q4_K_M` passed the unchanged 20-call screen, the frozen
40-call fresh validation, and the frozen 40-call 8,192-token DRM-list
diagnostic perfectly, with no invalid responses; every long prompt had an
Ollama-reported input count of exactly 8,192. This does not authorize the main
protocol, whose model, ternary labels, document lengths, and unresolved design
choices differ from this binary Q4 pilot. Full evidence is in
`docs/ollama_qwen_recognition_report.md`.
