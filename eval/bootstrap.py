"""Paired list bootstrap conditional on completed out-of-fold predictions."""
from __future__ import annotations

from collections.abc import Callable
from itertools import combinations
import numpy as np
import pandas as pd

SEED = 11001
BOOTSTRAP_N = 10000
CONFIDENCE_LEVEL = 0.95

DEFAULT_RESAMPLES = 5000
DEFAULT_SEED = 20261015


def resample_indices(
    n_items: int,
    *,
    n_resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
) -> np.ndarray:
    """Return a fixed matrix of list indices for paired nonparametric bootstrap."""

    if n_items < 1 or n_resamples < 1:
        raise ValueError("Positive item and resample counts required")
    return np.random.default_rng(seed).integers(
        0, n_items, size=(n_resamples, n_items), endpoint=False
    )


def bootstrap_distribution(
    values,
    statistic: Callable[..., float],
    indices: np.ndarray,
) -> np.ndarray:
    """Apply a statistic to one or more vectors using shared list resamples."""

    vectors = tuple(np.asarray(value) for value in values)
    if not vectors or any(vector.ndim != 1 for vector in vectors):
        raise ValueError("One-dimensional vectors required")
    if any(len(vector) != len(vectors[0]) for vector in vectors):
        raise ValueError("Bootstrap vectors must have matching lengths")
    if indices.ndim != 2 or indices.shape[1] != len(vectors[0]):
        raise ValueError("Bootstrap indices do not match vector length")
    return np.asarray(
        [float(statistic(*(vector[row] for vector in vectors))) for row in indices],
        dtype=float,
    )


def interval_summary(
    distribution, *, confidence: float = 0.95
) -> dict[str, float | int]:
    """Summarize finite draws while explicitly counting undefined draws."""

    values = np.asarray(distribution, dtype=float)
    if values.ndim != 1 or not len(values) or not 0 < confidence < 1:
        raise ValueError("A nonempty distribution and confidence in (0, 1) required")
    finite = values[np.isfinite(values)]
    undefined = int(len(values) - len(finite))
    alpha = (1.0 - confidence) / 2.0
    return {
        "ci_low": float(np.quantile(finite, alpha)) if len(finite) else np.nan,
        "ci_high": float(np.quantile(finite, 1.0 - alpha)) if len(finite) else np.nan,
        "bootstrap_resamples": int(len(values)),
        "undefined_bootstrap": undefined,
        "undefined_bootstrap_frequency": undefined / len(values),
    }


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
