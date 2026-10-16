"""Deterministic leave-one-list-out prediction with training-only calibration."""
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


def leave_one_list_out(scores, recall, *, outcome="false_recall"):
    """Accept list-indexed scores and outcomes; fit receives training copies only."""
    if (not scores.index.is_unique or not scores.columns.is_unique
            or not recall.index.is_unique or len(scores) < 3
            or not scores.index.equals(recall.index)
            or not np.isfinite(scores.to_numpy(dtype=float)).all()
            or not np.isfinite(recall.to_numpy(dtype=float)).all()):
        raise ValueError('Unique aligned finite scores and recall required (N >= 3)')
    scores = scores.sort_index()
    recall = recall.loc[scores.index]
    y = recall.to_numpy(dtype=float)
    rows = []
    for space in scores.columns:
        x = scores[space].to_numpy(dtype=float)
        for held_out, name in enumerate(scores.index):
            train = np.arange(len(y)) != held_out
            fit = fit_calibration(x[train].copy(), y[train].copy())
            prediction = float(fit.predict(x[held_out]))
            if not np.isfinite([prediction, fit.intercept, fit.slope]).all():
                raise ValueError('Nonfinite fold result; no folds may be dropped')
            rows.append(dict(space=space, fold=held_out + 1, held_out_list=name,
                             observed_false_recall=y[held_out], raw_model_score=x[held_out],
                             predicted_false_recall=prediction, training_count=int(train.sum()),
                             intercept=fit.intercept, slope=fit.slope,
                             out_of_range=prediction < 0 or prediction > 1))
    return pd.DataFrame(rows).rename(columns={
        "observed_false_recall": f"observed_{outcome}",
        "predicted_false_recall": f"predicted_{outcome}",
    })


def validate_predictions(frame, lists, spaces, *, outcome="false_recall"):
    """Fail on missing, duplicate, inconsistent or nonfinite fold observations."""
    frame = frame.rename(columns={
        f"observed_{outcome}": "observed_false_recall",
        f"predicted_{outcome}": "predicted_false_recall",
    })
    lists = sorted(lists)
    if (len(set(lists)) != len(lists) or len(frame) != len(lists) * len(spaces)
            or set(frame.space) != set(spaces)
            or frame.duplicated(['space', 'held_out_list']).any()
            or frame.duplicated(['space', 'fold']).any()):
        raise ValueError('Invalid fold coverage')
    numeric = ['fold', 'observed_false_recall', 'raw_model_score',
               'predicted_false_recall', 'training_count', 'intercept', 'slope']
    if not np.isfinite(frame[numeric].to_numpy(dtype=float)).all():
        raise ValueError('Nonfinite fold data')
    reference = None
    for space in spaces:
        block = frame[frame.space == space].sort_values('held_out_list')
        if (block.held_out_list.tolist() != lists
                or block.fold.tolist() != list(range(1, len(lists) + 1))
                or not (block.training_count == len(lists) - 1).all()
                or (block.slope < 0).any()):
            raise ValueError('Spaces must share identical support and folds')
        y = block.observed_false_recall.to_numpy()
        if reference is not None and not np.array_equal(reference, y):
            raise ValueError('Observed criterion differs across spaces')
        reference = y
        if not np.array_equal(block.out_of_range.to_numpy(),
                              ((block.predicted_false_recall < 0)
                               | (block.predicted_false_recall > 1)).to_numpy()):
            raise ValueError('Out-of-range flags disagree')
