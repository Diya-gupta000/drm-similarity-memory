# Phase 3 continuation checkpoint

**November 22, 2026 · Historical pre-dispatch checkpoint**

The suffix later completed under Phoebe’s explicit authorization. See the [completion report](phase3_completion_report.md).

The protected initial batch contained exactly one attempt and one terminal response for each of the first four frozen slots. The actual request and response hashes matched the receipts, and independent rescoring confirmed Lion lure NO, Fruit foil YES, Command recall 11/15, and Cold studied word NO. The continuation check also verified the frozen release digests and both gate verdicts. The original v1.0.0 failure remains in its historical receipt. [Initial batch QC](initial_batch_qc.md) · [v1.0.1 technical gates](gate_continuation_report_v1.0.1.md)

The exact undispatched suffix is indices 5–288, beginning with `justice-128000-s1-critical_lure`. Its base budget is 284 calls, 91,302,162 planned input tokens and 19,880 reserved output tokens. With the frozen 12-retry allowance, the conservative independent ceilings are 296 attempts, 97,447,788 planned input tokens and 22,952 reserved output tokens. These figures exclude the already completed four target calls and technical gates. [Undispatched target manifest](remaining_target_trials.csv)

NVIDIA publicly lists a free prototype endpoint for this model and separately lists paid partner endpoints. The available browser session requires NVIDIA login. The local account records do not establish that the configured credential is confined to a free entitlement or that all remaining attempts are covered without paid overage. No inference was sent to test eligibility. The live run can resume when the account owner confirms the configured credential’s free-only entitlement or equivalent enforceable zero-spend protection and sufficient permitted capacity. A read-only account view or provider confirmation can establish that evidence. Existing scientific and dispatch authorization need not be repeated for individual batches. [NVIDIA model availability](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [NVIDIA hosted API terms](https://docs.api.nvidia.com/nim/docs/product)

Phoebe subsequently reported that she verified permitted usage and that the run can proceed without unauthorized paid overages. The record available here still lacks the applicable limits and how the configured account prevents overage, which the dispatch instruction requires us to verify.

The 284 canonical request payloads were materialized offline and each SHA-256 matched the frozen roster. The prepared payloads are in the ignored `results/asi_nvidia_12_list_v1/validation_logs/remaining-payloads/` directory. The preparation receipt binds them to the exact suffix and records zero dispatch. [Offline preparation code](prepare_remaining_payloads.py)

Rebuild the checkpoint without API access using a new output path.

```sh
python3 docs/asi_phase3_expanded_experiment_2026-11-22/check_resume.py NEW_REMAINING_MANIFEST.csv
```

The command refuses to produce a suffix if there are additional raw target archive entries. Keep the current accepted journal as the prefix, reconcile any later attempts before restarting, and begin with the first undispatched manifest slot. Full scientific estimates, figures, and the completed Phase 4 results handoff await target observations. No new publication or Git operation was performed.

## Authorized resume

Phoebe later explicitly accepted the risk of charges under the existing account and authorized the remaining 284 slots without requiring account documentation. The serial continuation started from frozen index 5. Binding, request bytes, response bytes and durable attempt journal are in the ignored `results/asi_nvidia_12_list_v1/raw_responses/v1-authorized-suffix/` directory. The output checkpoint names the exact remaining slots if the run stops.

The collector command below reconciles the same suffix archive on restart. If the process stopped due to a protocol pause or uncertain delivery, resolve that condition under the frozen protocol before running it again. Run at most one collector.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 docs/asi_phase3_expanded_experiment_2026-11-22/collect_remaining.py
```

The finalizer reconciles the accepted initial prefix and the suffix, verifies provider and scoring evidence, runs the frozen analysis and independent replay, and generates six PDF and PNG figures and Phase 4 notes. It requires all 288 slots to have a terminal compatible outcome. The live workflow is set to run it automatically after collection.
