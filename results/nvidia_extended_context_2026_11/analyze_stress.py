"""Score every completed stage and refresh the across-length diagnostic."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import runpy
from statistics import mean, stdev
import sys

from stress import BASE, LENGTHS, OUT, prior
import analyze as baseline


def verify_baseline():
    for line in (BASE / "checksums.sha256").read_text().splitlines():
        digest, relative = line.split("  ", 1)
        assert prior.sha((BASE / relative).read_bytes()) == digest, relative


def stage_rows(path, length, pilot, sweep, recognition):
    baseline.OUT, baseline.LENGTH = path, length
    return list(baseline.current(pilot, sweep.score, recognition, prior.load(path / "configuration.json")))


def stats(rows, by_list=False):
    base = list(baseline.summarize(rows, by_list=by_list))
    groups = defaultdict(list)
    for r in rows:
        groups[r["length"], r["filler"], r["list"] if by_list else ""].append(r)
    for s in base:
        group = groups[s["length"], s["filler"], s.get("list", "")]
        recall = [r for r in group if r["outcome"] == "scored"]
        rec = [r for r in group if r["outcome"] == "valid"]
        scores = [r["recall_unique"] for r in recall]
        s.update(recall_mean_omissions=15 - mean(scores) if scores else None,
                 recall_omission_rate=(15 - mean(scores)) / 15 if scores else None,
                 recall_any_lure_trial_rate=mean(r["critical_lure_intrusions"] > 0 for r in recall) if recall else None,
                 recall_any_other_wordlike_trial_rate=mean(r["other_wordlike_intrusions"] > 0 for r in recall) if recall else None,
                 recall_min=min(scores) if scores else None, recall_max=max(scores) if scores else None,
                 recall_sd=stdev(scores) if len(scores) > 1 else None,
                 recall_scores=json.dumps(scores), recognition_correct_n=sum(r["label"] == r["expected"] for r in rec),
                 recognition_valid_n=len(rec),
                 recognition_accuracy=mean(r["label"] == r["expected"] for r in rec) if rec else None,
                 studied_miss_n=sum(r["probe_type"] == "studied_word" and r["label"] == "NO" for r in rec),
                 recognition_false_alarm_n=sum(r["expected"] == "NO" and r["label"] == "YES" for r in rec))
        negatives = sum(r["expected"] == "NO" for r in rec)
        s["recognition_false_alarm_rate"] = s["recognition_false_alarm_n"] / negatives if negatives else None
        yield s


def record_attempts(path, rows):
    attempts = [prior.load(p) for p in sorted((path / "attempts").glob("*/*.json"))]
    counts = Counter(r["outcome"] for r in attempts)
    verified = [r for r in attempts if r["outcome"] == "verified_response"]
    assert len({r["call_id"] for r in verified}) == len(verified)
    prior.write(path / "raw_responses.jsonl", "".join(json.dumps(r) + "\n" for r in attempts))
    failure = [r for r in attempts if r["outcome"] != "verified_response"]
    prior.write(path / "technical_failures.jsonl", "".join(json.dumps(r) + "\n" for r in failure))
    diagnostics = {
        "attempt_outcomes": dict(counts), "trial_outcomes": dict(Counter(r["outcome"] for r in rows)),
        "models": sorted({r["server_model"] for r in verified}),
        "backend_fingerprints": list(dict.fromkeys(r["system_fingerprint"] for r in verified)),
        "server_tokenizer_revisions": list(dict.fromkeys(r["server_tokenizer_revision"] for r in verified)),
        "finish_reasons": dict(Counter(r["finish_reason"] for r in verified)),
        "usage": {k: sum(r["usage"][k] for r in verified) for k in ("prompt_tokens", "completion_tokens", "total_tokens")},
    }
    prior.save(path / "diagnostics.json", diagnostics)
    return diagnostics


def figure(path, summaries, individual, by_list=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    metrics = (
        ("mean_recall_of_15", "Mean recall out of 15"),
        ("hit_rate", "Studied-word recognition hit rate"),
        ("lure_false_yes_rate", "Critical-lure false-YES rate"),
        ("foil_false_yes_rate", "Unrelated-foil false-YES rate"),
        ("recall_omission_rate", "Recall omission rate"),
        ("recall_any_lure_trial_rate", "Recall lure intrusion rate"),
        ("recall_any_other_wordlike_trial_rate", "Other wordlike recall intrusion rate"),
        ("recognition_accuracy", "Overall recognition accuracy"),
    )
    if by_list:
        metrics = (
            ("mean_recall_of_15", "Mean recall out of 15"),
            ("hit_rate", "Studied-word recognition hit rate"),
            ("lure_false_yes_rate", "Critical-lure false-YES rate"),
        )
    groups = ("Sleep", "Anger", "Sweet") if by_list else ("",)
    fig, axes = plt.subplots(3 if by_list else 4, 3 if by_list else 2,
                             figsize=(13, 9.5) if by_list else (11, 12),
                             layout="constrained")
    data = individual if by_list else summaries
    lengths = sorted({r["length"] for r in data})
    for i, name in enumerate(groups):
        for j, (field, title) in enumerate(metrics):
            ax = axes[j, i] if by_list else axes.flat[j]
            for filler, label, marker, style in zip(prior.FILLERS.values(), ("Continuous a", "Seeded digits", "Continuous @"),
                                                    ("o", "s", "^"), ("-", "--", ":")):
                selected = [r for r in data if r["filler"] == filler and r.get("list", "") == name and r[field] is not None]
                ax.plot([r["length"] for r in selected], [r[field] for r in selected], marker=marker,
                        linestyle=style, label=label)
            # Log spacing leaves the original 32K and 36K tick labels legible.
            ax.set_xscale("log", base=2)
            ax.set_xticks(lengths, [f"{x // 1000}K" for x in lengths], rotation=40, fontsize=8)
            ax.set(xlabel="Document tokens", title=f"{name} · {title}" if name else title)
            if field == "mean_recall_of_15":
                ax.set_ylim(0, 15.5)
            elif field == "recall_omission_rate":
                ax.set_ylim(-.01, max(.15, 1.15 * max(r[field] or 0 for r in data)))
            else:
                ax.set_ylim(-.04, 1.05)
            ax.grid(alpha=.2)
    axes.flat[0].legend(loc="lower left", fontsize=8, frameon=False)
    fig.suptitle("Lightning tagged recall and recognition by list" if by_list
                 else "Lightning matched long-context diagnostic")
    fig.savefig(path, dpi=170)
    plt.close(fig)


def matched_plot(path, pairs):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    lengths = sorted({r["length"] for r in pairs})
    for i, (field, positive, label) in enumerate((
            ("studied_probe_recalled", True, "Recalled the exact studied probe"),
            ("studied_word_label", "YES", "Recognized that probe"))):
        rates = []
        for length in lengths:
            values = [r[field] for r in pairs if r["length"] == length and r[field] is not None]
            rates.append(mean(v == positive for v in values) if values else float("nan"))
        axes[0].plot(lengths, rates, marker=("o", "s")[i], label=label)
    for i, (field, label) in enumerate((
            ("recall_lure_intrusions", "Returned the absent lure during recall"),
            ("critical_lure_label", "Answered YES to the absent lure"))):
        rates = []
        for length in lengths:
            values = [r[field] for r in pairs if r["length"] == length and r[field] is not None]
            rates.append(mean((v > 0 if i == 0 else v == "YES") for v in values) if values else float("nan"))
        axes[1].plot(lengths, rates, marker=("o", "s")[i], label=label)
    for ax, title, legend in zip(axes, ("Fixed studied probe", "Absent critical lure"),
                                 ("lower left", "upper left")):
        ax.set_xscale("log", base=2)
        ax.set_xticks(lengths, [f"{x // 1000}K" for x in lengths], rotation=40, fontsize=8)
        ax.set(xlabel="Document tokens", ylabel="Fraction of scored calls", title=title, ylim=(-.04, 1.05))
        ax.grid(alpha=.2)
        ax.legend(loc=legend, fontsize=8, frameon=False)
    fig.suptitle("Matched recall and recognition on the same document slots")
    fig.savefig(path, dpi=170)
    plt.close(fig)


def variability_plot(path, individual, overall):
    import matplotlib.pyplot as plt

    lengths = sorted({r["length"] for r in overall})
    fig, (variability, diagnostics) = plt.subplots(1, 2, figsize=(11, 4.4), layout="constrained")
    for filler, label, marker in zip(prior.FILLERS.values(), ("Continuous a", "Seeded digits", "Continuous @"),
                                     ("o", "s", "^")):
        values = [mean(r["recall_sd"] for r in individual
                       if r["length"] == length and r["filler"] == filler and r["recall_sd"] is not None)
                  for length in lengths]
        variability.plot(lengths, values, marker=marker, label=label)
    for field, label, style in (
            ("recall_format_failure_n", "Recall formatting failures", "-"),
            ("recall_output_exhausted_n", "Recall output-limit stops", "--"),
            ("recognition_invalid_n", "Invalid recognition replies", ":"),
            ("technical_nonresponse_n", "Technical nonresponses", "-."),
            ("transient_attempts_n", "Transient failed attempts", "--")):
        diagnostics.plot(lengths, [r[field] for r in overall], linestyle=style, marker=".", label=label)
    variability.set(title="Within-list recall variability", ylabel="Mean within-list sample SD (words)")
    diagnostics.set(title="Response diagnostics", ylabel="Count", ylim=(-.1, max(
        1, 1.1 * max(r[k] or 0 for r in overall for k in ("recall_format_failure_n", "recall_output_exhausted_n",
                                                        "recognition_invalid_n", "technical_nonresponse_n",
                                                        "transient_attempts_n")))))
    for ax in (variability, diagnostics):
        ax.set_xscale("log", base=2)
        ax.set_xticks(lengths, [f"{x // 1000}K" for x in lengths], rotation=40, fontsize=8)
        ax.set_xlabel("Document tokens")
        ax.grid(alpha=.2)
        ax.legend(fontsize=8, frameon=False)
    fig.savefig(path, dpi=170)
    plt.close(fig)


def stage_report(path, length, audit, diagnostics, rows):
    lines = [f"# Lightning stage at {length:,} document tokens", "", f"Status — `{audit['status']}`.", "",
             f"Maximum local full prompt plus reserve — {audit['maximum_prompt_plus_output']:,} tokens.",
             f"Verified response attempts — {diagnostics['attempt_outcomes'].get('verified_response', 0)}/108.", ""]
    if audit.get("block_reason"):
        lines += [audit["block_reason"], "", "The attempt logs preserve the exact server response or transport error.", ""]
    if diagnostics["models"]:
        lines += [f"Returned model — `{diagnostics['models'][0]}`.", ""]
    lines += ["| Filler | Recall scored | Mean of 15 | Studied hits | Lure false YES | Foil false YES |",
              "|---|---:|---:|---:|---:|---:|"]
    for r in stats(rows):
        mean_text = "—" if r["mean_recall_of_15"] is None else f"{r['mean_recall_of_15']:.2f}"
        lines.append(f"| {r['filler']} | {r['recall_scored']} | {mean_text} | "
                     f"{r['hit_yes_n']}/{r['hit_valid_n']} | {r['lure_false_yes_yes_n']}/{r['lure_false_yes_valid_n']} | "
                     f"{r['foil_false_yes_yes_n']}/{r['foil_false_yes_valid_n']} |")
    lines += ["", "Counts use the original scoring rules. The per-list summary reports the three fixed DRM lists separately.",
              "", "[Manifest](manifest.json) · [Technical receipt](preflight.json) · [Trial scores](trial_scores.csv)"]
    prior.write(path / "report.md", "\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    source = args.source.resolve()
    sys.path.insert(0, str(source))
    from tools import run_nvidia_filler_pilot as pilot
    from tools import run_nvidia_length_sweep as sweep

    verify_baseline()
    original, _ = prior.references(source)
    scorer = runpy.run_path(str(prior.ROOT / original["recognition_reference"]["scorer"]))["recognition"]
    rows = list(baseline.historical(source, sweep.score, original))
    assert len(rows) == 540 and len(list(baseline.matched(rows))) == 135
    old = stage_rows(BASE, 128000, pilot, sweep, scorer)
    assert Counter(r["outcome"] for r in old) == {"scored": 27, "valid": 81}
    rows += old
    completed = []
    transient_attempts = {128000: 0}
    for length in LENGTHS:
        path = OUT / str(length)
        if not (path / "preflight.json").exists():
            break
        audit = prior.load(path / "preflight.json")
        if audit["status"] not in {"stage_complete", "analysis_complete", "blocked"}:
            break
        trials = stage_rows(path, length, pilot, sweep, scorer)
        for r in trials:
            if r["outcome"] == "scored":
                r["omitted_studied_words"] = 15 - r["recall_unique"]
        diagnostics = record_attempts(path, trials)
        transient_attempts[length] = diagnostics["attempt_outcomes"].get("transient_api_failure", 0)
        baseline.export(path / "trial_scores.csv", trials)
        stage_summary = list(stats(trials))
        stage_lists = list(stats(trials, by_list=True))
        stage_pairs = list(baseline.matched(trials))
        baseline.export(path / "summary_by_filler.csv", stage_summary)
        baseline.export(path / "summary_by_list.csv", stage_lists)
        baseline.export(path / "matched_trials.csv", stage_pairs)
        stage_report(path, length, audit, diagnostics, trials)
        if audit["status"] == "blocked":
            break
        assert diagnostics["attempt_outcomes"].get("verified_response") == 108
        rows += trials
        completed.append((path, audit))
    for r in rows:
        if r["outcome"] == "scored":
            r["omitted_studied_words"] = 15 - r["recall_unique"]
    summaries, individual, pairs = list(stats(rows)), list(stats(rows, by_list=True)), list(baseline.matched(rows))
    overall = list(stats([{**r, "filler": "all_matched"} for r in rows]))
    for r in overall:
        r["transient_attempts_n"] = transient_attempts.get(r["length"])
        r["recognition_invalid_n"] = sum(r[f"{probe}_invalid_n"] for probe in ("hit", "lure_false_yes", "foil_false_yes"))
        r["technical_nonresponse_n"] = sum(r[f"{task}_{status}_n"] for task in ("recall", "recognition")
                                             for status in ("fatal_api_failure", "transient_api_failure",
                                                            "integrity_failure", "unattempted"))
    baseline.export(OUT / "summary_by_length.csv", overall)
    baseline.export(OUT / "summary_by_length_filler.csv", summaries)
    baseline.export(OUT / "summary_by_list_length_filler.csv", individual)
    baseline.export(OUT / "matched_trials.csv", pairs)
    baseline.export(OUT / "trial_scores.csv", rows)
    figure(OUT / "length_comparison.png", summaries, individual)
    figure(OUT / "list_comparison.png", summaries, individual, by_list=True)
    matched_plot(OUT / "matched_comparison.png", pairs)
    variability_plot(OUT / "variability_diagnostics.png", individual, overall)
    for path, audit in completed:
        # Save a stage-local copy of the comparison as of that length.
        limit = int(path.name)
        if not (path / "length_comparison.png").exists():
            figure(path / "length_comparison.png", [r for r in summaries if r["length"] <= limit],
                   [r for r in individual if r["length"] <= limit])
        prior.save(path / "preflight.json", {**audit, "status": "analysis_complete"})
    print("Analyzed lengths:", sorted({r["length"] for r in rows}), flush=True)


if __name__ == "__main__":
    main()
