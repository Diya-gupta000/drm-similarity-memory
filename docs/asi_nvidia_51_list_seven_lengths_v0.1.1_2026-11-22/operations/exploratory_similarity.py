#!/usr/bin/env python3
"""Exploratory list-level similarity comparisons after the frozen analysis."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import subprocess

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold, LeaveOneOut
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[3]
SPACES = ("bas", "lsa", "glove", "transformer", "phonological")
PENALTIES = (0.01, 0.1, 1.0, 10.0)
REFERENCE_LENGTH = 512000
LENGTHS = (16000, 32000, 64000, 128000, 256000, 512000, 768000)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import phase3


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def rmse(observed, predicted):
    return float(np.sqrt(np.mean((observed - predicted) ** 2)))


def ridge_fit(x, y, n, strength):
    scale = StandardScaler().fit(x)
    values = scale.transform(x)
    outcome = np.concatenate((np.ones(len(y)), np.zeros(len(y))))
    weights = np.concatenate((n * y, n * (1 - y)))
    model = LogisticRegression(C=strength, max_iter=1000).fit(
        np.concatenate((values, values)), outcome, sample_weight=weights
    )
    return scale, model


def predict(fitted, x):
    scale, model = fitted
    return model.predict_proba(scale.transform(x))[:, 1]


def select_strength(x, y, n):
    splits = list(KFold(5, shuffle=True, random_state=20261119).split(x))
    losses = {}
    for strength in PENALTIES:
        error = np.zeros(len(y))
        for train, test in splits:
            fitted = ridge_fit(x[train], y[train], n[train], strength)
            error[test] = predict(fitted, x[test]) - y[test]
        losses[strength] = np.mean(error ** 2)
    return min(losses, key=losses.get)


def fit_comparison(x, y, n):
    if len(y) < 20 or np.count_nonzero(y > 0) < 5 or np.count_nonzero(y < 1) < 5 or np.std(y) == 0:
        return {"lists": len(y), "status": "insufficient outcome variation or list coverage"}
    univariate = np.zeros_like(x)
    ridge = np.zeros(len(y))
    coefficients = []
    for train, test in LeaveOneOut().split(x):
        centered = x[train] - x[train].mean(axis=0)
        variance = np.sum(centered ** 2, axis=0)
        covariance = (y[train] - y[train].mean()) @ centered
        slope = np.maximum(0, np.divide(covariance, variance, where=variance > 0, out=np.zeros_like(variance)))
        univariate[test] = y[train].mean() + slope * (x[test] - x[train].mean(axis=0))
        strength = select_strength(x[train], y[train], n[train])
        fitted = ridge_fit(x[train], y[train], n[train], strength)
        ridge[test] = predict(fitted, x[test])
        coefficients.append(fitted[1].coef_[0])
    strength = select_strength(x, y, n)
    fitted = ridge_fit(x, y, n, strength)
    return dict(
        lists=len(y), status="estimated", selected_C=strength,
        single_predictor_rmse={sp: rmse(y, univariate[:, i]) for i, sp in enumerate(SPACES)},
        multivariable_rmse=rmse(y, ridge),
        standardized_logit_coefficients=dict(zip(SPACES, fitted[1].coef_[0].tolist())),
        leave_one_list_out_coefficient_range={
            sp: [float(np.min(np.asarray(coefficients)[:, i])), float(np.max(np.asarray(coefficients)[:, i]))]
            for i, sp in enumerate(SPACES)
        },
    )


def figures(report, observed, predictors, directory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    length = report["reference_length"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), layout="constrained")
    for row, outcome in enumerate(("recall", "recognition")):
        name = f"nvidia_{length}_{outcome}"
        targets = observed[name]
        for axis, label, source, estimate_name in (
            (axes[row, 0], "Published human false-memory rate",
             {k: v[0] for k, v in observed[f"human_{outcome}"].items()}, "human_pearson"),
            (axes[row, 1], "BAS echo", {k: v["bas"] for k, v in predictors.items()}, "bas_pearson"),
        ):
            keys = sorted(targets)
            axis.scatter([source[k] for k in keys], [targets[k][0] for k in keys],
                         alpha=0.6, color="#2166ac", edgecolor="none")
            stat = report["associations"][name][estimate_name]
            value, interval = stat["estimate"], stat["ci95"]
            annotation = f"n = {len(keys)}"
            if value is not None:
                annotation += f", r = {value:.2f}"
            if interval is not None:
                annotation += f", 95% CI [{interval[0]:.2f}, {interval[1]:.2f}]"
            axis.set(xlabel=label, ylabel=f"NVIDIA false {outcome} rate",
                     title=annotation, ylim=(-0.05, 1.05))
            axis.grid(alpha=0.2)
    fig.suptitle("List-level false memory at 512K")
    fig.savefig(directory / "human_bas_nvidia_512k.png", dpi=250)
    plt.close(fig)

    names = ["human_recall", f"nvidia_{length}_recall", "human_recognition", f"nvidia_{length}_recognition"]
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), layout="constrained")
    for axis, name in zip(axes.flat, names):
        model = report["models"][name]
        if model["status"] == "estimated":
            values = model["single_predictor_rmse"]
            axis.barh(list(values), list(values.values()), color="#2166ac")
            axis.axvline(model["multivariable_rmse"], color="#a53f1f", linestyle="--")
        else:
            axis.text(0.5, 0.5, model["status"], transform=axis.transAxes, ha="center")
        axis.set(title=f"{name.replace('_', ' ')} (n = {model['lists']})", xlabel="Held-out list RMSE")
    fig.suptitle("Exploratory similarity prediction (dashes show the combined model)")
    fig.savefig(directory / "exploratory_similarity_performance.png", dpi=250)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scores = rows(args.scores)
    if any(row.get("synthetic") == "True" for row in scores) or len(scores) != 4284 or len({r["call_id"] for r in scores}) != 4284 or any(r["status"] == "missing" for r in scores):
        parser.error("Exploratory analysis requires the full collected dataset")
    subprocess.run([sys.executable, str(Path(__file__).with_name("verify_full_scores.py")),
                    str(args.scores)], check=True)
    predictors = defaultdict(dict)
    observed = defaultdict(dict)
    outcomes = {"false_recall_2001": "recall", "false_recognition_2025": "recognition"}
    for row in rows(ROOT / "results/item_level.csv"):
        if row["outcome"] not in outcomes or row["space"] not in SPACES or row["five_space_common_support"] != "True":
            continue
        key = row["list_id"].casefold()
        value = float(row["raw_model_score"])
        prior = predictors[key].setdefault(row["space"], value)
        if prior != value:
            raise ValueError(f"Predictor differs by outcome for {key}: {row['space']}")
        observed["human_" + outcomes[row["outcome"]]][key] = (float(row["observed_rate"]), 1)
    eligible = {name for name, values in predictors.items() if set(values) == set(SPACES)}
    if len(eligible) != 51 or eligible != {r["list_id"].casefold() for r in scores}:
        raise ValueError("Human and NVIDIA predictor list identities differ")
    ai = defaultdict(list)
    for row in scores:
        if row["status"] == "valid" and row["outcome"] in ("recall", "critical_lure"):
            outcome = "recall" if row["outcome"] == "recall" else "recognition"
            measure = int(row["lure_trial"] == "True") if outcome == "recall" else int(row["yes"])
            ai[(row["length"], outcome, row["list_id"].casefold())].append(measure)
    for length in LENGTHS:
        for outcome in ("recall", "recognition"):
            observed[f"nvidia_{length}_{outcome}"] = {}
    for (length, outcome, key), values in ai.items():
        if len(values) >= 2:
            observed[f"nvidia_{length}_{outcome}"][key] = (float(np.mean(values)), len(values))
    report = dict(reference_length=REFERENCE_LENGTH, spaces=SPACES, models={}, associations={},
                  predictor_correlation=np.corrcoef([[predictors[k][sp] for sp in SPACES]
                                                     for k in sorted(eligible)], rowvar=False).tolist())
    for name, targets in sorted(observed.items()):
        keys = sorted(eligible & targets.keys())
        x = np.array([[predictors[k][sp] for sp in SPACES] for k in keys])
        y, n = np.array([targets[k] for k in keys], dtype=float).reshape(-1, 2).T
        report["models"][name] = fit_comparison(x, y, n)
        if name.startswith("nvidia_"):
            human = observed["human_" + name.rsplit("_", 1)[1]]
            report["associations"][name] = {
                "human_pearson": phase3.estimate(
                    {key: (human[key][0], targets[key][0]) for key in keys}, "pearson"
                ),
                "bas_pearson": phase3.estimate(
                    {key: (predictors[key]["bas"], targets[key][0]) for key in keys}, "pearson"
                ),
            }
    figures(report, observed, predictors, args.output.parent)
    import matplotlib.pyplot as plt

    fig, axis = plt.subplots(figsize=(7, 4), layout="constrained")
    report["length_effects"] = {}
    for outcome, color in (("recall", "#2166ac"), ("recognition", "#a53f1f")):
        stats = [
            phase3.estimate({key: pair[0] for key, pair in observed[f"nvidia_{length}_{outcome}"].items()}, "mean")
            for length in LENGTHS
        ]
        report["length_effects"][outcome] = dict(zip(LENGTHS, stats))
        means = [value["estimate"] if value["estimate"] is not None else np.nan for value in stats]
        intervals = [value["ci95"] or (np.nan, np.nan) for value in stats]
        low, high = np.asarray(intervals).T
        axis.plot(range(len(LENGTHS)), means, marker="o", label=f"False {outcome}", color=color)
        axis.fill_between(range(len(LENGTHS)), low, high, alpha=0.18, color=color)
    axis.set(xticks=range(len(LENGTHS)), xticklabels=[f"{n//1000}K" for n in LENGTHS],
             xlabel="Study-document tokens", ylabel="List-weighted critical-lure error rate",
             ylim=(-0.02, 1.02), title="Critical-lure errors across lengths")
    axis.legend()
    axis.grid(alpha=0.2)
    fig.savefig(args.output.parent / "critical_lure_errors_by_length.png", dpi=250)
    plt.close(fig)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
