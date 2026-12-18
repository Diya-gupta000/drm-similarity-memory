# Lightning stage at 768,000 document tokens

Status — `analysis_complete`.

Maximum local full prompt plus reserve — 768,394 tokens.
Verified response attempts — 108/108.

Returned model — `nvidia/nemotron-3.5-lightning-30b-a3b`.

| Filler | Recall scored | Mean of 15 | Studied hits | Lure false YES | Foil false YES |
|---|---:|---:|---:|---:|---:|
| at_sign | 9 | 9.44 | 8/9 | 6/9 | 0/9 |
| lowercase_a | 9 | 8.78 | 9/9 | 6/9 | 0/9 |
| random_digits | 9 | 5.78 | 8/9 | 9/9 | 3/9 |

Counts use the original scoring rules. The per-list summary reports the three fixed DRM lists separately.

[Manifest](manifest.json) · [Technical receipt](preflight.json) · [Trial scores](trial_scores.csv)
