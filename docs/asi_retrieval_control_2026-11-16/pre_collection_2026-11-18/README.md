# ASI pre-collection readiness

**November 18, 2026 · CONDITIONAL GO. The scoring core and probe payloads are ready offline. Collection requires documented approval and a successful hosted preflight.**

We retained the original 60-call baseline without optional modules. The request builder checked the frozen document SHA-256 hashes and reconstructed all 60 canonical payload hashes from the 30 locally regenerated texts. The two separate technical requests also matched the document, payload and rendered-prompt hashes in our final-review receipt. No request was sent. [Original protocol](../protocol.md) · [Final review](../final_review_2026-11-18/README.md) · [Request receipt](request_receipt.json)

## Offline collector and scorer

The 18 automated tests passed on Python 3.12.14. We used simulated response bodies, statuses and transport events. Tests cover exact and wrong codes, `NOT FOUND`, absent-label false alarms and distractor copies, empty and malformed text, output-limit stops, unusual stop reasons, timeouts, 429 and 5xx errors, identical retries, duplicates, late responses, missing trials, and model and token-count mismatches.

The scorer uses the frozen code pattern and outer-whitespace rule. Incorrect normal replies, including empty and malformed replies, stay in the technically completed denominator. Infrastructure failures, model and token mismatches, abnormal stops, output-limit stops, and missing slots stay separately labeled and outside that denominator. Exact success is also reported over all planned slots. A simulated run with one correct reply, one malformed reply, one empty reply, one rate-limit failure, and one missing slot produced **1/3 technically completed and 1/5 planned**. These counts illustrate the scoring rules and contain no experimental outcomes.

The offline retry controller reuses the exact serialized request for at most one transient retry. Simulated tests verified that it invokes the wait hook before the retry and retains both attempts. Reconciliation keeps the first terminal disposition, quarantines duplicates and late responses, and preserves the supplied metadata. The implementation is ready to connect to the approved transport. That connection must enforce the approved timeout, concurrency, and rate limits, interpret `Retry-After`, and persist raw response bodies and sanitized metadata. The offline tests used an injected dispatcher and did not exercise a live scheduler, archival transport, credential flow, or wall-clock delays.

The records that were reviewed contain no documented approval of the final package or authorization for either technical probe. We prepared this package with AI assistance. Automated results are labeled as such, and the package records no human sign-off. [Proposed scoring specification](../final_review_2026-11-18/scoring_specification.md) · [Collector and scorer](collector.py) · [Tests](test_collector.py) · [Test output](test_results.txt)

## Expected API usage

| Scope | Requests before retries | Input tokens | Maximum reserved output tokens |
| --- | ---: | ---: | ---: |
| 128K experimental slots | 30 | 3,843,030 | 240 |
| 512K experimental slots | 30 | 15,363,030 | 240 |
| Experimental baseline | 60 | **19,206,060** | **480** |
| Separate technical probes | 2 | 640,202 | 16 |
| Combined | 62 | 19,846,262 | 496 |
| Combined ceiling if every request is sent twice | 124 | 39,692,524 | 992 |

The table uses the rendered input lengths of 128,101 and 512,101 tokens. Each request reserves eight output tokens. Report actual service usage from the saved response records, including potentially billable timed-out requests. At published or account-specific per-million prices, multiply verified input and output usage in millions by their respective rates. NVIDIA describes hosted catalog access for development and prototyping. We have no verified rate card, billing unit, remaining credits, quota, rate/concurrency limit, request size cap, or effective context limit for our account. We cannot quote a dollar total. The advertised model capacity of up to 1M tokens is a model specification. Our two probes check the required request sizes for this experiment. [NVIDIA Catalog quickstart](https://docs.api.nvidia.com/nim/docs/api-quickstart) · [NVIDIA hosted deployment guidance](https://docs.api.nvidia.com/nim/docs/run-anywhere) · [NVIDIA model card](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard)

## Remaining gates

1. Record the team's adoption of the exact 60-call protocol, scoring specification, and decoding configuration. Document Diya's and Dr. Johnson's decisions and any required disclosures.
2. Confirm quota, spending, timeout, and rate limits and connect a transport that archives sanitized evidence. Obtain separate permission to send the two probes.
3. Pass both authorized technical probes with the exact settings and server/local token agreement. Resolve any rejection of temperature zero, size limit, truncation warning, or metadata mismatch before collection.
4. Record the team's release decision after preflight. The two probes remain outside the 60 experimental trials.

[Approval checklist](approval_checklist.md) · [Technical probe procedure](technical_probes.md) · [Local request builder](prepare_requests.py)
