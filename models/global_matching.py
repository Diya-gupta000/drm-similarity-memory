"""Frozen 15-term activation and reusable training-only affine calibration."""
from dataclasses import dataclass
import numpy as np


def summed_activation(scores):
    values = np.asarray(scores, dtype=float)
    if values.shape != (15,) or not np.isfinite(values).all():
        raise ValueError("Exactly 15 finite similarities required")
    return float(values.sum())


@dataclass(frozen=True)
class Calibration:
    intercept: float
    slope: float

    def predict(self, activation):
        return self.intercept + self.slope * np.asarray(activation, dtype=float)


def fit_calibration(activation, outcome):
    x, y = np.asarray(activation, dtype=float), np.asarray(outcome, dtype=float)
    if x.ndim != 1 or x.shape != y.shape or not len(x) or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Matching nonempty finite vectors required")
    centered = x - x.mean()
    denominator = float(centered @ centered)
    slope = max(0.0, float(centered @ (y-y.mean())) / denominator) if denominator else 0.0
    return Calibration(float(y.mean()-slope*x.mean()), slope)
