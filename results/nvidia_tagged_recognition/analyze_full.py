"""Report the frozen recognition diagnostic with DRM lists as the resampling units."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean

OUT = Path(__file__).resolve().parent
FULL = OUT / "full"
LENGTHS = (16000, 32000, 36000, 48000, 60000)
FILLERS = {"lowercase_a": "a", "random_digits": "Digits", "at_sign": "@"}
LISTS = ("Sleep", "Anger", "Sweet")
PROBES = {"studied_word": "Studied hits", "critical_lure": "Lure false YES",
          "unrelated_foil": "Unrelated false YES"}


def load(path):
    return json.loads(path.read_text())


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def interval(values):
    if any(value is None for value in values):
        return None, None
    samples = sorted(mean(sample) for sample in product(values, repeat=len(LISTS)))
    # Inverse empirical CDF of all 3^3 possible list-cluster bootstrap draws.
    return samples[0], samples[-1]


def pct(value):
    return "—" if value is None else f"{100 * value:.1f}%"


def pp(value):
    return "—" if value is None else f"{100 * value:+.1f} pp"


def score_row(row):
    identifier = row["call_id"]
    smoke_path = OUT / "raw" / f"{identifier}.json"
    paths = sorted((FULL / "attempts" / identifier).glob("*.json"))
    assert not (smoke_path.exists() and paths), f"Duplicate collection: {identifier}"
    if smoke_path.exists():
        paths = [smoke_path]
    history = [load(path) for path in paths]
    assert all(r["call_id"] == identifier and r["payload_sha256"] == row["payload_sha256"] for r in history)
    assert all(r.get("retryable") for r in history[:-1]), identifier
    result = history[-1] if history else {}
    outcome = result.get("outcome", "unattempted")
    if outcome == "failure" and result.get("retryable") and len(history) < 3:
        outcome = "retry_pending"
    score = result.get("score", {})
    usage = result.get("usage", {})
    return {
        **row, "outcome": outcome, "label": score.get("label"), "correct": result.get("correct"),
        "attempts": len(paths), "retries": max(0, len(paths) - 1),
        "terminal_status": result.get("http_status"), "error_reason": result.get("error_reason"),
        "finish_reason": result.get("finish_reason"), "server_prompt_tokens": usage.get("prompt_tokens"),
        "server_completion_tokens": usage.get("completion_tokens"),
        "token_count_matches": result.get("token_count_matches"),
        "response_path": str(paths[-1].relative_to(OUT)) if paths else None,
    }, history


def cell_stats(rows):
    counts = Counter(row["outcome"] for row in rows)
    valid = [row for row in rows if row["outcome"] == "valid"]
    yes = sum(row["label"] == "YES" for row in valid)
    assert all(row["label"] in {"YES", "NO"} for row in valid)
    return {
        "planned": len(rows), "yes": yes, "no": len(valid) - yes, "valid": len(valid),
        "invalid": counts["invalid"], "failed": counts["failure"],
        "unattempted": counts["unattempted"], "retry_pending": counts["retry_pending"],
        "yes_rate": yes / len(valid) if valid else None,
    }


def differences(by_list):
    indexed = {(r["document_tokens"], r["filler"], r["list"], r["probe_type"]): r["yes_rate"] for r in by_list}
    deltas = []
    for filler, probe, (first, last) in product(FILLERS, PROBES,
                                               [*zip(LENGTHS, LENGTHS[1:]), (LENGTHS[0], LENGTHS[-1])]):
        values = {}
        for name in LISTS:
            a, b = indexed[first, filler, name, probe], indexed[last, filler, name, probe]
            values[name] = b - a if a is not None and b is not None else None
        low, high = interval(list(values.values()))
        deltas.append({"filler": filler, "probe_type": probe, "from_tokens": first, "to_tokens": last,
                       **values, "list_mean_change": mean(values.values()) if low is not None else None,
                       "cluster_p025": low, "cluster_p975": high})
    return deltas


def filler_differences(by_list):
    indexed = {(r["document_tokens"], r["filler"], r["list"], r["probe_type"]): r["yes_rate"] for r in by_list}
    deltas = []
    for length, probe, (left, right) in product(LENGTHS, PROBES, combinations(FILLERS, 2)):
        values = {}
        for name in LISTS:
            a, b = indexed[length, left, name, probe], indexed[length, right, name, probe]
            values[name] = b - a if a is not None and b is not None else None
        low, high = interval(list(values.values()))
        deltas.append({"document_tokens": length, "probe_type": probe, "from_filler": left, "to_filler": right,
                       **values, "list_mean_change": mean(values.values()) if low is not None else None,
                       "cluster_p025": low, "cluster_p975": high})
    return deltas


def summarize(rows):
    cells, by_list, pooled, contrasts = {}, [], [], []
    for length, filler, name, probe in product(LENGTHS, FILLERS, LISTS, PROBES):
        group = sorted((r for r in rows if
                        (r["document_tokens"], r["filler"], r["list"], r["probe_type"]) == (length, filler, name, probe)),
                       key=lambda r: r["filler_seed"] or r["repeat"])
        cells[length, filler, name, probe] = group
        outcomes = [r["label"] if r["outcome"] == "valid" else r["outcome"] for r in group]
        by_list.append({"document_tokens": length, "filler": filler, "list": name, "probe_type": probe,
                        **cell_stats(group), **{f"seed_or_repeat_{i}": outcome for i, outcome in enumerate(outcomes, 1)}})
    for length, filler in product(LENGTHS, FILLERS):
        by_probe = {}
        for probe in PROBES:
            groups = [cells[length, filler, name, probe] for name in LISTS]
            per_list = [cell_stats(group)["yes_rate"] for group in groups]
            low, high = interval(per_list)
            stats = cell_stats([r for group in groups for r in group])
            pooled.append({"document_tokens": length, "filler": filler, "probe_type": probe, **stats,
                           "list_mean_rate": mean(per_list) if low is not None else None,
                           "cluster_p025": low, "cluster_p975": high})
            by_probe[probe] = stats, per_list
        lure, lure_lists = by_probe["critical_lure"]
        foil, foil_lists = by_probe["unrelated_foil"]
        pair = [a - b if a is not None and b is not None else None for a, b in zip(lure_lists, foil_lists)]
        low, high = interval(pair)
        delta = lure["yes_rate"] - foil["yes_rate"] if lure["yes_rate"] is not None and foil["yes_rate"] is not None else None
        contrasts.append({"document_tokens": length, "filler": filler, "pooled_delta": delta,
                          "list_mean_delta": mean(pair) if low is not None else None,
                          "cluster_p025": low, "cluster_p975": high, **dict(zip(LISTS, pair))})
    return pooled, by_list, contrasts


def make_figures(pooled, by_list, contrasts, recall):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = ("#267061", "#b05215", "#6651a3")
    markers = ("o", "s", "^")
    xs = [n // 1000 for n in LENGTHS]
    panels = (*PROBES, "delta")
    def plot_values(records, key):
        return [r[key] if r[key] is not None else float("nan") for r in records]

    fig, axes = plt.subplots(2, 2, figsize=(10, 7.5), layout="constrained")
    for ax, panel in zip(axes.flat, panels):
        delta = panel == "delta"
        for filler, color, marker, offset in zip(FILLERS, colors, markers, (-0.55, 0, 0.55)):
            records = [r for r in (contrasts if delta else pooled) if r["filler"] == filler and
                       (delta or r["probe_type"] == panel)]
            key = "list_mean_delta" if delta else "list_mean_rate"
            ax.plot(xs, plot_values(records, key), color=color, linewidth=1, alpha=.75)
            ax.scatter([x + offset for x in xs], plot_values(records, key), label=FILLERS[filler],
                       color=color, marker=marker, zorder=3)
            ax.fill_between(xs, plot_values(records, "cluster_p025"), plot_values(records, "cluster_p975"),
                            color=color, alpha=0.14, linewidth=0)
        ax.set(title="Lure minus unrelated" if delta else PROBES[panel], xticks=xs,
               xlabel="Document length (thousands of tokens)", ylim=(-1.04 if delta else -.035, 1.04))
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
        ax.grid(axis="y", alpha=.25)
        if delta:
            ax.axhline(0, color="0.5", linewidth=.8)
    axes[0, 0].legend(loc="lower right", ncols=3)
    fig.suptitle("Exploratory NVIDIA Nemotron recognition\nList-balanced rates and descriptive list-cluster ranges")
    fig.supxlabel("Markers are offset slightly along the x-axis to show ties.", fontsize=9)
    fig.savefig(FULL / "recognition_by_length.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(4, 3, figsize=(12, 10), layout="constrained", sharex=True)
    for col, name in enumerate(LISTS):
        for filler, color, marker in zip(FILLERS, colors, markers):
            for i, probe in enumerate(PROBES):
                values = [r["yes_rate"] for r in by_list if r["list"] == name and r["filler"] == filler
                          and r["probe_type"] == probe]
                axes[i, col].plot(xs, values, marker=marker, color=color, alpha=.85, label=FILLERS[filler])
            values = [r["mean"] for r in recall if r["list"] == name and r["filler"] == filler]
            axes[3, col].plot(xs, values, marker=marker, color=color, label=FILLERS[filler])
        axes[0, col].set_title(name)
    for row, probe in enumerate(PROBES):
        axes[row, 0].set_ylabel(PROBES[probe])
        for ax in axes[row, :]:
            ax.set_ylim(-.035, 1.035)
            ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    axes[3, 0].set_ylabel("Recall words / 15")
    for ax in axes[3, :]:
        ax.set(xticks=xs, xlabel="Document tokens (thousands)", ylim=(12, 15.1))
    for ax in axes.flat:
        ax.grid(axis="y", alpha=.25)
    axes[0, 0].legend(loc="lower right", ncols=3, fontsize=8)
    fig.suptitle("Recognition by DRM list alongside Diya’s tagged recall")
    fig.savefig(FULL / "list_profiles_and_recall.png", dpi=180)
    plt.close(fig)


def make_report(rows, histories, pooled, contrasts, deltas, recall, ready):
    outcomes = Counter(r["outcome"] for r in rows)
    retries = sum(r["retries"] for r in rows)
    retried = sum(r["retries"] > 0 for r in rows)
    errors = Counter(r.get("error_reason", "unknown") for r in histories if r["outcome"] == "failure")
    invalids = Counter(r.get("error_reason") or r.get("score", {}).get("reason") for r in histories if r["outcome"] == "invalid")
    actual_in = sum(r["server_prompt_tokens"] or 0 for r in rows)
    actual_out = sum(r["server_completion_tokens"] or 0 for r in rows)
    gate = next(r for r in rows if r["call_id"] == "sleep-60000-lowercase_a-1-studied_word")
    gate_count = gate["server_prompt_tokens"]
    gate_note = (f"The 60K gate matched at {gate_count:,} prompt tokens."
                 if gate["token_count_matches"] else "The gate has no verified count.")
    parity = sum(r["token_count_matches"] is True for r in rows)
    complete = all(r["outcome"] in {"valid", "invalid", "failure"} for r in rows)
    metrics = {(r["document_tokens"], r["filler"], r["probe_type"]): r for r in pooled}
    overall = {probe: cell_stats([r for r in rows if r["probe_type"] == probe]) for probe in PROBES}
    studied, lure, unrelated = (overall[probe] for probe in PROBES)
    correct = sum(r["correct"] is True for r in rows)
    lure_cells = []
    for filler, name in product(FILLERS, LISTS):
        group = [r for r in rows if r["probe_type"] == "critical_lure" and
                 r["filler"] == filler and r["list"] == name]
        stats = cell_stats(group)
        if stats["yes"]:
            lure_cells.append(f"{name} with {FILLERS[filler]} filler, {stats['yes']}/{stats['valid']}")
    unchanged = all(d["list_mean_change"] is not None and all(d[name] == 0 for name in LISTS) for d in deltas)
    lines = ["# Exploratory NVIDIA Nemotron recognition", "",
             "This is a diagnostic on the tagged recall pilot documents. The main Qwen3 false-memory experiment is separate.", "",
             f"The model correctly labeled {correct}/{outcomes['valid']} valid responses. It recognized "
             f"{studied['yes']}/{studied['valid']} studied probes, accepted {lure['yes']}/{lure['valid']} critical lures, "
             f"and accepted {unrelated['yes']}/{unrelated['valid']} unrelated probes.",
             "",
             ("All lure false alarms came from " + "; ".join(lure_cells) + ". " if lure_cells else "") +
             ("Every list's rates were unchanged across all five lengths within each filler. " if unchanged else "") +
             "The three lists and one fixed word per probe type per list limit how far these patterns generalize.", "",
             f"{'Completed' if complete else 'Partial'} collection covers {len(histories)} HTTP or transport attempts for 405 planned trials, including nine preserved smoke calls. "
             f"There were {outcomes['valid']} valid responses, {outcomes['invalid']} invalid responses, "
             f"{outcomes['failure']} terminal infrastructure failures, {outcomes['unattempted']} unattempted trials, "
             f"and {outcomes['retry_pending']} waiting for a retry. {retries} retry attempts belonged to {retried} trial IDs.", "",
             f"API failure attempts by reason: {dict(errors) or 'none'}. Invalid outputs by reason: {dict(invalids) or 'none'}. {gate_note}", "",
             f"Recorded terminal usage totals {actual_in:,} prompt tokens and {actual_out:,} completion tokens. "
             f"The frozen preflight budget was {ready['planned_prompt_tokens']:,} prompt tokens and "
             f"{ready['planned_output_reserve_tokens']:,} reserved completion tokens. Maximum assembled prompt plus reserve was "
             f"{ready['maximum_prompt_plus_reserve']:,} under the {ready['client_context_cap']:,}-token cap. "
             f"Server and local prompt counts matched on {parity} trials.", "",
             f"Model ID `{ready['model']}` used temperature 0, top-p 1, seed 20261103, no streaming, "
             "and thinking disabled. The recognition output cap was eight tokens. "
             f"The batch allowed up to {ready['max_in_flight']} in flight and spaced request starts by "
             f"at least {ready['minimum_seconds_between_starts']:.2f} seconds, including retries.", "",
             "Each list used the same three probe words across all conditions. Target token positions matched across fillers and "
             "digit seeds within a list and length, and scaled with document length. Each result came from a fresh request containing "
             "one probe. The 405-call manifest and the nine original smoke records were preserved.", "",
             "Rates are YES divided by valid YES plus NO within each probe type. "
             "The table pools available trials across the three lists and shows numerator and denominator. "
             "For uncertainty, the figures and CSVs use equally weighted list rates, with descriptive 2.5th–97.5th percentile ranges "
             "from all 27 draws that resample the three lists with replacement. Lure-minus-unrelated intervals resample the paired "
             "difference within each list. With only three lists, these ranges describe sensitivity to the sampled lists. "
             "An interval of zero width reflects agreement in these lists, with no claim about a population of lists.", "",
             "| Length | Filler | Studied hits | Lure false YES | Unrelated false YES | Lure − unrelated | Invalid | Failed | Pending |",
             "|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for contrast in contrasts:
        length, filler = contrast["document_tokens"], contrast["filler"]
        cell = [metrics[length, filler, probe] for probe in PROBES]
        rates = [f"{r['yes']}/{r['valid']} ({pct(r['yes_rate'])})" for r in cell]
        bad = sum(r["invalid"] for r in cell)
        failed = sum(r["failed"] for r in cell)
        pending = sum(r["unattempted"] + r["retry_pending"] for r in cell)
        lines.append(f"| {length:,} | {FILLERS[filler]} | {' | '.join(rates)} | {pp(contrast['pooled_delta'])} | {bad} | {failed} | {pending} |")
    lines.extend(["", "## Changes by list and filler", "",
                  "The table compares 60K with 16K within each list. Adjacent-length changes and paired descriptive ranges are in `length_changes.csv`. "
                  "Matched filler contrasts within each length are in `filler_changes.csv`.", "",
                  "| Filler | Probe | Sleep | Anger | Sweet | List mean |",
                  "|---|---|---:|---:|---:|---:|"])
    for d in deltas:
        if (d["from_tokens"], d["to_tokens"]) == (16000, 60000):
            changes = [pp(d[name]) for name in (*LISTS, "list_mean_change")]
            lines.append(f"| {FILLERS[d['filler']]} | {PROBES[d['probe_type']]} | {' | '.join(changes)} |")
    varying = Counter()
    for length, filler, name, probe in product(LENGTHS, FILLERS, LISTS, PROBES):
        valid = [r["label"] for r in rows if r["outcome"] == "valid" and
                 (r["document_tokens"], r["filler"], r["list"], r["probe_type"]) == (length, filler, name, probe)]
        if len(set(valid)) > 1:
            varying[filler] += 1
    lines += ["", "Within-list, length and probe cells with both valid YES and NO across the three seed or repeat slots: "
              + ", ".join(f"{FILLERS[f]} {varying[f]}" for f in FILLERS) + ". "
              "Digits combine stimulus variation and any serving variation. The a and @ repeats hold the payload fixed.", "",
              "## Comparison with Diya’s tagged recall", "",
              "The recall sweep measured recovery of up to 15 tagged words and their ordering. Recognition measures one fixed studied probe, "
              "one absent lure and one absent unrelated probe in separate requests. Recall intrusions and recognition false alarms have different denominators.", "",
              "| Length | a recall mean /15 | Digits recall mean /15 | @ recall mean /15 |",
              "|---:|---:|---:|---:|"]
    for length in LENGTHS:
        means = [mean(r["mean"] for r in recall if r["filler"] == filler and r["length"] == length) for filler in FILLERS]
        lines.append(f"| {length:,} | {' | '.join(f'{m:.2f}' for m in means)} |")
    lines += ["", "Diya observed no critical-lure intrusions in the 180 recall responses, including the Anger documents with a filler. "
              "That recognition false alarm appeared when the model was explicitly asked whether “anger” was present. "
              "Digit recall fell from 14.78 words at 16K to 14.11 at 48K and recovered to 14.56 at 60K, "
              "while recognition of the fixed studied probe with digits stayed at 9/9 at every length. "
              "The foil-word filler condition from the recall sweep is outside this recognition design.", "",
              "Artifacts: `per_call_scores.csv`, `condition_rates.csv`, `list_and_repeat_rates.csv`, "
              "`lure_minus_unrelated.csv`, `length_changes.csv`, `filler_changes.csv`, `recognition_by_length.png`, and "
              "`list_profiles_and_recall.png`. Exact payloads are keyed by their manifest hash in `payloads/`. "
              "Attempt bodies, timestamps, usage and status are under `attempts/`. The nine original smoke records remain in `../raw/`.", ""]
    (FULL / "report.md").write_text("\n".join(lines))
    categories = ("valid", "invalid", "failure", "unattempted", "retry_pending")
    timeline = sorted((r[k], shift) for r in histories for k, shift in (("started_utc", 1), ("completed_utc", -1)))
    active, peak = 0, 0
    for _, shift in timeline:
        active += shift
        peak = max(peak, active)
    summary = {"planned": len(rows), "outcomes": {key: outcomes[key] for key in categories}, "correct_responses": correct,
               "attempts": len(histories), "retried_trial_ids": retried, "peak_in_flight": peak,
               "retry_attempts": retries, "failure_attempt_reasons": dict(errors), "invalid_reasons": dict(invalids),
               "prompt_tokens": actual_in, "completion_tokens": actual_out, "gate_prompt_tokens": gate["server_prompt_tokens"],
               "server_token_parity": parity,
               "varying_cells": dict(varying), "complete": complete}
    (FULL / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recall_summary", type=Path)
    args = parser.parse_args()
    ready = load(FULL / "preflight.json")
    source = load(args.recall_summary)
    filler_map = {"constant": "lowercase_a", "numeric": "random_digits", "at": "at_sign"}
    recall = sorted(({**r, "filler": filler_map[r["filler"]]} for r in source["list_details"]
                     if r["filler"] in filler_map), key=lambda r: r["length"])
    assert len(recall) == 45
    manifest = load(OUT / "manifest.json")
    items = [score_row(r) for r in manifest["calls"]]
    rows, histories = [r for r, _ in items], [a for _, history in items for a in history]
    assert len(rows) == len({r["call_id"] for r in rows}) == 405
    assert len(histories) == sum(r["attempts"] for r in rows)
    pooled, by_list, contrasts = summarize(rows)
    deltas = differences(by_list)
    for name, data in (("per_call_scores", rows), ("condition_rates", pooled), ("list_and_repeat_rates", by_list),
                       ("lure_minus_unrelated", contrasts), ("length_changes", deltas),
                       ("filler_changes", filler_differences(by_list)), ("recall_comparison", recall)):
        write_csv(FULL / f"{name}.csv", data)
    make_report(rows, histories, pooled, contrasts, deltas, recall, ready)
    if all(r["valid"] > 0 for r in pooled):
        make_figures(pooled, by_list, contrasts, recall)


if __name__ == "__main__":
    main()
