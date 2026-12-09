# Parallel collection and restart

The offline preflight replayed the 586 valid archived trials and verified the 3,698 remaining frozen request payloads. Slot 587, `flag-16000-s2-critical_lure`, is first. Historical verified usage is 140,096,168 input and 5,106 output tokens. Slot 36 retains the original unverified attempt and its sole scored replacement. The separate Phase 3 archive stays separate.

## Credentials and limits

The configured endpoint is NVIDIA's frozen chat-completions URL. Place approved active credentials in repository-root `auth.json` with file mode 0600. Its schema is `{"NVIDIA_API_KEYS": ["<approved credential>"]}`. The loader also accepts an injected JSON array via `NVIDIA_API_KEYS` or a single injected `NVIDIA_API_KEY`. It leaves existing files untouched. The historical dotenv is outside this workflow. Never reuse exposed keys. Require collaborator confirmation that the credential is a secure, active, authorized replacement. Keep credentials and private account configuration out of Git. The root credential file is ignored, and the protected archive and authorization records are ignored separately.

No new-run credentials were configured at the time of preflight. Their account grouping, quotas, tariff and billed cost are unknown. Without verified provider limits use a single shared pool, two workers maximum, and at least five seconds between starts both globally and for that pool. Distinct account allocations and more than two workers require documented limits and authorization. Use `requests_per_minute` and `tokens_per_minute` in the global policy and relevant accounts where applicable, alongside the cumulative attempt and token ceilings. Record stricter applicable provider limits in those fields. The scheduler reserves planned input and maximum output before dispatch, including unknown outcomes. Its illustrative cost warning uses partner example rates and cannot bound actual billing exposure.

For 3,698 trials without retries, reserve 947,402,047 input and 258,488 output tokens. With up to 11 remaining retries, independent maxima are 3,709 attempts, 955,851,576 input and 261,304 reserved output tokens. The estimates exclude possible historical usage from the original slot 36. Using the prior 500-trial mean latency for each length and five-second global spacing, a deterministic scheduling estimate gives 21.7 hours at one worker, 11.3 hours at two (1.9×), and 6.5 hours at four (3.4×). These are scheduling estimates based on serial latency, and four-worker live performance remains untested.

## Authorization and one-command collection

Create an owner-only authorization file at `results/asi_nvidia_12_list_v1/validation_logs/51-v011-parallel-authorization.json` after explicit approval. Bind these fields:

- `manifest_sha256` is `a9e4a986bc15e76a684c0475c7d37f86ce52eca882147885ed11ca678e9ef405`.
- `checkpoint` is `586`. `endpoint` is `https://integrate.api.nvidia.com/v1/chat/completions`.
- `live_authorized` and `billing_risk_accepted` require explicit approval covering this run. For a hard-dollar requirement obtain an enforceable account cap or a verified tariff and billing controls.
- `attempts`, `input`, `output` are the authorized global ceilings. `retries` defaults to zero and may be approved up to 11.
- `concurrency` defaults to two. `spacing_seconds` defaults to five. If `verified_account_limits` is true, include `limit_evidence` referencing verified account limits. More than two workers additionally requires `parallel_performance_reviewed` after reviewing observed performance.
- `credentials` lists assignments in the same order as the loaded keys. Each has a nonsecret `alias`, an `account`, `authorized` and `not_exposed` set true, and a `source` of `operator` or `collaborator`. A collaborator entry requires `active_replacement_securely_shared` set true.
- `accounts` maps account labels to `attempts`, `input`, `output`, optional `spacing_seconds` and `concurrency`, and any applicable rolling rate limits. Use the single account label `shared` when account limits are unverified.

### Documented credential exposure exception

For previously exposed credentials, keep `not_exposed: false` and document their actual source. The existing replacement confirmation still applies to ordinary collaborator credentials. The exposure exception has its own account-owner attestation, so it does not require describing an exposed key as a securely shared replacement.

The applicable account owner records the attestation in the local, Git-ignored, owner-only `0600` run authorization file. Use the separate `credential_exposure_exception` object with the owner's name in `account_owner`, `ownership_basis: "self_attested"`, and both `owner_authorizes_use: true` and `owner_accepts_exposure_risk: true`. Self-attestation records the owner's claim and does not verify NVIDIA account ownership. Each credential still needs a matching, authorized assignment in the order returned by the credential loader. Set `ordered_credential_sha256` to the SHA-256 digests of the exact configured key strings encoded as UTF-8, in that same order. Compute and store the digests locally and keep them in the protected authorization record. Reordering or substituting a key invalidates the binding.

The exception is limited to the frozen release, endpoint, and 586-trial checkpoint in the existing authorization. It requires the single `shared` pool, two workers, five seconds of global and account dispatch spacing, the existing attempt and token ceilings, and the existing billing-risk acceptance and illustrative warning. A provider limit signal still pauses or stops work under the collector's ordinary rules. Usage by anyone else who obtained an exposed key remains outside the collector's control.

Once authorized, run from the repository root:

```sh
caffeinate -i env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/private/tmp/asi-week7-deps \
  .venv/bin/python docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/operations/parallel_collection.py \
  --authorization results/asi_nvidia_12_list_v1/validation_logs/51-v011-parallel-authorization.json
```

The same command resumes a clean interruption with the same credential ordering and authorization. The macOS assertion is tied to this process and prevents idle system sleep. Keep the Mac powered and awake with the lid open. For an offline preflight omit both `caffeinate -i` and `--authorization` with its path. No new process is scheduled automatically.

The protected parallel archive publishes `status.json` with progress, budgets, latency, aliases and unresolved dispatches. Each request has a durable start and an independently checked finish. On interruption or error, the runner stops new starts and drains existing work when the OS permits. A missing or ambiguous completion requires explicit reconciliation. The only automatic retry is an explicit HTTP 429 with usable Retry-After, authorized retry budget and no quota or billing signal. The entire pool pauses and the same credential handles the retry. Other provider or parser errors stop collection. A hard termination can leave requests unresolved.

The runner replays prior and new archives, requires 4,284 unique valid receipts, then invokes frozen scoring, list tables, bootstrap estimates, and length figures. It adds paired lure-minus-foil effects, lure intrusions, human and BAS associations, and a sensitivity analysis excluding the original 12 lists. Offline tests use synthetic data without creating final scientific results.

### Slot 587 recovery after the archived HTTP 403

Use the protected `51-v011-slot-587-recovery-authorization.json` only after obtaining the applicable owner's permission for the specific credential that passed the separate authentication test. It is bound to the local owner-only `.env` credential and to the original authorization and all five files of the archived slot 587 rejection. The recovery loader reads only the repository `.env` for this authorization. It leaves the three-key `auth.json` and the original run authorization untouched. The original rejection still consumes one shared attempt and its token reservations.

The collector writes a separate recovery authorization binding and adds `flag-16000-s2-critical_lure.2` with the exact frozen payload. It waits for independent validation of that response before allowing any subsequent trial to dispatch. Replay preserves both attempts and counts the valid response once. A further rejection or unresolved dispatch stops the run. Use the same `caffeinate` command with the recovery authorization path and an available Python dependency directory containing the pinned tokenizer and Jinja2.

### Recovery after the ambiguous connections at slots 605 and 606

Use the separate `51-v011-slots-605-606-recovery-authorization.json`. It extends the existing slot 587 authorization and retains both earlier archive bindings. It binds the two original connection-failure receipts and explicitly accepts the possibility that NVIDIA processed them and may bill both originals and replacements. The collector charges both original attempts, permits only the two named `.2` attempts under this extension, and validates both before starting slot 607 or later. A second ambiguous result stops collection for reconciliation.

Run with `/usr/bin/caffeinate -is` around the collector process. Keep the Mac's lid open, connect stable external power, and keep the internet connection available. Verify that macOS reports external power and the system-wide `PreventSystemSleep` assertion is active. `-i` prevents idle sleep, and `-s` is effective on AC power. This setup does not change persistent power preferences. The earlier `caffeinate -i` launch encountered clamshell sleep while on battery.

### Overnight recovery proposal for slot 903

The protected proposal directory contains the request bytes for `river-256000-s3-studied_word.2` and the digests of the original attempt files. The original connection error is ambiguous. It logged no HTTP status, headers, or response body. Its 240.237-second wall time is consistent with the configured 240-second read window, but does not prove when or why the connection failed. The connect/TLS setup uses 25 seconds, and each request uses a new HTTPS connection. Keep those settings unchanged. Connection pooling would not resolve unknown provider outcomes. NVIDIA documents polling after a 202 with a provider request ID, which this attempt lacks. A 202 or other nonqualifying response still stops the collector for review. See the [NVIDIA Lightning API reference](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference).

Only add an `overnight_recovery` object to a copy of the previously bound connection-recovery authorization once the account owner explicitly approves slot 903 and its potential duplicate usage and billing. Record that approval alongside `slot_903_replacement_authorized: true`, `slot_903_duplicate_usage_accepted: true`, and `slot_903_artifacts` containing the five original file digests from the protected proposal. Keep the new authorization local, Git-ignored, and owner-only. The collector validates the parent authorization binding, replays all original attempts and reservations, and waits for the separately authorized slot 903 replacement to validate before advancing. It never sends a third attempt for a slot.

An optional `automatic` object requires separate owner consent, `owner_authorized: true`, and the actual value of `duplicate_usage_accepted`. The proposed maxima are two aggregate replacements, 1,537,000 reserved input tokens, 512 reserved output tokens, a stop at the third recoverable-class failure in the extension even if they are nonconsecutive, and a 120-second backoff cap. The corresponding fields are `attempts`, `input`, `output`, `failure_limit`, and `max_backoff_seconds`. These reservations are part of the original global and shared-pool ceilings and retry limit. Consent for slot 903 alone leaves future automatic recovery disabled.

With the automatic policy enabled, a recorded pre-send connection failure can be replaced. An ambiguous connection or timeout, or HTTP 500, 502, 503, or 504, requires explicit duplicate-usage acceptance because inference may already have occurred. An HTTP 429 requires a valid `Retry-After` value within the cap. Eligible replacements use exponential backoff with deterministic per-attempt jitter, yielding 10–15 seconds for the only allowed replacement unless the provider requires a longer delay. The original request is always charged to the ledger. TLS and protocol failures, authorization failures, billing or quota signals, an incomplete archive, or a failed replacement stop the run. An archive with no durable finish never automatically replays.

Watch the protected `status.json`. It includes active attempts, retry and budget counters, unresolved and historically unknown outcomes, last successful response time, backoff deadline, and state. `validated` means the archive is complete and analysis is pending. `complete` means the analysis finished, including `frozen-analysis/completion_report.md`. A stale status can indicate a process exit, so confirm that the process is alive before treating it as running. There is no automatic process restart or notification configured.

### Skip-and-revisit first pass

The separate `51-v011-skip-revisit-authorization.json` binds the existing approved run and the unchanged slot 903 attempt. This is an alternative to the proposed overnight retry policy. It sends only previously unattempted slots in frozen manifest order, uses the existing two workers and shared five-second spacing, and disables replacement dispatch during the first pass. A durable start survives a restart as an attempted slot. Isolated connection failures, transient HTTP failures, and responses that fail the frozen output format are deferred and never counted as valid. HTTP 429, authorization failures, billing or quota restrictions, archive or integrity errors, exhausted ceilings, and three failures among ten first-pass outcomes pause dispatch.

`status.json` reports the valid count, unattempted count, unresolved slots, in-flight attempt IDs, and first-pass attempt count. `first-pass-finished` means there are no unattempted or in-flight slots and `first-pass-report.json` lists the unresolved records. `complete` requires all 4,284 valid trials plus analysis closeout. An old status file cannot establish a live process. Keep Codex running while it owns the collector, and keep the Mac plugged in, open, and online with the `caffeinate -is` assertions active.

### Network gate and one-time clearance

The protected network-clearance authorization binds the existing first-pass authorization, the preserved stop snapshot, and the original four pre-send failure records. The recorded disassociation and pre-send cluster count as one connection incident. The original failures and reservations remain in the archive. The clearance only permits the same unattempted slots and does not allow replacement requests.

At launch and after a connection failure without a provider HTTP response, the collector blocks new sends and drains workers. It checks the NVIDIA HTTPS origin via an unauthenticated HEAD to the origin root, with no redirect or scientific payload. An HTTP response can establish reachability but cannot prove model access. At most six unsuccessful probes are allowed with 5, 10, 20, 40, and 60 seconds between probes. A recorded HTTP 429 or 503 causes a stop. Six recovered incidents in a rolling hour also stop dispatch on the next incident. Probe outcomes persist across process restarts, and no probe adds a scientific attempt or a token reservation. A post-send connection failure remains provider-outcome-unknown even when a failed health check groups it with a demonstrated connectivity incident. All seven original unresolved attempts stay deferred.

The live status exposes the backoff deadline and `awaiting_nvidia_reachability`, along with the probe count and the number of recovered incidents. Use the existing external-power, open-lid, and `caffeinate -is` launch checks. No permanent power or network settings are changed.

### Provider review after slot 1618 HTTP 429

The archive retains the generic 429 and the request ID, plus an immutable copy of the stopped status. No `Retry-After` was retained. The response does not specify whether the limit was request rate, token rate, concurrency, shared capacity, or account quota. Review the account's current Build limits and access status, or ask NVIDIA to interpret the saved request ID. A successful unauthenticated HTTPS reachability check alone does not clear a provider restriction. See [NVIDIA hosted endpoint guidance](https://docs.nvidia.com/aiq-blueprint/latest/resources/troubleshooting.html) and the [NVIDIA NIM account limits FAQ](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317).

The protected `51-v011-slot-1618-provider-clearance-DRAFT.json` is deliberately disabled. Activate a separate record only when unattempted-only continuation is authorized and a basis for continued access is recorded. An independently verified provider confirmation uses `access_confirmed: true`. The collector can also accept `reported_support_resume: true` with `access_confirmed: false` for this exact generic 429 after the cooldown. Describe the report and its limits in `evidence`. A support attachment is optional. The reported path does not clear any quota, billing, or later rate-limit response. The draft binds the unchanged network-clearance authorization, stop snapshot, and all five original attempt files. It does not grant a replacement for 1618 or any other unresolved slot. For the initial restart, use one worker and at least 15 seconds between starts. If NVIDIA supplies a lower shared request or token ceiling, enter it in `provider_clearance`; the stricter rolling caps apply to the same shared account, and oversized frozen requests remain blocked. The original account and experiment ceilings stay unchanged.

Use a local floor of 15 minutes after the original rejection, or later if NVIDIA directs. This floor does not establish a provider reset time. Keep a subsequent 429 stopped and honor any response-specific `Retry-After`. If there is another 429 without a header, pause for provider or account review. Use at least 30 minutes locally for a later approved attempt, or longer as indicated by the provider. Neither waiting nor a HEAD probe authorizes automatic resumption. Before a separately approved start, confirm external power, open lid, active `caffeinate -is` assertions, and endpoint reachability.

### One-time clearance of an exhausted network probe window

A top-level `reachability_resume` record extends the existing provider clearance
for the same unattempted-only first pass. It binds the preserved
`first-pass-reachability-stop-2026-12-03.json` snapshot and the six failed probes
ending at `last_probe_sequence`. The collector still requires a fresh successful
HTTPS probe before dispatch. This clearance applies to the identified probe
window only, so any later six-probe exhaustion stops collection again.

The optional `bounded_429` policy requires separate explicit account-owner
approval. A network-only clearance leaves it disabled and any new HTTP 429
stops collection.

### Battery operation

The battery guard supersedes the earlier AC-only launch instructions. Keep the
lid open and run with `caffeinate -is`. Verify the process-bound idle-sleep
assertion. The system-sleep assertion is effective only on external power, and
battery operation does not guarantee that macOS will stay awake.

The collector checks the battery controller before dispatch. On battery, charge
below 20% pauses new attempts while active requests finish. After a low-battery
pause, confirmed external power or at least 30% charge permits continuation.
The pause is retained across restarts in `status.json`. Unavailable telemetry
blocks new requests until a valid reading returns. The battery guard does not
change provider cooldown, restart privileges, request spacing, or reservations.

### Subsequent provider clearance

A `subsequent_provider_clearance` extends the already-bound network-only
restart. It names one archived first-pass HTTP 429, binds all its attempt
artifacts and the preserved stop snapshot, and requires a documented basis
for continuing. Record a report of provider guidance as reported evidence.
Use one worker with at least 30 seconds between starts and a local wait of at
least 30 minutes from the rejection, or longer if NVIDIA directs. Stricter
request and token limits from either clearance still apply. The cleared slot
stays unresolved, and any new 429 stops collection.

### Exponential HTTP 429 recovery

This optional policy requires distinct recorded owner authorization and a
documented basis for automatic continuation after future 429s. A
`bounded_429` record with `exponential_backoff: true` requires
`owner_authorized: true`, `future_recovery_permitted: true`,
`minimum_seconds` (normally 120), nonempty `evidence`, and an
`initial_stop` binding the December 5 stop snapshot and its attempt files.
It extends the already-bound second provider clearance and uses the sole
authorized credential with at least 30 seconds between starts. For the
December 5 clearance, preserve the original stop separately as
`dec05-provider-stop.json` and record its digest, the exact attempt ID,
all five artifact digests, and a `not_before_unix` at least 30 minutes
after the rejection or later if NVIDIA directs.

The collector reconstructs the deadline and strike count from the archived
first-pass attempts on restart. Local backoff doubles with replay-stable
jitter and caps at 30 minutes. A longer valid Retry-After takes precedence.
Two consecutive rate-limit cooldowns are permitted before the third 429
requires manual review. Five consecutive valid responses reset the strike
count. All rejected slots stay deferred. Authentication, provider billing
and quota restrictions, and archive and budget safety stops still apply.
An upgrade to the notification watcher adds deduplicated cooldown and
resume alerts alongside the existing stop and completion alerts.

### December 5 three-429 manual clearance

The `manual_429_clearance` extension binds the previously recorded automatic
recovery authorization, the separate `dec05-three-429-stop.json` snapshot,
and all artifacts of the third rejection. The collector must reconstruct the
three-strike stop from the archive before it can apply the clearance. The
clearance starts a new strike count at that exact boundary while preserving
all earlier attempts and reservations. After the 30-minute local hold,
use one worker, at least 90 seconds between starts, and a 600-second initial
cooldown. The existing Retry-After treatment, five-valid reset, three-429
stop, and usage ceilings apply. This extension clears one specific stop.

### Eight approved pre-send replacements

The `replacement_batch` authorization adds only slots 1493, 1494, 1633,
1634, 3205, 4143, 4180, and 4244. It binds the existing authorization and
the exact pending review manifest. Collect with the same archive lock,
single credential, one worker, 90-second dispatch floor, and 600-second
initial provider cooldown. The first-pass report remains unchanged.
Archive each authorized replacement under its distinct `.2` attempt ID
and write the reconciliation outcome separately. Any interrupted
replacement requires review before it can be counted.
