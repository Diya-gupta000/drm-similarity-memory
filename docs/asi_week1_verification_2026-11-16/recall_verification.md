# Independent verification of NVIDIA recall

**VERIFIED for all 315 scoreable Lightning recall replies** from 16,000 through 768,000 document tokens. The 180 short replies include 27 reused from the 36K filler pilot and nine reused from the 36K @ pilot. The five long stages add 135 replies. Across the original collection logs there were 319 recall attempts, including four recovered infrastructure failures. The primary stratum is seeded random digits. The other fillers are historical comparisons.

## Exact results

Each fraction gives total distinct studied words recovered divided by nine replies. The maximum per reply is 15. Each cell comprises Sleep, Anger and Sweet with three repeats per list. Digits use three different seeds. The other fillers repeat the same document within each list and length.

| Document tokens | Recall replies | Full prompt tokens per reply | Seeded digits | Continuous a | Continuous @ | Repeated choir/edition |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16,000 | 36 | 16,138 | `133/9` | `130/9` | `130/9` | `123/9` |
| 32,000 | 36 | 32,138 | `130/9` | `132/9` | `135/9` | `103/9` |
| 36,000 | 36 | 36,138 | `128/9` | `132/9` | `133/9` | `104/9` |
| 48,000 | 36 | 48,138 | `127/9` | `132/9` | `134/9` | `92/9` |
| 60,000 | 36 | 60,138 | `131/9` | `133/9` | `132/9` | `95/9` |
| 128,000 | 27 | 128,138 | `117/9` | `125/9` | `113/9` | Untested |
| 256,000 | 27 | 256,138 | `91/9` | `106/9` | `96/9` | Untested |
| 384,000 | 27 | 384,138 | `82/9` | `99/9` | `91/9` | Untested |
| 512,000 | 27 | 512,138 | `81/9` | `93/9` | `92/9` | Untested |
| 768,000 | 27 | 768,138 | `52/9` | `79/9` | `85/9` | Untested |

The independent recount matched all original unique-word scores, all 35 length/filler cells, and each published list/filler mean in the short sweep and long matched summary. It checked the ordered 15 frozen Appendix A entries, exact tagged character and token positions, bytes regenerated from the recorded gap lengths and filler rules, and document and request SHA-256. It rendered and tokenized 165 distinct recall prompts with the archived Lightning tokenizer. For all 315 successful replies, the local document count equaled the assigned length and the independently counted full prompt equaled both the saved local count and NVIDIA's usage. There were 138 prompt-overhead tokens for every recall call. The counts support the archived input budgets. The serving build, internal tokenizer revision, and server-side token identity are **UNVERIFIABLE** from the logs.

## Response diagnostics and denominators

- **315 scoreable replies.** Trimmed, lowercased comma-delimited entries receive credit once per distinct exact studied word. Across 4,725 studied-word opportunities, 3,891 were recovered and 834 were omitted. Sixty-five replies gave exactly the 15 words in source order.
- **19 format-nonconforming replies** under the frozen parser and **three output-limited replies** under the saved stop reason. The groups were disjoint. The three limits occurred with Anger and repeated foil words at 48K. Each recovered 11 words before the 256-token cutoff. All 22 imperfect replies remain scoreable under the original rule. There were no missing or unscoreable recall bodies.
- **Zero exact critical-lure intrusions or whole-word lure mentions** under the independent diagnostic. There were **18 other wordlike entries**, counting repeats and including words copied from instructions, and **19 replies with duplicated entries**. For example, the 384K Anger digit reply added “feeling,” “sentiment,” “passion,” and “mood.”
- **12 replies showed filler copying** under the independent diagnostic. It flags filler-only comma entries, literal document fragments of at least eight characters, and whole mentions of either repeated foil word. The 18 other-entry count excludes filler identified by these rules. Diagnostics can overlap across categories.
- **Four failed attempts, all recovered.** The short sweep logged HTTP 429 for Sleep digits at 16K, Sweet foil words at 16K, and Anger @ at 32K. The 384K stage logged a Sleep digit recall timeout. The separate 384K studied-word timeout belongs to recognition.

See [all trial diagnostics](evidence/recall_trials.csv), [35-cell summary](evidence/recall_summary.csv), and [failed attempts](evidence/recall_failed_attempts.csv). These are derived evidence. The original response bodies and scores remain in the locations listed in the [inventory](experiment_inventory.md).

## Reproduced summaries and figures

The original reporting scripts reproduced the pilot tables, the 16K–60K summary and list figures, the 128K comparison, and the 256K–768K stage and pooled comparisons. The [figure comparison](evidence/figure_comparison.csv) includes the two early six-panel charts whose layout was reconstructed in scratch from the same values. The [primary digits-only recall and recognition figures](../../results/nvidia_lightning_digits_only/README.md) also reproduced, including both PDF renders. The [table comparison](evidence/table_comparison.csv) records exact hashes.
