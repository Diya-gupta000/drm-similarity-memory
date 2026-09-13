"""Errors use calibrated predictions; correlations use raw activation."""
import numpy as np
from scipy.stats import pearsonr, spearmanr


def evaluate(outcome, prediction, activation):
    y, p, a = [np.asarray(v, dtype=float) for v in (outcome, prediction, activation)]
    if y.ndim != 1 or not len(y) or y.shape != p.shape or y.shape != a.shape or not all(np.isfinite(v).all() for v in (y,p,a)):
        raise ValueError("Matching nonempty finite vectors required")
    defined = len(y)>1 and np.ptp(y)>0 and np.ptp(a)>0
    return dict(rmse=float(np.sqrt(np.mean((p-y)**2))), mae=float(np.mean(np.abs(p-y))),
                pearson_r=float(pearsonr(a,y).statistic) if defined else None,
                spearman_rho=float(spearmanr(a,y).statistic) if defined else None,
                correlation_status="defined" if defined else "undefined: constant vector or fewer than two lists")
