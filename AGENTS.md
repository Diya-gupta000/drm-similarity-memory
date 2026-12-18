# Repository Instructions

## QWEN prompt logging

Every prompt sent to any QWEN model must be recorded in
`docs/QWEN_PROMPT_LOG.md` before the model request is made.

Use the repository helper so entries are consistently dated and appended:

```bash
python3 scripts/log_qwen_prompt.py \
  --model "<QWEN model name>" \
  --source "<script, notebook, or experiment name>" \
  --prompt-file "<path containing the exact final prompt>"
```

For a prompt already available on standard input, use:

```bash
printf '%s' "$QWEN_PROMPT" | python3 scripts/log_qwen_prompt.py \
  --model "<QWEN model name>" \
  --source "<script, notebook, or experiment name>"
```

Requirements:

- Log the exact final prompt payload sent to QWEN. For chat payloads, include
  every message with its role in transmission order.
- Create a separate log entry for every request, including retries, tests, and
  failed requests.
- Write the log entry before sending the request. If logging fails, do not send
  the request until logging succeeds.
- Always include the QWEN model identifier and a useful source label when they
  are known.
- Append entries; never edit or delete earlier entries merely to clean up the
  history. If a correction is necessary, add a new dated correction entry.
- Never put passwords, API keys, access tokens, or other credentials in a QWEN
  prompt. Remove them before constructing the final prompt so the logged text
  remains identical to what QWEN receives.
- Any new QWEN client or call site must integrate this logging step. Do not add
  a code path that can call QWEN without recording the prompt.

## NVIDIA model runs

When Phoebe requests multiple NVIDIA model calls, run independent requests in parallel within the API's rate limits.

## Research logging

These research-logging rules apply to work done by either Diya or Phoebe. After each substantive research work session, update `docs/research_log.md`. Use the current date in the `America/Los_Angeles` time zone and keep exactly one `## YYYY-MM-DD` heading for each day.

Under the date heading, write one natural paragraph of 4–6 sentences in simple language using “we.” Describe what we tried and actually completed, what went wrong or remains unresolved (if anything), what we learned from the available evidence, and what we plan to do next. Identify Diya or Phoebe as the person who did particular work only when that information is known. Make the entry sound like a student research notebook rather than a formal report or a list of commits. Include concrete details when useful, but avoid unnecessary filenames and technical jargon.

Base entries only on evidence available in the current conversation, observed commands and results, relevant repository changes, and research notes supplied by the user. Do not assume access to the other collaborator's Codex conversations, and do not invent failures, explanations, results, meetings, or accomplishments. Clearly distinguish completed work from plans and preliminary findings from validated results; a code change alone is not proof that an experiment succeeded.

Before updating the journal, read the existing entry and preserve both collaborators' contributions. If the current date already has an entry, integrate the new information into that paragraph without duplicating earlier work, losing important details, or overwriting the other person's work. If a Git merge conflict affects the journal, combine both contributions and their evidence rather than choosing one version. Preserve all earlier date headings and record later corrections explicitly. Below each paragraph, add a short `Evidence:` line containing relevant result-file paths or commit IDs when they are available. Do not backfill historical entries from guesses, and do not commit or push unless the user requests it.

## Public research updates

The project key is `asi`. After every substantive research session, first update `docs/research_log.md` using all of the research-logging rules above, then update `docs/public_updates.json` with a public-facing version of the same supported work.

Keep `docs/public_updates.json` as a valid JSON array. Every entry must contain exactly these required fields: `id`, set to `asi-YYYY-MM-DD`; `project`, set to `asi`; `date`, set to the `YYYY-MM-DD` date in the `America/Los_Angeles` time zone; and `text`, set to one natural paragraph of 3–5 sentences written in simple language using “we.” In the text, describe completed work, relevant setbacks, what we learned, and next steps when they are supported by evidence. Do not invent results or explanations, and clearly distinguish preliminary findings from validated conclusions.

Exclude private correspondence, personal information, credentials, unpublished participant data, and local computer paths from public updates. Keep one entry per project per date. If the current date already has an `asi` entry, read it first and integrate additional work without duplication or loss of either collaborator's contributions. Preserve all previous entries, explicitly describe later corrections, and do not backfill historical work from guesses.

Validate the JSON after every edit. Do not automatically commit or push research-log or public-update changes; let them travel with the normal project commits unless the user specifically requests otherwise.
