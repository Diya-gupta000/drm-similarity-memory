"""Reproducible paired list-level bootstrap helpers."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np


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
