# Recording the actual joint decisions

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
