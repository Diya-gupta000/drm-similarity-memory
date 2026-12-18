# Offline validation record

**November 22, 2026. Synthetic analysis replies and technical gate requests only.**

| Check | Result |
| --- | --- |
| Published human inputs | Frozen dataset and human criterion checksum inventories passed. The full human-arm runner reproduced and compared the approved core and supplementary outputs. The main RMSEs and paired intervals were checked against their canonical CSVs and the hybrid against the saved tables at `044ef889`. |
| 12-list selection | Reproduced seven artifacts and verified 51 audit rows, 12 selected rows and coverage of all nine selection cells. |
| Frozen release | Ledger SHA-256 `ccb1b12269d9c1de9bc9adbad87794879f5884f46176003dcaab210ec04a6531`. All 13 entries passed. Checked all 72 document roster cells, 288 call joins, unique request and rendered-prompt digests, frozen shuffle, task labels and ideal output caps. The full pinned build independently regenerated all five frozen machine artifacts byte for byte, including every rendered prompt and canonical payload digest. |
| Invented gate build | Two generated documents and four canonical request files. Repeated roster digest `b0a11cde3d371dd8aa23ae01e8d030fd3d16ef36a515455032474bcb0f4d79cf`. No gate receipt from NVIDIA exists. |
| Frozen scorer | Direct tests for normalization, unique identity, duplicate handling, exact lure and foil, misspelling, malformed entries, NONE, capped and failed outputs, and missing slots. |
| Raw-archive projector | Mocked 503 followed by one successful retry gives one terminal record. Unmatched start, duplicate attempts, path traversal, body hash mismatch, provider-ID and token mismatches are detected. Replay performs no dispatch. |
| Notebook and analysis | Executed in a Jupyter kernel and inspected the diagnostic tables and SVG output. 287 invented receipts covered all 288 planned slots with 284 valid, one missing, one malformed, one capped and one technical failure. |
| List and uncertainty outputs | 120 list cells, 72 seed cells and 84 list-level contrast rows. The fixture exercised 12 eligible primary lists and 10,000 finite bootstrap draws. Its constructed association and interval are test outputs. An empty fixture gives an undefined primary correlation. |
| Historical NVIDIA checks | Existing retrieval-control tests passed (30 tests and 32 subtests). The order/filler validator passed seven edge cases, 1,125 records, recognition tallies and seven regenerated artifacts. |
| Other local tests | All 325 Git-tracked repository tests passed. Existing November scientific-audit and Qwen preparation tests passed with the documented archived input (22 passed, one optional check skipped). An expanded local suite had 457 passing tests, one skip and 18 Week 6 failures or setup errors that depend on an absent approval worksheet export or reviewer PDF. |

Reproduce the session checks with [validate.py](validate.py), [the notebook](analysis_notebook.ipynb) and the [freeze’s builder instructions](../asi_nvidia_12_list_protocol_v1_2026-11-19/offline_validation_report.md). The synthetic analysis and raw fixture outputs stayed outside the scientific results directory. The notebook is delivered with outputs cleared so it can be run fresh.
