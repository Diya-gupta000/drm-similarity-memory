"""Frozen MINERVA-2-style trace activation and echo intensity."""

from __future__ import annotations

import math
from numbers import Real

import numpy as np


TRACE_COUNT = 15
ACTIVATION_EXPONENT = 3


def trace_activation(similarity: Real) -> float:
    """Return the specification's sign-preserving cubic trace activation."""
    if isinstance(similarity, (bool, np.bool_)) or not isinstance(similarity, Real):
        raise ValueError("Similarity must be a finite real number")
    value = float(similarity)
    if not math.isfinite(value):
        raise ValueError("Similarity must be a finite real number")
    return value**ACTIVATION_EXPONENT


def echo_intensity(similarities) -> float:
    """Cube and sum exactly 15 finite trace similarities."""
    values = np.asarray(similarities, dtype=float)
    if values.shape != (TRACE_COUNT,) or not np.isfinite(values).all():
        raise ValueError("Exactly 15 finite similarities required")
    return float(math.fsum(trace_activation(value) for value in values))
