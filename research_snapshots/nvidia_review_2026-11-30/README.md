# ASI NVIDIA archive review for Diya

Verified November 30, 2026. The bundle reproduces scoring from saved responses offline. The frozen manifests record the model, stimuli, prompts, decoding, and payload digests. The hosted deployment would be needed to collect new responses.

| Experiment | Model | Frozen design | Verified |
| --- | --- | --- | --- |
| `asi-nvidia-drm-51-seven-lengths-v0.1.1` | `nvidia/nemotron-3.5-lightning-30b-a3b` | 51 lists at 16K, 32K, 64K, 128K, 256K, 512K, and 768K document tokens | 586/4,284 valid, including 148 recall and 438 recognition |
| Phase 3, `asi-nvidia-drm-v1.0.0` | `nvidia/nemotron-3.5-lightning-30b-a3b` | 12 lists at 128K and 512K | 288/288 valid, including 72 recall and 216 recognition |
| Exploratory NVIDIA Nano Omni recognition replication, `nvidia_nano_omni_recognition` | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | Anger, Sleep, and Sweet at 16K, 32K, 36K, 48K, and 60K. Recognition only. | 404/405 valid across 417 attempts. One terminal timeout and 12 retryable HTTP 429 responses. |

Both frozen Lightning protocols use digit filler, three seeds, ordered recall, and three binary recognition probes per document. Phase 3 studied Car, Cold, Command, Cup, Fruit, Justice, Lion, Long, Mutton, Needle, Pen, and Window. The Nano Omni pilot used digits, lowercase a, and at signs. Its recognition prompts and decoding are identical to its matched tagged-recognition Lightning pilot after replacing the model ID. The verifier checks this for all 405 IDs using both archived payload sets.

## Overlap and missing records

- Phase 3 and v0.1.1 share 288 planned call IDs and 72 byte-identical documents. Of those IDs, 38 have responses in both experiments. Phase 3 recall starts with “Read only the supplied study document,” while v0.1.1 uses “Consult only the supplied study document.” Recognition wording also changed. All 288 request digests differ. Pooling Phase 3 responses into v0.1.1 would break the frozen protocol.
- The Nano Omni pilot and v0.1.1 share 18 document digests and three list names. They share zero call IDs and zero request digests. The Nano Omni pilot and Phase 3 share zero call IDs, document digests, or request digests. The pilot's paired Lightning payloads belong to the separate tagged-recognition study.
- The superseded 51-list v0.1.0 manifest shares all 4,284 IDs with v0.1.1 and exactly 1,071 same-ID request hashes, all recall. Of those matched slots, 148 completed under v0.1.1. These matches represent compatible requests across the two manifest versions, with the observed records counted once under the v0.1.1 archive.
- One original slot 36 attempt has a verified request and a dispatch record with no verified response. Its replacement used the same payload and is the sole counted result for slot 36. The 586 checkpoint and all 288 Phase 3 results were recovered. Slot 587, `flag-16000-s2-critical_lure`, heads the 3,698 uncollected slots.
- The local search did not locate a manifest or archive named `nvidia_nano_omni_all_lists_2026-11-09`. Its reported 4,896-trial design, verified completion count, and compatibility remain unverified. The 288 independently replayed trials here are Phase 3 Lightning.

## Files for review

- `docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22/` contains the original frozen ledger, configuration, trial and document manifests, stimulus table, reuse audit, and scoring code. `checkpoint_586_trial_scores.csv` is the offline replay of the 586 completed trials with the remaining slots labeled missing. `operations/` includes the initial batch, interruption, restart, and next-500 reports.
- `docs/asi_nvidia_12_list_protocol_v1_2026-11-19/` contains the Phase 3 frozen ledger, configuration, trial and document manifests, 12-list stimulus table, and scorer. `docs/asi_phase3_expanded_experiment_2026-11-22/completed_results/` contains the validation receipt, scores, and summaries.
- Under `results/asi_nvidia_12_list_v1/raw_responses/`, `51-v011-initial`, `51-v011-suffix`, `51-v011-controlled-restart`, and `51-v011-next-500` contain the Lightning v0.1.1 attempts. `v1-initial-four-authorized` and `v1-authorized-suffix` contain the Phase 3 target attempts. These include exact request and response bytes and the journals or per-attempt receipts needed to bind and score them. The selected offline preparation files support the replay.
- `results/nvidia_nano_omni_recognition/` contains the pilot manifest, configuration, payloads, scored results, and consolidated raw log. `results/nvidia_tagged_recognition/` supplies the paired Lightning reference manifest and payloads. Nano Omni uses a sorted-JSON payload digest, while the two frozen Lightning protocols hash the archived wire bytes.
- `SHA256SUMS` binds every file in the export. The original frozen release ledgers are also preserved. The export omits credentials, authorization records, and files unrelated to reproducing the saved model results.

## Offline replay

Use Python with `jinja2` and `tokenizers` available. From the extracted directory, run `shasum -a 256 -c SHA256SUMS` and then `python -B verify_offline.py`. The script creates temporary files for historical replay and regenerates scores for comparison. It makes no API requests.
