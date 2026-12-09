# Retrieval-control collection status

**November 18, 2026 · Both probes passed and all 60 baseline slots returned.** We archived and scored the replies. Thirty-three passed the frozen technical scoring rules, and 27 stopped at the output limit. One transient timeout recovered on its permitted retry. The earlier requirement for 60 technically valid replies remains unmet.

[Week 3 report](baseline_run/week3_report.md) · [Scored trials](baseline_run/scored_trials.csv) · [Position accuracy](baseline_run/position_accuracy.csv) · [Figure](baseline_run/retrieval_by_position.png) · [Attempt index](baseline_run/raw_response_index.csv)

The owner-only raw SQLite archive is at `.week13-derived/asi-retrieval-control-2026-11-18/collection.sqlite3` in the workspace. We used the existing frozen collector after Phoebe explicitly replaced the prior billing gate and reported Diya’s confirmation that the account uses NVIDIA’s free service. No billing configuration was changed.

## Preflight history

**November 18, 2026 · Blocked at technical preflight.** We recorded the team approval as reported by Phoebe. We stopped before sending the 128K probe.

| Preflight item | Result |
| --- | --- |
| Local credential availability | A nonempty NVIDIA key entry is present in the ignored local configuration. No credential value was printed or archived. Hosted authentication remains untested. |
| Offline collector and scorer | All 18 simulated tests passed. |
| Frozen inputs | Rebuilt requests from the 30 verified document texts. All 60 payload hashes and both probe hashes matched. The regenerated request receipt is byte-identical to the pre-collection receipt. |
| Account quota, request size and rate | Unverified for the current account. We have no account-specific evidence showing that both prompt sizes and the planned usage are supported. |
| Secure hosted transport and archival | The validated components prepare requests and reconcile simulated replies. The live transport and response archive integration have not been validated. |

We sent zero NVIDIA requests. Neither technical probe was attempted, and zero of the 60 baseline calls completed. There are no raw responses, scored trials, accuracy or false-alarm rates, or position figures. We cannot yet assess a middle-position dip or draw a new conclusion about DRM. Phoebe's Week 3 raw-trial audit, position analysis and outcome-based summary remain pending.

To resume, we need to confirm the current account limits for 128,101 and 512,101 input tokens with an eight-token reserve and validate secure transport and durable archival. The planned 62 first attempts total 19,846,262 input tokens before any retries. We will then send the 128K probe first and advance to 512K only after a pass. Both must pass before we begin the original baseline.

[Reported approval](../approval_record_2026-11-18.md) · [Offline request receipt](../pre_collection_2026-11-18/request_receipt.json) · [Technical probe procedure](../pre_collection_2026-11-18/technical_probes.md)

## Later preflight update

We connected the collector to a live-capable transport and ran 30 simulated tests. Secure transport and archival behavior passed the offline checks. Current account limits remain unverified, and neither probe has been sent. [Live preflight report](../live_preflight_2026-11-18/README.md)

## Week 3 analysis preparation

We reran the 18 frozen-scoring tests and 12 transport tests successfully. We added a read-only re-scoring tool that verifies the archived request hashes, applies the frozen scoring rules, and keeps technical failures and missing slots separate from model errors. It exports an attempt index, trial-level results with seed IDs, position summaries, paired contrasts, and a two-panel figure that compares present and absent accuracy at both lengths. We tested it on a temporary synthetic archive with two probes and 60 baseline slots. The simulated outputs were used only to check the analysis code. We share no result tables or figures as NVIDIA observations.

Once real archive data exists, use Python 3.12 with the collector dependencies and Matplotlib to run the following command. The results directory must be new.

```sh
python docs/asi_retrieval_control_2026-11-16/collection_results_2026-11-18/analyze_archive.py \
  "$PRIVATE_ARCHIVE_DIR/collection.sqlite3" "$NEW_RESULTS_DIR"
```

The remaining gate is account-specific evidence for the exact key's account. A signed-in account rate-limit screenshot or an NVIDIA support response can provide model entitlement, dispatch limits and any rolling quotas or billing terms. If the portal does not show payload or hosted context caps, we need NVIDIA's confirmation that this endpoint can take 512,613 request bytes and 512,109 tokens including the output reserve, or equivalent authoritative account documentation. Confirm coverage for 62 initial requests and 19,846,262 input tokens, with a defined allowance for retries. We will not use an inference call to discover potential charges or limits. The frozen temperature-zero setting still needs the approved technical probe after the account gate clears.

[Offline analysis script](analyze_archive.py) · [Collector and account evidence fields](../live_preflight_2026-11-18/README.md)

## Account-owner report

On November 18, 2026, Phoebe reported that Diya, who manages the NVIDIA account, said the account uses NVIDIA's free service. This is our team's report of the account tier. The local configuration points to the public NVIDIA Build endpoint and contains no separate NVIDIA billing or deployment settings. An earlier authenticated catalog lookup listed the model and returned no account billing metadata. NVIDIA advertises free Developer Program prototyping, and its support guidance describes possible paid usage after the free allocation. We have no account-specific evidence of a zero-spend cap or confirmation that excess usage will be rejected without charges. We stopped before sending either probe. [NVIDIA program terms overview](https://docs.api.nvidia.com/nim/docs/product) · [NVIDIA support guidance on hosted free endpoints](https://forums.developer.nvidia.com/t/nim-question/364032)
