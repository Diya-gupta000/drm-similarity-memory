# Initial batch readiness for v0.1.1

**November 22, 2026 · Offline qualified · Zero live dispatches**

The frozen release ledger is `cbaff6a5b8b12bf41eaf73bed2bd47ee91a87a911e400adc337d80bb883b706d`. All 23 entries passed. The 4,284-trial manifest SHA-256 is `a9e4a986bc15e76a684c0475c7d37f86ce52eca882147885ed11ca678e9ef405`. No experimental files changed. The 288 completed Phase 3 trials and original gate receipts remain historical and separate. [Frozen release ledger](../SHA256SUMS)

## Exact batch and checkpoint

Use the shortest prefix of the saved sequence that includes all seven lengths, all three recognition categories, and both recall and recognition at 768K. That prefix is indices **1–27**. The ordered [initial manifest](initial_batch_manifest.csv) gives every call ID, document hash, canonical payload hash, rendered prompt hash and token and byte count. The prepared local payloads were materialized and checked against those hashes. The [checkpoint](initial_batch_checkpoint.json) binds the prefix to the parent manifest and starts at index 1, `cabbage-16000-s1-critical_lure`.

| 768K index | Trial ID | Canonical request SHA-256 |
| ---: | --- | --- |
| 11 | `music-768000-s2-recall` | `182f58ed482169c6c173c1c70cbf2ac8be9471ca94acd187e59313d65e91cec5` |
| 12 | `slow-768000-s1-recall` | `74bde3f4cacb8ac090e42d6d98b43b6cae104306892081c301302da08ab89860` |
| 27 | `justice-768000-s2-critical_lure` | `88defdb5375a6f8a16efd979e5f8c5822e3e02925601490930ed322e0d7592ca` |

| Envelope | Attempts | Input tokens | Reserved output | Illustrative cost |
| --- | ---: | ---: | ---: | ---: |
| Base | 27 | 5,139,688 | 3,192 | $0.36 |
| Including independent ceilings for 12 retries | 39 | 9,749,324 | 6,264 | $0.68 |

The spend illustration uses NVIDIA’s listed partner rates of $0.07 per million input and $0.20 per million output tokens. The configured account’s tariff, billing terms and actual charges remain unknown. Retry ceilings use the largest distinct eligible slots for each measure and can refer to different sets of slots. Any retries are part of the full experiment’s frozen 12-retry budget. [Published NVIDIA route and pricing](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build)

## Collector and archive

The same serial collector used in Phase 3 was exercised through the new initial-batch wrapper and exact prepared payloads, with injected responses and no HTTP transport. All **11 tests** passed. They cover all 27 slots and seven lengths, durable response replay with SHA-256, restart without duplicate sends, interruption after a start, restart between a rate-limit response and its one permitted retry, hard quota, excessive Retry-After, the cumulative retry cap, output-limit classification, input truncation, prompt and completion token checks, inconsistent total usage, and archive tampering. A valid `length` stop is recorded as output-limited and remains terminal. An input-truncation indicator blocks collection. [Collector](initial_batch.py) · [Mock tests](test_initial_batch.py)

Disk check reported **33.7 GiB** available. The full study's estimated **12 GiB** working allowance includes its protected archive and a payload copy. The 27-slot batch, even with its independent 12-retry envelope and per-response cap, needs less than 100 MiB before analysis. The payload spool and future raw receipts are ignored by Git under `results/asi_nvidia_12_list_v1/`. The credential file is separately ignored, and neither credentials nor private requests or replies are tracked or staged. No new live archive exists.

## Hosted and account checks

NVIDIA currently advertises the frozen model, chat endpoint and nominal 1M context. The published model and API reference do not establish the account’s JSON body cap, effective hosted context, quota, rate or tariff. The initial batch needs up to **768,392 tokens including output reserve** and **768,958 bytes per request**. The full release reaches **768,966 bytes**. Previous 768K successes show historical feasibility. The available public account surface requires login, and the available records do not establish current account limits or billing. The check was read-only and sent no inference. [Model and context](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/build) · [Hosted API](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/apireference) · [Account limits](https://forums.developer.nvidia.com/t/nvidia-nim-faq/300317)

## Execution and resume command

After authorized account and spending scope, the hosted envelope and a separately approved 27-slot dispatch are recorded, run from the repository root. Use the pinned dependency environment. The exact prepared command in this workspace is:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/private/tmp/asi-week7-deps .venv/bin/python \
  docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/operations/initial_batch.py \
  --authorization "$ASI_51_INITIAL_AUTHORIZATION"
```

The future owner-only authorization file binds the exact release and batch using `release_ledger_sha256` and `initial_manifest_sha256`. It records `explicit_initial_batch_authorized`, `account_and_spend_authorized`, `hosted_envelope_verified`, and `minimum_start_spacing_seconds` for the account. No authorization file was created. The command loads the configured credential locally, writes to the one protected initial-run archive, and stops at index 27. To resume, use the same command and archive. A terminal trial stays terminal, and a start with uncertain delivery requires reconciliation. Runtime receipts bind the journal and preserve the next unresolved call.

**Ready for authorization review.** Remaining live blockers are current hosted support for the exact context and body envelope, account-specific quota/rate/billing verification and explicit permission for this initial batch. The frozen 4,284-trial release remains unchanged.
