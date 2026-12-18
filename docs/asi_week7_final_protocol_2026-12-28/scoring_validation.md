# Scoring validation

The executable analysis imports the frozen pure functions directly. No scoring definitions changed. [Specification](../asi_nvidia_12_list_protocol_v1_2026-11-19/scoring_specification.md) · [Implementation](../asi_nvidia_12_list_protocol_v1_2026-11-19/score.py)

| Condition | Result |
| --- | --- |
| Recall exact identity, case, whitespace and repeated items | Casefold and collapse whitespace after comma split. Unique exact study matches earn one credit each. Duplicate excess counts separately. Exact order requires the normalized full response to match all 15 words in sequence. |
| Recall exact lure and foil | Count both as mentions. At least one exact lure occurrence is the false-recall indicator. Other lexical entries, including misspellings, receive no target credit. |
| Recall empty, bad delimiter or lexical format | Empty entries, digits, tags and disallowed punctuation invalidate the reply. Standalone NONE is a valid zero. Wordlike phrases can pass grammar and count as other entries. |
| Recall incomplete but normally stopped | A grammatical partial list scores the items actually returned. A provider output-limit stop is excluded even when its prefix looks complete. |
| Recognition | Trim outer whitespace and uppercase, then require one YES or NO label. YES means hit for the studied probe and false alarm for the lure or foil. Empty text, punctuation, extra labels and explanations are invalid. |
| Technical and missing | An unattempted slot is missing. Failed integrity, incompatible completion metadata or unknown finish maps to technical failure. Compatible length stops are capped. Denominators use valid trials and retain diagnostic statuses. |
| Retry | A runner must use a single terminal receipt per frozen slot; analyzer rejects duplicate and unknown IDs and mismatched payload hashes. Raw retries remain in the attempt ledger. |

The analysis consumes a terminal projection from the raw archive. Its `integrity_ok` field must be derived by an independently qualified collector from the raw HTTP, schema, identity and token checks. A compatible terminal archive and its projection remain required for scientific use. [Offline tests](validate.py) · [Archive contract](README.md)
