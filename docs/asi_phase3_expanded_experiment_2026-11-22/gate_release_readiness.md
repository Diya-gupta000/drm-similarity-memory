# Four-gate release readiness

**November 22, 2026. Mock qualification completed. One live gate ran and failed exact ordered recall. See the [technical gate report](technical_gate_report.md).**

- Protocol `asi-nvidia-drm-v1.0.0`, checksum ledger `ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531`.
- Gate roster SHA-256 `b0a11cde3d371dd8aa23ae01e8d030fd3d16ef36a515455032474bcb0f4d79cf`.
- Phoebe adopted the exact release on November 22, 2026, without changes to stimuli, prompts, scoring, or the analysis plan. Phoebe subsequently reported that Diya and Dr. Tory Johnson approved the same release on November 22, 2026. This is Phoebe’s report of the decisions. Phoebe also requested that the experiment proceed. Phoebe expressly authorized four gate attempts using the existing account and waived the documentation requirement for those attempts. The runner stopped after the first gate failed. Separate target authorization remains pending. [Frozen approvals](../asi_nvidia_12_list_protocol_v1_2026-11-19/approval_checklist.md)

## NVIDIA account check

Public documentation lists a free prototype endpoint and up to 1M context for the model. NVIDIA directs users to the signed-in account for its rate limits. No authenticated account view was available in this session. The current request and token quotas, context entitlement, billing and overage terms for the project account remain unverified. Partner prices listed by NVIDIA belong to separate endpoints. One live gate request was attempted under the limited waiver. No billing settings were changed and the actual charge, if any, is unknown. [Model availability](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [NVIDIA prototype terms](https://docs.api.nvidia.com/nim/docs/product) · [NVIDIA account limit guidance](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)

The account owner needs to provide a dated account or provider record covering the entitlement for the exact model and endpoint, remaining request and token or credit allocation, RPM and TPM if shown, request and context limits, and whether billing or overages can apply. Record the owner’s permitted use and spend separately from the team’s permission to dispatch the gates. Later target collection will require capacity for its separate budget and authorization.

## Gate ceiling and command

The four requests are serial and fixed in this order: 128K recall, 128K studied recognition, 512K recall, 512K studied recognition. Each has one allowed attempt. Maximum usage is **4 requests, 1,280,544 rendered input tokens and 528 reserved output tokens**, for **1,281,072 combined tokens**. The largest request is **512,954 bytes** and the largest prompt plus output reserve is **512,391 tokens**. The frozen 2.05-second spacing yields about 29.3 starts per minute at most. Apply slower spacing if the verified account limits require it.

Once approvals are recorded and explicit permission for these four gates is granted, run the following from the repository root with the authorized NVIDIA key already in the process environment. Use the existing verified material directory and the real approval record. Keep the approval record outside Git.

```sh
phase=docs/asi_phase3_expanded_experiment_2026-11-22
python3 "$phase/collector_v1.py" "$gate_materials" \
  results/asi_nvidia_12_list_v1/gate_receipts/v1-first-authorized-run \
  --authorization "$gate_authorization"
```

The authorization JSON records `release_ledger_sha256`, `gate_roster_sha256`, the dated evidence references `phoebe_adoption`, `diya_adoption`, `mentor_requirement_resolution`, `account_owner_authorization`, `quota_and_billing_evidence`, and `explicit_gate_authorization`, plus `account_capacity_verified` and `account_minimum_start_spacing_seconds`. These fields record actual approvals and evidence. The script checks the frozen hashes and uses an owner-only archive directory. If any gate fails or has uncertain delivery, the session halts for reconciliation. A passed gate set requires a separate readiness report and a separate authorization for 288 target trials.

## Mock reproducibility

The harness uses the four byte-identical gate payloads with an injected transport and a simulated clock. Additional cases cover retry delay, restart before a retry, unresolved delivery, quota and prompt-token parity checks, capped and malformed outcomes, and modified request hashes. It tests the existing raw archive projection after a simulated transport timeout and recovery. The public runner command exposes only the four gates.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 "$phase/test_collector_v1.py"
```

The gate-material test uses the same pinned Jinja2 and tokenizer environment as Week 7.
