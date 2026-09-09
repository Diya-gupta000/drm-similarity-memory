# Correlation of candidate similarity spaces

From the repository root, using the environment installed from `requirements.txt`:

```bash
.venv/bin/python -m tools.correlate_similarity_spaces
.venv/bin/python -m pytest -q
```

The command regenerates `results/space_correlations/`; `--output-dir PATH`
selects a different destination. No downloads or transformer inference are
required. Existing space loaders use the committed representation caches;
load errors propagate rather than trigger a replacement representation.

The fixed order is USF BAS, TASA LSA, GloVe 6B 300d, bare DistilBERT, and
normalized phoneme edit similarity, as specified in `similarity_spaces.md`.
BAS is scored in the study-word → lure direction. No scientific similarity
definitions are changed. Source selection reads only `list`, `position`, and
`word` from the immutable verified release `data/v1.0/appendix_a.csv`, and
`critical_item` from `data/v1.0/appendix_b.csv`. Behavioral columns are excluded
at read time. No memory model or behavioral evaluation is called.

Outputs:

- `pair_similarities.csv`: all 825 list-position occurrences, original stimuli,
  five scores, and a Boolean common-support flag. `NA` means unavailable;
  measured BAS zeros are retained.
- `coverage.csv`: expected, scoreable, missing, and percent coverage per space.
- `common_support_pearson.csv`: primary matrix, all cells using the same 721 rows.
- `pairwise_complete_pearson.csv`: secondary matrix using each pair's support.
- `pairwise_complete_n.csv`: exact observation counts for the secondary matrix,
  including diagonal counts.
- `common_support_heatmap.svg` and `.png`: vector and 600-dpi primary figures.
- `summary.txt`: common-support N, coverage, correlations, extrema, and caveats.

The analysis validates the 55 × 15 source structure, unique list-position keys,
unique normalized lures, finite numeric returned scores, nonempty common
support, and matrix order, symmetry, bounds, and defined unit diagonals.
Undefined correlations (constant scores or fewer than two rows) remain `NA`.
Only `UnscorablePairError` becomes missing; other scoring failures stop the run.
Tests independently check the secondary cell counts and correlations, enforce
common rather than pairwise deletion for the primary matrix, and demonstrate
that source tables with no outcome columns produce identical observations.

Current coverage is 723/825 BAS, 821/825 LSA, 821/825 GloVe, 825/825
DistilBERT, and 820/825 phonological. Common support retains 721 rows (104
excluded). GloVe–DistilBERT is the strongest association (r = 0.615358).
The lowest signed coefficient is LSA–phonological (r = −0.024493); the
weakest by absolute magnitude is BAS–phonological (r = −0.022987).
The semantic/associative representations share positive associations, with GloVe and
DistilBERT the closest pair; there is no uniformly very-high-correlation
cluster. Phonological associations with the other spaces are near zero.
The maximum absolute change under pairwise deletion is 0.018103
(LSA–DistilBERT), so missingness does not materially alter this descriptive
pattern. This is not a formal test of missingness effects.

These are correlations across list-word/lure scores, not all possible
vocabulary pairs. Repeated words remain distinct list-position observations;
within-list observations need not be independent. Common-support results
characterize the retained subset. High correlation does not establish
representation equivalence, and low correlation does not establish predictive
utility. No causal claims, outcome tests, weights, optimization, or memory-model
comparisons are made.
