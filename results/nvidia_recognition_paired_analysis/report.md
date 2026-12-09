# Paired error analysis of Lightning and Nano Omni

Nano Omni answered YES less often on the 404 valid matched trials. All 24 disagreements went from Lightning YES to Nano Omni NO. Fifteen changes corrected Lightning false alarms to the absent Anger lure with continuous `a`. Nine changes introduced misses on present studied words with continuous `@` at 48K or 60K. These are separate outcomes in the exploratory tagged pilot.

The audit matched all 405 trial definitions by original ID, material path and document hash, filler, length, seed or repeat, DRM list and probe. It checked 75 document hashes and 225 distinct pairs of payloads. The two payloads in each pair differ only in model ID. Labels were read independently from the saved API bodies. Nano Omni timed out on `sweet-16000-at_sign-3-studied_word` (probe `nice`). Lightning answered YES correctly on that trial. The pair was excluded from every paired denominator and the timeout remains an infrastructure failure. Twelve earlier HTTP 429 attempts recovered and contribute one terminal response per trial ID.

## Paired confusion matrices and rates

| Probe | Expected | Lightning YES | Lightning NO | Nano Omni YES | Nano Omni NO |
|---|---|---:|---:|---:|---:|
| Present studied word | YES | 134 | 0 | 125 | 9 |
| Absent critical lure | NO | 15 | 120 | 0 | 135 |
| Absent unrelated foil | NO | 0 | 135 | 0 | 135 |
| **Total** | | **149** | **255** | **125** | **279** |

| Measure | Lightning | Nano Omni | Nano minus Lightning |
|---|---:|---:|---:|
| Overall YES | 149/404 (36.9%) | 125/404 (30.9%) | −5.9 pp |
| Studied-word hit rate | 134/134 (100%) | 125/134 (93.3%) | −6.7 pp |
| Critical-lure false YES | 15/135 (11.1%) | 0/135 (0%) | −11.1 pp |
| Unrelated-foil false YES | 0/135 (0%) | 0/135 (0%) | 0.0 pp |
| Accuracy | 389/404 (96.3%) | 395/404 (97.8%) | +1.5 pp |

The models agreed on 125 YES and 255 NO responses. There were no Lightning NO → Nano Omni YES disagreements.

## Where the models differed

| List | Lightning lure false YES with `a` | Nano Omni studied misses with `@`, 48K | Nano Omni studied misses with `@`, 60K | Paired accuracy, Lightning → Nano Omni |
|---|---:|---:|---:|---:|
| Sleep | 0/15 | 1/3 | 2/3 | 135/135 → 132/135 |
| Anger | 15/15 | 2/3 | 3/3 | 120/135 → 130/135 |
| Sweet | 0/15 | 1/3 | 0/3 | 134/134 → 133/134 |

- **Continuous `a`.** All 15 disagreements were on the absent `anger` probe. Lightning said YES on all three repeats at each length from 16K to 60K. Nano Omni said NO on every one. Both models recognized all present probes with this filler.
- **Seeded digits.** Both models answered every one of the 135 paired trials correctly, with agreement across all three seeds.
- **Continuous `@`.** Nano Omni recognized 5/9 studied probes at 48K and 4/9 at 60K. Both models recognized all available studied probes at the three shorter lengths. At 48K the misses were Sleep `blanket` on repeat 2, Anger `wrath` on repeats 1 and 3, and Sweet `nice` on repeat 3. At 60K they were Sleep `blanket` on repeats 2 and 3 and Anger `wrath` on all three repeats. Some byte-identical repeated requests yielded different labels. Both models rejected every absent probe with this filler.

The [trial-level disagreements](disagreements.csv) link each of the 24 rows to its raw records and payload hashes. Diya's earlier Lightning recall run returned the exact studied word in all nine matched documents where Nano Omni later missed it, and omitted the absent `anger` lure in all 15 matched recall responses. This is a different task and model comparison. It confirms that those studied words were available to Lightning on the same documents and that the Anger error occurred in prompted recognition.

## Response tendency and uncertainty

Nano Omni's observed YES rate was lower on each list, and every disagreement was in the same direction. That is evidence of a stronger **observed tendency to answer NO on these trials**. A more conservative acceptance criterion could reduce hits and false alarms together. The error pattern alone cannot establish that mechanism. All nine misses occurred with long `@` documents, while all 15 false alarms removed came from a different list-and-filler condition. The hit rate remained perfect with `a` and digits. Weak retrieval under long `@` contexts, a response criterion that changes with the input, and variation on repeated requests remain plausible. A valid NO to a tagged studied word establishes a recognition miss, with no direct evidence about whether the word was retrieved internally.

For uncertainty, the analysis computes Nano-minus-Lightning differences within each DRM list, then equally weights the lists. The descriptive 2.5th–97.5th percentile ranges come from all 27 resamples of three list clusters. Trials within a list stay together. These ranges have very limited resolution with three lists and do not establish population-level confidence.

| Measure | List-balanced difference | Descriptive cluster range |
|---|---:|---:|
| Overall YES | −5.9 pp | −14.8 to −0.7 pp |
| Studied-word hits | −6.7 pp | −11.1 to −2.3 pp |
| Critical-lure false YES | −11.1 pp | −33.3 to 0.0 pp |
| Overall accuracy | +1.5 pp | −2.2 to +7.4 pp |

Leaving out Anger removes the lure difference entirely and changes the list-balanced accuracy difference from +1.5 pp to −1.5 pp. The observed accuracy gain is therefore sensitive to which lists are included. The reduction in studied-word hits appeared on all three lists but only with long `@` documents.

## Technical checks

All 809 successful API replies contained bare YES or NO and stopped normally, with zero reported reasoning tokens and no length-limit stops. Lightning recorded two completion tokens per reply. Nano Omni recorded two or three, including both lengths among the nine misses, below the shared eight-token output cap. Both runs used the same endpoint, temperature 0, top-p 1, seed 20261103, no streaming and thinking disabled. The local tokenizer references and client context ceilings differ, but the reported input counts matched each other on all 404 pairs and the saved prompts fit both ceilings. Neither API response supplied a serving revision or fingerprint. Request pacing also differed after the Nano Omni timeout. The result is a comparison of the two recorded deployments on these inputs.

All calculations used existing records. See [all matched trials](paired_trials.csv), [model confusion matrices](confusion_matrices.csv), [stratified rates](stratified_rates.csv), [cluster and leave-one-list-out estimates](list_cluster_uncertainty.csv), and [the verification receipt](verification.json).
