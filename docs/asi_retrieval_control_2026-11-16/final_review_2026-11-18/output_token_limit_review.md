# Eight-token output budget

**Local result: all exact answers fit.** The pinned tokenizer was loaded after checking the four archived tokenizer/template file hashes. The table reports counts with automatic special-token insertion disabled.

| Expected answer | Exact text | One leading space | One leading newline |
| --- | ---: | ---: | ---: |
| `E6F6P4` | 6 | 6 | 7 |
| `P2J2I9` | 6 | 6 | 7 |
| `K8O7G7` | 6 | 6 | 7 |
| `NOT FOUND` | 3 | 3 | 4 |

Each form decoded back to the intended answer after the allowed outer trim. The longest exact answer leaves room for two tokens at the configured cap. The longest tested newline-prefixed form leaves room for one, which can accommodate a single stop token. Tokenizers split and combine text based on their vocabulary, so character counts alone cannot tell us whether an answer fits. `NOT FOUND`, for example, has nine characters including its space and encodes as three tokens.

We recommend keeping eight tokens. This finding covers the target strings and tested prefixes with the local tokenizer. Extra prose, repeated whitespace, hosted differences, or internal generation overhead can still cause an output-limit stop. We still need to check hosted completion usage and stop behavior during the technical preflight. [Tokenizer configuration and archive source](../offline_audit.json) · [Measured token counts](validation_receipt.json)
