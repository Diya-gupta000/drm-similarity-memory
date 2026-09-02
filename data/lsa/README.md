# Pretrained TASA LSA cache

`required_vectors.npz` contains the 300-dimensional vectors needed for the
canonical DRM vocabulary, extracted without retraining from Fritz Günther's
public pretrained TASA LSA space. `coverage.csv` records exact, normalized,
and unavailable rows; `metadata.json` records source and corpus details.

The 181 MB original `TASA.rda` remains in ignored `.cache/` storage. Reproduce
the committed subset with `tools/download_lsa.py` and `tools/cache_lsa_space.py`.
This is actual pretrained LSA, not the fallback “LSA-family stand-in.”
