"""Leakage-safe list-level cross-validation utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd

from models.global_matching import fit_calibration


def leave_one_list_out_predictions(activation, outcome, list_ids) -> pd.DataFrame:
    """Fit the fixed affine calibration on N-1 lists and predict the held-out list.

    No preprocessing is fitted. The returned training-mean prediction is the
    intercept-only benchmark computed from the same training fold.
    """

    x = np.asarray(activation, dtype=float)
    y = np.asarray(outcome, dtype=float)
    labels = np.asarray(list_ids, dtype=object)
    if (
        x.ndim != 1
        or x.shape != y.shape
        or x.shape != labels.shape
        or len(x) < 3
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("At least three matching finite list observations required")
    if len(set(labels.tolist())) != len(labels):
        raise ValueError("List identifiers must be unique")

    records = []
    for held_out in range(len(x)):
        train = np.arange(len(x)) != held_out
        calibration = fit_calibration(x[train], y[train])
        records.append(
            {
                "list": labels[held_out],
                "fold_id": f"held_out:{labels[held_out]}",
                "training_n": int(train.sum()),
                "intercept": calibration.intercept,
                "slope": calibration.slope,
                "zero_slope": calibration.slope == 0.0,
                "heldout_prediction": float(calibration.predict([x[held_out]])[0]),
                "training_mean_prediction": float(y[train].mean()),
            }
        )
    return pd.DataFrame.from_records(records)
