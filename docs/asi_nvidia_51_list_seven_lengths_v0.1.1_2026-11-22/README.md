# ASI NVIDIA 51-list seven-length release v0.1.1

**November 22, 2026 · 51 lists · 1,071 documents · 4,284 planned target calls**

The uniform recognition amendment uses “Is the probe present as a complete study item in the document?” and “Respond YES if the probe is present. Respond NO if the probe is absent.” It removes “English” from the recognition instruction. The amended recall wording and all stimuli, prompts outside the specified changes, seeds, positions, decoding and scoring are preserved. The seven lengths are 16K, 32K, 64K, 128K, 256K, 512K and 768K.

- [Protocol and dispatch sequence](protocol.md) · [Readiness and cost report](readiness.md) · [SHA-256 ledger](SHA256SUMS) · [Release record](release_record.json)
- [Configuration](configuration.json) · [Stimuli](stimuli.csv) · [Documents](document_manifest.csv) · [Target ledger](trial_manifest.csv) · [No-reuse audit](phase3_reuse_audit.csv)
- [Lexical audit](lexical_audit.json) · [Independent verification](independent_verification.json) · [Budget by length](budget_by_length.csv) · [Exact budget receipt](budget_receipt.json)
- [Analysis notebook](analysis_notebook.ipynb) · [Scorer and plot](analyze.py) · [Offline tests](validate.py)

The [v0.1.0 candidate](../asi_nvidia_51_list_seven_lengths_2026-11-22/README.md) is superseded and preserved. The 288 Phase 3 observations are separate historical results. The machine configuration's candidate lifecycle flag denotes pending live release. The protocol and manifest freeze are established by this version’s checksum ledger and validation receipts. Live execution needs separate approval.

## Reproduction

Use a scratch copy of this directory together with its sibling historical directories and the pinned tokenizer and WordNet archive. The builder reads the original protected Phase 3 archives to audit reuse. Avoid regenerating files over a released copy.

```sh
release=docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22
python "$release/build.py" PATH_TO_PINNED_TOKENIZER
python "$release/lexical_preflight.py"
python "$release/verify_release.py" PATH_TO_PINNED_TOKENIZER
python "$release/validate.py"
python "$release/materialize.py" doctor-768000-s1-studied_word NEW_LOCAL_PAYLOAD_FILE
```

The notebook consumes reconciled terminal receipts. Set `ASI_51_TERMINAL_RECEIPTS` and `ASI_51_ANALYSIS_OUTPUT` in its environment. Test figures use invented inputs and are removed from scratch.
