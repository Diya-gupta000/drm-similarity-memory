# Space 5 phonological nearest-neighbor QC

This deterministic check uses the complete scoreable vocabulary in
`data/phonemes.csv`. Exactly 10 probes are sampled without replacement from
the case-folded alphabetical vocabulary using Python's local pseudorandom
generator with fixed seed `20260907`. All sampled probes are retained
regardless of their neighbor results; no probe is manually replaced or
excluded. For each probe, the three highest-scoring other words are shown.
Similarity ties are ordered by case-folded spelling.

Similarity is `1 - d/max(n, m)`, where `d` is unit-cost Levenshtein
distance over stress-stripped primary ARPAbet phoneme tokens and `n` and
`m` are sequence lengths.

| Probe | Probe phonemes | Three nearest neighbors: word, phonemes, similarity | QC interpretation |
| --- | --- | --- | --- |
| feline | `F IY L AY N` | feelers (`F IY L ER Z`, 0.600); fly (`F L AY`, 0.600); line (`L AY N`, 0.600) | Top-three phoneme edit distances: 2, 2, 2. |
| do | `D UW` | day (`D EY`, 0.500); dough (`D OW`, 0.500); shoe (`SH UW`, 0.500) | Top-three phoneme edit distances: 1, 1, 1. |
| milk | `M IH L K` | Bic (`B IH K`, 0.500); chilly (`CH IH L IY`, 0.500); delay (`D IH L EY`, 0.500) | Top-three phoneme edit distances: 2, 2, 2. |
| emotion | `IH M OW SH AH N` | cushion (`K UH SH AH N`, 0.500); immigrant (`IH M AH G R AH N T`, 0.500); injection (`IH N JH EH K SH AH N`, 0.500) | Top-three phoneme edit distances: 3, 4, 4. |
| water | `W AO T ER` | daughter (`D AO T ER`, 0.750); winter (`W IH N T ER`, 0.600); author (`AO TH ER`, 0.500) | Top-three phoneme edit distances: 1, 2, 2. |
| sour | `S AW ER` | tower (`T AW ER`, 0.667); flour (`F L AW ER`, 0.500); flower (`F L AW ER`, 0.500) | Top-three phoneme edit distances: 1, 2, 2. |
| frame | `F R EY M` | flames (`F L EY M Z`, 0.600); arm (`AA R M`, 0.500); crime (`K R AY M`, 0.500) | Top-three phoneme edit distances: 2, 2, 2. |
| obey | `OW B EY` | subway (`S AH B W EY`, 0.400); bee (`B IY`, 0.333); boy (`B OY`, 0.333) | Top-three phoneme edit distances: 3, 2, 2. |
| fur | `F ER` | fire (`F AY ER`, 0.667); furry (`F ER IY`, 0.667); father (`F AA DH ER`, 0.500) | Top-three phoneme edit distances: 1, 1, 2. |
| refuse | `R AH F Y UW Z` | perfume (`P ER F Y UW M`, 0.500); rough (`R AH F`, 0.500); cocoon (`K AH K UW N`, 0.333) | Top-three phoneme edit distances: 3, 3, 4. |

The table is the complete seeded sample; results are not filtered against a
pass threshold. It supports inspection for rhymes, near-rhymes,
near-homophones, and small phoneme-edit neighborhoods without requiring
semantic relationships. This is a face-validity QC of the implemented
geometry, not an outcome-based tuning or selection step.

Regenerate from the repository root with:

```bash
.venv/bin/python -m tools.qc_phonological_space
```
