# USF BAS cache

`required_associations.csv` is a compact, reproducible derivative of the
protected raw USF cue-target files for the 825 canonical DRM study-word/lure
pairs. It does not alter the raw files or either canonical Appendix.

Statuses mean:

- `exact_pair`: the USF file contains the studied-word cue and lure target;
- `implicit_zero`: the studied word is normed as a cue, but that lure was not
  produced;
- `unavailable_cue`: the studied word is not a normed USF cue, so no score is
  supplied.

See `metadata.json` for source checksums and `docs/similarity_spaces.md` for
the callable representation.
