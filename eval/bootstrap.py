"""Paired list bootstrap conditional on completed out-of-fold predictions."""
from itertools import combinations
import numpy as np
import pandas as pd

SEED = 11001
BOOTSTRAP_N = 10000
CONFIDENCE_LEVEL = 0.95


def paired_rmse_bootstrap(observed, predictions, spaces, *, seed=SEED,
                          bootstrap_n=BOOTSTRAP_N, confidence_level=CONFIDENCE_LEVEL):
    y = np.asarray(observed, dtype=float)
    p = np.asarray(predictions, dtype=float)
    if (y.ndim != 1 or len(y) < 2 or p.shape != (len(y), len(spaces))
            or len(set(spaces)) != len(spaces) or not len(spaces)
            or not np.isfinite(y).all() or not np.isfinite(p).all()
            or not isinstance(bootstrap_n, int) or bootstrap_n < 1
            or not 0 < confidence_level < 1):
        raise ValueError('Finite aligned predictions and valid bootstrap settings required')
    squared_error = (p - y[:, None]) ** 2
    indices = np.random.default_rng(seed).integers(0, len(y), size=(bootstrap_n, len(y)))
    samples = np.sqrt(squared_error[indices].mean(axis=1))
    estimate = np.sqrt(squared_error.mean(axis=0))
    alpha = (1 - confidence_level) / 2
    def interval(values):
        return np.quantile(values, [alpha, 1 - alpha], method='linear')
    rows = []
    for i, space in enumerate(spaces):
        low, high = interval(samples[:, i])
        rows.append(dict(space=space, metric='rmse', estimate=estimate[i],
                         ci_lower=low, ci_upper=high, confidence_level=confidence_level,
                         bootstrap_n=bootstrap_n, seed=seed))
    differences = []
    for i, j in combinations(range(len(spaces)), 2):
        low, high = interval(samples[:, i] - samples[:, j])
        differences.append(dict(space_a=spaces[i], space_b=spaces[j],
                                rmse_difference=estimate[i] - estimate[j],
                                ci_lower=low, ci_upper=high,
                                confidence_level=confidence_level,
                                bootstrap_n=bootstrap_n, seed=seed))
    return pd.DataFrame(rows), pd.DataFrame(differences)
