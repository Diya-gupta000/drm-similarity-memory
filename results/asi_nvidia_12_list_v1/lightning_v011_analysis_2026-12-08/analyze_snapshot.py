#!/usr/bin/env python3
"""Analyze the 4,261-valid Lightning snapshot without writing to its archive."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import platform
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
from scipy import stats
import scipy

ROOT = Path(__file__).resolve().parents[3]
RELEASE = ROOT / "docs/asi_nvidia_51_list_seven_lengths_v0.1.1_2026-11-22"
sys.path.insert(0, str(RELEASE / "operations"))
import parallel_collection as archive

spec = spec_from_file_location("frozen_lightning", RELEASE / "analyze.py")
frozen = module_from_spec(spec)
spec.loader.exec_module(frozen)
LENGTHS = np.array([16000, 32000, 64000, 128000, 256000, 512000, 768000])
OUTCOMES = ["recall", "studied_word", "critical_lure", "unrelated_foil"]
LABELS = ["Correct recall", "Studied-word recognition", "Critical-lure false recognition",
          "Unrelated-foil false recognition", "Lure-specific excess recognition"]
SEED = 20261119
DRAWS = 10000


def replay_snapshot():
    authorization = archive.PROTECTED / "validation_logs/51-v011-dec07-eight-pre-send-replacement-authorization.json"
    history, slots = archive.prior_archive()
    replay = archive.Collection(slots, archive.ARCHIVE, archive.read_authorization(authorization),
                                archive.recovery_key(), None)
    assert not replay.replay() and not replay.stopped
    report_path = archive.ARCHIVE / "pre-send-replacement-report.json"
    report = archive.read(report_path)
    manifest = pd.read_csv(RELEASE / "trial_manifest.csv")
    roster = manifest.set_index("call_id", verify_integrity=True)
    receipts = {row["call_id"]: row for row in history}
    assert len(receipts) == len(history) == 586 and not receipts.keys() & replay.completed.keys()
    receipts.update(replay.completed)
    missing = {row["trial_id"]: row for row in report["unresolved"]}
    assert len(receipts) == report["valid"] == 4261
    assert len(missing) == 23 and set(roster.index) - receipts.keys() == missing.keys()
    assert {r["attempt_id"]: r for r in missing.values()} == replay.deferred
    for slot in slots:
        assert archive.sha(replay.payloads[slot["call_id"]]) == slot["payload_sha256"]
    for key, row in receipts.items():
        assert row["payload_sha256"] == roster.loc[key, "payload_sha256"]
    return receipts, missing, dict(historical_valid=len(history), parallel_valid=len(replay.completed),
                                   reconciliation_sha256=archive.sha(report_path.read_bytes()))


def audit_and_score(output, exported_receipts=None):
    subprocess.run(["shasum", "-a", "256", "-c", "SHA256SUMS"], cwd=RELEASE,
                   check=True, capture_output=True)
    manifest = pd.read_csv(RELEASE / "trial_manifest.csv")
    roster = manifest.set_index("call_id", verify_integrity=True)
    if exported_receipts is None:
        receipts, missing, provenance = replay_snapshot()
    else:
        digest_file = exported_receipts.with_suffix(".sha256")
        assert archive.sha(exported_receipts.read_bytes()) == digest_file.read_text().strip()
        exported = archive.read(exported_receipts)
        ttl = exported["validated_receipts"]
        receipts = {r["call_id"]: r for r in ttl}
        missing = {r["trial_id"]: r for r in exported["unresolved"]}
        assert len(receipts) == len(ttl) and len(missing) == len(exported["unresolved"])
        provenance = exported["replay_provenance"]
    assert len(receipts) == 4261 and len(missing) == 23
    assert not receipts.keys() & missing.keys() and set(roster.index) == receipts.keys() | missing.keys()
    for key, row in receipts.items():
        assert row["payload_sha256"] == roster.loc[key, "payload_sha256"]
    for key, row in missing.items():
        assert row["payload_sha256"] == roster.loc[key, "payload_sha256"]
    frozen.analyze(receipts.values(), output / "frozen_scoring")
    scores = pd.read_csv(output / "frozen_scoring/trial_scores.csv")
    data = scores.merge(manifest[["call_id", "dispatch_index", "document_id", "task",
                                 "payload_sha256"]], on="call_id", validate="one_to_one")
    data["seed_slot"] = data.call_id.str.extract(r"-s([123])-", expand=False).astype(int)
    data["validated"] = data.call_id.isin(receipts)
    assert data.status.eq("valid").equals(data.validated)
    data.loc[~data.validated, "status"] = "unresolved"
    data["finish_reason"] = data.call_id.map({key: value["finish"] for key, value in receipts.items()})
    outcome_field = {"attempt_id": "unresolved_attempt", "classification": "unresolved_classification",
                     "provider_outcome": "unresolved_provider_outcome", "http_status": "unresolved_http_status",
                     "transport_error": "unresolved_transport_error"}
    for field, label in outcome_field.items():
        data[label] = data.call_id.map({key: r[field] for key, r in missing.items()})
    data["scored_numerator"] = data.correct.where(data.outcome.eq("recall"), data.yes)
    data["scored_denominator"] = np.where(data.validated, np.where(data.outcome.eq("recall"), 15, 1), np.nan)
    data["all_15_recalled"] = data.correct.eq(15).where(data.outcome.eq("recall") & data.validated)
    stimuli = {r["list_id"]: r for r in frozen.read(RELEASE / "stimuli.csv")}
    anomalies = []
    for row in data[data.validated].itertuples():
        text = receipts[row.call_id]["text"]
        if row.outcome == "recall":
            stimulus = stimuli[row.list_id]
            score = frozen.recall(text, [stimulus[key] for key in frozen.WORDS],
                                  stimulus["critical_lure"], stimulus["approved_unrelated_foil"], row.finish_reason)
            flags = {"repeat_mentions": score["duplicates"], "lure_mentions": score["lure_mentions"],
                     "foil_mentions": score["foil_mentions"], "other_wordlike": len(score["other_wordlike"]),
                     "none": int(text.strip().casefold() == "none")}
        else:
            flags = {"normalized_label": int(text != text.strip().upper())}
        anomalies.extend(dict(call_id=row.call_id, outcome=row.outcome, flag=flag, count=count)
                         for flag, count in flags.items() if count)
    pd.DataFrame(anomalies, columns=["call_id", "outcome", "flag", "count"]).to_csv(output / "response_audit.csv", index=False)
    data.to_csv(output / "trial_scores.csv", index=False)
    data[~data.validated].to_csv(output / "unresolved_slots.csv", index=False)
    denominators = data.groupby(["list_id", "length", "seed_slot", "outcome"]).validated.agg(["size", "sum"])
    denominators.columns = ["planned", "validated"]
    denominators["unresolved"] = denominators.planned - denominators.validated
    denominators.to_csv(output / "denominators_by_list_length_seed_task.csv")
    audit = dict(validated=len(receipts), **provenance,
                 unresolved=len(missing), manifest_sha256=archive.sha((RELEASE / "trial_manifest.csv").read_bytes()),
                 python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                 pandas=pd.__version__, matplotlib=matplotlib.__version__)
    (output / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    return data


def holm(p_values):
    values = np.asarray(p_values)
    order = np.argsort(values)
    adjusted = np.empty(len(values))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(values[order] * np.arange(len(values), 0, -1)))
    return adjusted


def t_estimate(values):
    values = np.asarray(values)
    mean = values.mean()
    se = stats.sem(values)
    if se == 0:
        return mean, mean, mean, 1.0 if mean == 0 else np.nan
    width = stats.t.ppf(.975, len(values) - 1) * se
    return mean, mean - width, mean + width, stats.ttest_1samp(values, 0).pvalue


def bound(lower, upper, weights):
    return (np.mean(np.where(weights >= 0, lower, upper) @ weights),
            np.mean(np.where(weights >= 0, upper, lower) @ weights))


def summarize(data, output):
    lists = sorted(data.list_id.unique())
    idx = pd.MultiIndex.from_product([lists, LENGTHS, OUTCOMES], names=["list_id", "length", "outcome"])
    cells = data.groupby(list(idx.names)).agg(
        planned=("call_id", "size"), valid=("validated", "sum"), numerator=("scored_numerator", "sum"),
        observed_denominator=("scored_denominator", "sum"), all_15_recalled=("all_15_recalled", "sum")
    ).reindex(idx)
    assert cells.valid.min() >= 2 and len(lists) == 51 and cells.planned.eq(3).all()
    cells["missing"] = cells.planned - cells.valid
    cells["all_15_recalled"] = cells.all_15_recalled.where(cells.index.get_level_values("outcome") == "recall")
    cells["mean"] = cells.numerator / cells.observed_denominator
    cells.to_csv(output / "list_level.csv")
    num = cells.numerator.to_numpy().reshape(51, 7, 4)
    den = cells.observed_denominator.to_numpy().reshape(51, 7, 4)
    valid = cells.valid.to_numpy().reshape(51, 7, 4)
    planned = np.full((51, 7, 4), 3) * np.array([15, 1, 1, 1])
    curve = num / den
    low, high = num / planned, (num + planned - den) / planned
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(lists), (DRAWS, len(lists)))
    pool_draws = num[draws].sum(axis=1) / den[draws].sum(axis=1)
    equal_draws = curve[draws].mean(axis=1)
    rows = []
    for j, length in enumerate(LENGTHS):
        for k, outcome in enumerate(OUTCOMES):
            numerator = int(num[:, j, k].sum())
            denominator = int(den[:, j, k].sum())
            observed = int(valid[:, j, k].sum())
            lower, upper = np.quantile(pool_draws[:, j, k], [.025, .975])
            e_lower, e_upper = np.quantile(equal_draws[:, j, k], [.025, .975])
            exact = cells.xs((length, outcome), level=("length", "outcome")).all_15_recalled
            rows.append(dict(length=length, outcome=outcome, planned_trials=153, valid_trials=observed,
                             missing_trials=153-observed, numerator=numerator, denominator=denominator,
                             mean=numerator/denominator, ci_low=lower, ci_high=upper,
                             equal_list_mean=curve[:, j, k].mean(), equal_list_ci_low=e_lower,
                             equal_list_ci_high=e_upper, worst_case_low=low[:, j, k].mean(),
                             worst_case_high=high[:, j, k].mean(),
                             all_15_recalled=int(exact.sum()) if k==0 else np.nan))
    summary = pd.DataFrame(rows)
    summary.to_csv(output / "summary_by_length_task.csv", index=False)
    master = summary.pivot(index="length", columns="outcome", values=["numerator", "denominator", "mean", "ci_low", "ci_high"])
    master.columns = [f"{outcome}_{metric}" for metric, outcome in master.columns]
    master.to_csv(output / "master_summary.csv")
    def add_excess(array, lower, upper):
        return (np.concatenate([array, (array[:, :, 2] - array[:, :, 3])[..., None]], axis=2),
                np.concatenate([lower, (lower[:, :, 2] - upper[:, :, 3])[..., None]], axis=2),
                np.concatenate([upper, (upper[:, :, 2] - lower[:, :, 3])[..., None]], axis=2))
    paired, lo, hi = add_excess(curve, low, high)
    diff_draws = paired[draws, :, 4].mean(axis=1)
    diff = pd.DataFrame(dict(length=LENGTHS, mean=paired[:, :, 4].mean(axis=0),
                             ci_low=np.quantile(diff_draws, .025, axis=0),
                             ci_high=np.quantile(diff_draws, .975, axis=0),
                             lure_n=valid[:, :, 2].sum(axis=0), foil_n=valid[:, :, 3].sum(axis=0),
                             worst_case_low=lo[:, :, 4].mean(axis=0),
                             worst_case_high=hi[:, :, 4].mean(axis=0)))
    diff.to_csv(output / "lure_specific_excess.csv", index=False)

    x = np.log2(LENGTHS / LENGTHS[0])
    x -= x.mean()
    linear = x / (x @ x)
    quadratic = np.linalg.pinv(np.column_stack([np.ones(7), x, x**2]))[2]
    endpoint = np.array([-1, 0, 0, 0, 0, 0, 1])
    models = []
    for k, outcome in enumerate([*OUTCOMES, "lure_specific_excess"]):
        for term, weights in [("log2_slope", linear), ("quadratic", quadratic), ("768K_minus_16K", endpoint)]:
            effect, lower, upper, p = t_estimate(paired[:, :, k] @ weights)
            miss_lower, miss_upper = bound(lo[:, :, k], hi[:, :, k], weights)
            models.append(dict(outcome=outcome, contrast=term, n_lists=51, estimate_pp=100*effect,
                               ci_low_pp=100*lower, ci_high_pp=100*upper, p_value=p,
                               worst_case_low_pp=100*miss_lower, worst_case_high_pp=100*miss_upper))
    models = pd.DataFrame(models)
    models["holm_p"] = models.groupby("contrast").p_value.transform(holm)
    models.to_csv(output / "trend_tests.csv", index=False)
    return summary, diff, models, cells, lists, paired


def human_arm(lists, paired, output):
    stimuli = pd.read_csv(RELEASE / "stimuli.csv").set_index("list_id", verify_integrity=True)
    appendix_a = pd.read_csv(ROOT / "data/v1.0/appendix_a.csv")
    appendix_b = pd.read_csv(ROOT / "data/v1.0/appendix_b.csv").set_index("critical_item", verify_integrity=True)
    stadler = pd.read_csv(ROOT / "data/criterion/stadler_1999.csv").set_index("critical_item", verify_integrity=True)
    echoes = pd.read_csv(ROOT / "results/recognition_cv/list_scores.csv").set_index("list", verify_integrity=True)
    support = pd.read_csv(ROOT / "results/recognition_cv/support.csv").set_index("list", verify_integrity=True)
    echo_bas = pd.read_csv(ROOT / "results/bas_echo/list_echoes.csv").set_index("list", verify_integrity=True)
    activation = pd.read_csv(ROOT / "results/single_space_baselines/list_predictions.csv")
    activation = activation[activation.support_type.eq("primary_common") & activation.outcome.eq("false_recognition")]
    linear_scores = activation.pivot(index="list", columns="space", values="activation")
    spaces = ["bas", "lsa", "glove", "transformer", "phonological"]
    match = []
    for i, name in enumerate(lists):
        row = stimuli.loc[name]
        lure = row.critical_lure
        words = appendix_a[appendix_a["list"].eq(name)].sort_values("position").word.tolist()
        exact = words == [row[key] for key in frozen.WORDS]
        assert exact and name.casefold()==lure.casefold()
        assert np.isclose(row.bas, appendix_b.loc[lure, "mean_bas"])
        assert np.isclose(row.human_false_recognition, appendix_b.loc[lure, "false_recognition"])
        assert np.isclose(row.human_false_recall, appendix_b.loc[lure, "false_recall"])
        if lure in stadler.index:
            assert np.isclose(row.human_false_recognition, stadler.loc[lure, "false_recognition"])
            assert np.isclose(row.human_false_recall, stadler.loc[lure, "false_recall"])
        if name in echoes.index:
            assert bool(support.loc[name, "included"])
            assert np.isclose(echoes.loc[name, "bas"], echo_bas.loc[name, "lure_echo"])
        match.append(dict(list_id=name, critical_lure=lure, ordered_stimuli_match=exact,
                          human_false_recognition=row.human_false_recognition,
                          human_false_recall=row.human_false_recall, mean_bas=row.bas,
                          independent_stadler_csv_crosscheck=lure in stadler.index,
                          human_norm_caveat=name in ("Foot", "Smell"),
                          nvidia_lure_yes_equal_length_mean=paired[i, :, 2].mean(),
                          echo_common_support=name in echoes.index,
                          **{f"cubic_echo_{k}": echoes[k].get(name, np.nan) for k in spaces},
                          **{f"linear_activation_{k}": linear_scores[k].get(name, np.nan)
                             for k in spaces if k in linear_scores}))
    match = pd.DataFrame(match)
    match.to_csv(output / "human_nvidia_matches.csv", index=False)
    rows = []
    for predictor in ["human_false_recognition", "mean_bas", *[f"cubic_echo_{k}" for k in spaces]]:
        for exclude in (False, True):
            group = match.dropna(subset=[predictor])
            if exclude:
                group = group[~group.human_norm_caveat]
            x, y = group[predictor], group.nvidia_lure_yes_equal_length_mean
            r, p = stats.pearsonr(x, y)
            interval = stats.pearsonr(x, y).confidence_interval()
            rows.append(dict(predictor=predictor, excludes_foot_smell=exclude, lists=len(group),
                             pearson_r=r, ci_low=interval.low, ci_high=interval.high, p_value=p,
                             spearman_r=stats.spearmanr(x, y).statistic))
    tests = pd.DataFrame(rows)
    tests["holm_p"] = tests.groupby("excludes_foot_smell").p_value.transform(holm)
    tests.to_csv(output / "human_nvidia_associations.csv", index=False)
    return match, tests


def plots(output, summary, diff, cells, lists):
    folder = output / "figures"
    folder.mkdir()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "pdf.fonttype": 42, "axes.titleweight": "bold"})
    blue, orange = "#116782", "#A84B19"
    x = np.log2(LENGTHS / LENGTHS[0])
    ticks = [f"{i//1000}K" for i in LENGTHS]

    def save(figure, name):
        figure.savefig(folder / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
        figure.savefig(folder / f"{name}.pdf", bbox_inches="tight", facecolor="white")
        plt.close(figure)

    def axis(title, ylabel, n=None):
        fig, ax = plt.subplots(figsize=(7.4, 4.4), layout="constrained")
        ax.set(title=title, xlabel="Document context length (log₂ scale)", ylabel=ylabel)
        labels = ticks if n is None else [
            f"{tick}\n{k}" if isinstance(k, str) else f"{tick}\nn={k}"
            for tick, k in zip(ticks, n)
        ]
        ax.set_xticks(x, labels)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(axis="y", color="#DCE4E8", linewidth=.7)
        ax.set_axisbelow(True)
        return fig, ax

    def line(ax, frame, color, marker, label=None):
        ax.plot(x, frame["mean"], color=color, marker=marker, label=label, lw=2)
        ax.fill_between(x, frame.ci_low, frame.ci_high, color=color, alpha=.15, linewidth=0)

    for key, label in zip(OUTCOMES, LABELS):
        subset = summary[summary.outcome.eq(key)]
        fig, ax = axis(label, "Studied items recalled" if key=="recall" else "YES responses", subset.valid_trials)
        line(ax, subset, blue, "o")
        ax.set_ylim(max(0, subset.ci_low.min()-.04), min(1.005, subset.ci_high.max()+.04))
        ax.legend(["Observed rate · shading is 95% list-bootstrap CI"], loc="best", frameon=False, fontsize=8)
        save(fig, key)

    fig, ax = axis("False recognition by probe type", "YES responses",
                   [f"L {l}\nF {f}" for l,f in zip(diff.lure_n,diff.foil_n)])
    for key, color, marker, label in [("critical_lure", orange, "o", "Critical lure"),
                                      ("unrelated_foil", blue, "s", "Unrelated foil")]:
        line(ax, summary[summary.outcome.eq(key)], color, marker, label)
    ax.set_xlabel("Document context length (log₂ scale) · L and F are observed lure and foil trials")
    ax.set_ylim(bottom=0)
    ax.legend(title="95% list-bootstrap intervals shaded", frameon=False)
    save(fig, "lure_and_foil")

    fig, ax = axis("Lure-specific excess recognition", "Critical-lure minus unrelated-foil YES rate",
                   [f"L {l}\nF {f}" for l,f in zip(diff.lure_n,diff.foil_n)])
    ax.set_xlabel("Document context length (log₂ scale) · L and F are observed lure and foil trials")
    ax.axhline(0, color="#6C7378", lw=1, linestyle="--")
    line(ax, diff, orange, "o", "Equal-weight list contrast · 95% CI")
    ax.legend(frameon=False)
    save(fig, "lure_minus_foil")

    fig, axes = plt.subplots(1, 4, figsize=(13, 12), sharey=True, layout="constrained")
    for i, (key, label) in enumerate(zip(OUTCOMES, LABELS)):
        ax = axes[i]
        subset = cells.xs(key, level="outcome")
        rates = subset["mean"].unstack().loc[lists, LENGTHS]
        image = ax.imshow(rates, aspect="auto", cmap="cividis", vmin=0, vmax=1, interpolation="none")
        for row, col in np.argwhere(subset.valid.unstack().loc[lists, LENGTHS].to_numpy() < 3):
            ax.scatter(col, row, marker="x", s=10, color="#E46E40", linewidth=.7)
        ax.set_xticks(range(7), ticks, rotation=45, ha="right", fontsize=8)
        ax.set_title(label, fontsize=10)
        ax.tick_params(length=0)
    axes[0].set_yticks(range(len(lists)), lists, fontsize=8)
    fig.colorbar(image, ax=axes, shrink=.45, label="Observed proportion", format=PercentFormatter(1))
    fig.suptitle("DRM list outcomes by context length\n× marks cells with two observed trials instead of three")
    save(fig, "list_context_heatmap")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New, nonexistent analysis directory")
    parser.add_argument("--receipts", type=Path, help="Validated offline export instead of local operational replay")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    data = audit_and_score(args.output, args.receipts)
    summary, diff, models, cells, lists, paired = summarize(data, args.output)
    human_arm(lists, paired, args.output)
    plots(args.output, summary, diff, cells, lists)


if __name__ == "__main__":
    main()
