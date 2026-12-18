#!/usr/bin/env python3
"""Reconcile both closed target archives, repeat frozen scoring and build the final figures."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import tempfile

from collect_remaining import ARCHIVE, RESULTS, validate_response, sha
from replay import project, read_csv, items, replay

LENGTHS = (128000, 512000)
COLORS = {128000: "#2166ac", 512000: "#b35806"}
LABELS = {"studied_word": "Studied hit", "critical_lure": "Lure false YES",
          "unrelated_foil": "Unrelated foil false YES", "unique_recall": "Exact studied items",
          "recall_lure": "Lure intrusions"}


def load_rows(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def reconcile(root):
    trials = read_csv("trial_manifest.csv")
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    by_call = {row["call_id"]: row for row in trials}
    terminals, dispatches, usage = {}, [], Counter()
    source_digests = {}
    combined = root / "attempts.jsonl"
    with combined.open("xb") as journal:
        for source in (RESULTS / "raw_responses/v1-initial-four-authorized", ARCHIVE):
            blob = (source / "attempts.jsonl").read_bytes()
            if not blob.endswith(b"\n"):
                raise ValueError("Incomplete source journal")
            source_digests[source.name] = sha(blob)
            events = [json.loads(line) for line in blob.splitlines()]
            if len(events) % 2:
                raise ValueError("Unresolved attempt in source archive")
            for start, finish in zip(events[::2], events[1::2]):
                key = start["call_id"]
                trial = by_call[key]
                if start["event"] != "start" or finish["event"] != "finish" or finish["call_id"] != key:
                    raise ValueError(f"Attempt mismatch: {key}")
                if start["attempt"] != finish["attempt"] or key in terminals:
                    raise ValueError(f"Duplicate or mismatched attempt: {key}")
                for event, field, expected in ((start, "request", trial["payload_sha256"]),
                                                (finish, "response", finish["response_sha256"])):
                    filename = event[field]
                    if Path(filename).name != filename or sha((source / filename).read_bytes()) != expected:
                        raise ValueError(f"Archived byte mismatch: {key}")
                    os.link(source / filename, root / filename)
                if start["payload_sha256"] != trial["payload_sha256"]:
                    raise ValueError(f"Request binding mismatch: {key}")
                dispatches.append(start["attempt"])
                stimulus = stimuli[trial["list_id"]]
                scoring_slot = dict(trial, studied=items(stimulus), lure=stimulus["critical_lure"],
                                    foil=stimulus["approved_unrelated_foil"])
                action, category, metadata = validate_response(scoring_slot, finish["http_status"],
                    (source / finish["response"]).read_bytes(), finish["transport"], finish["headers"], False)
                if (action, category) != (finish["disposition"], finish["classification"]):
                    raise ValueError(f"Response status discrepancy: {key}")
                if any(finish.get(k) != value for k, value in metadata.items()):
                    raise ValueError(f"Archived response metadata mismatch: {key}")
                usage.update({k: v for k, v in metadata.get("usage", {}).items()
                              if k in ("prompt_tokens", "completion_tokens")})
                if action == "terminal":
                    terminals[key] = category
            journal.write(blob)
    if set(terminals) != set(by_call):
        raise ValueError(f"Expected 288 terminal trials, found {len(terminals)}")
    receipts = project(root)
    if len(receipts) != 288 or not all(row["integrity_ok"] for row in receipts):
        raise ValueError("Independent archive projector disagrees on target coverage")
    audit = dict(attempts=len(dispatches), retries=dispatches.count(2),
                 status_counts=dict(Counter(terminals.values())), reported_tokens=dict(usage),
                 journal_sha256=sha(combined.read_bytes()), source_journal_sha256=source_digests)
    return receipts, audit


def figures(output, estimates):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cells = load_rows(output / "list_level_summary.csv")
    names = sorted({row["list_id"] for row in cells})
    directory = output / "figures"
    directory.mkdir()
    rows = {(int(row["length"]), row["outcome"], row["list_id"]): row for row in cells}

    def chart(width=7.0, height=4.1):
        fig, ax = plt.subplots(figsize=(width, height), layout="constrained")
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", color="#e5e9ee", linewidth=.6)
        ax.set_axisbelow(True)
        return fig, ax

    def save(fig, basename):
        fig.savefig(directory / f"{basename}.pdf")
        fig.savefig(directory / f"{basename}.png", dpi=250)
        plt.close(fig)

    def ratio(row, scale=1):
        return float(row["mean"]) / scale if row["mean"] else float("nan")

    def description(result):
        n = len(result["eligible"])
        if result["estimate"] is None:
            return f"r undefined · {n} eligible lists"
        ci = result["ci95"]
        interval = f"95% CI {ci[0]:.2f} to {ci[1]:.2f}" if ci else "95% CI undefined"
        return f"r = {result['estimate']:.2f} · {interval} · n = {n}"

    for predictor, name, label in (("human_false_recognition", "human_ai_lure_scatter", "Published human false-recognition rate"),
                                   ("bas", "bas_ai_lure_scatter", "Mean backward associative strength")):
        fig, ax = chart()
        result = estimates[f"512000_critical_lure_{predictor}_pearson"]
        for length in LENGTHS:
            for item in names:
                row = rows[length, "critical_lure", item]
                y = ratio(row)
                marker = "o" if int(row["valid"]) >= 2 else "x"
                ax.scatter(float(row[predictor]), y, color=COLORS[length], alpha=.8,
                           marker=marker, label=f"{length//1000}K" if item == names[0] else None)
        ax.set(xlabel=label, ylabel="NVIDIA critical-lure YES proportion",
               ylim=(-.04, 1.04), title=description(result))
        ax.legend(frameon=False)
        save(fig, name)

    fig, ax = chart(8.5)
    for length in LENGTHS:
        offset = -.15 if length == LENGTHS[0] else .15
        ax.scatter([i+offset for i in range(len(names))],
                   [ratio(rows[length, "critical_lure", n]) for n in names],
                   label=f"{length//1000}K", color=COLORS[length])
    ax.set(xticks=range(len(names)), xticklabels=names, ylabel="Lure YES proportion", ylim=(-.05,1.05))
    ax.tick_params(axis="x", labelrotation=35)
    ax.legend(frameon=False)
    save(fig, "lure_by_list")

    fig, ax = chart()
    for n in names:
        ax.plot((0,1), [ratio(rows[l, "unique_recall", n], 15) for l in LENGTHS],
                color="#6a788f", alpha=.55, marker="o", linewidth=1)
    ax.set(xticks=[0,1], xticklabels=["128K","512K"], xlim=(-.2,1.2), ylim=(0,1.03),
           ylabel="Mean exact recall out of 15 (proportion)", title="Recall by list and document length")
    save(fig, "recall_by_length")

    fig, ax = chart()
    kinds = ["studied_word", "critical_lure", "unrelated_foil"]
    for length in LENGTHS:
        offset = -.16 if length == LENGTHS[0] else .16
        for i, kind in enumerate(kinds):
            v = estimates[f"{length}_{kind}"]
            if v["estimate"] is None:
                continue
            y = v["estimate"]
            interval = v["ci95"]
            ax.scatter(i+offset, y, color=COLORS[length], label=f"{length//1000}K" if i==0 else None)
            if interval:
                ax.vlines(i+offset, *interval, color=COLORS[length])
            ax.annotate(f"n={len(v['eligible'])}", (i+offset, y), xytext=(0, 7), textcoords="offset points",
                        color=COLORS[length], ha="center", fontsize=8)
    ax.set(xticks=range(3), xticklabels=[LABELS[k] for k in kinds], ylim=(-.06,1.12), ylabel="List-weighted YES proportion")
    ax.legend(frameon=False)
    save(fig, "recognition_controls")

    fig, ax = chart(8.5,5.5)
    pairs = {(row["contrast"],row["list_id"]):row for row in load_rows(output / "length_comparison.csv")}
    for j, kind in enumerate(kinds+["unique_recall"]):
        vals = []
        for n in names:
            row = pairs[f"512K_minus_128K_{kind}",n]
            vals.append(float(row["mean"])/(15 if kind=="unique_recall" else 1)
                        if row["mean"] and int(row["pairs"])>=2 else float("nan"))
        ax.scatter(range(len(names)), vals, marker=["o","s","^","D"][j], label=LABELS[kind], alpha=.75)
    ax.axhline(0,color="#7a8594",linewidth=.8)
    ax.set(xticks=range(len(names)), xticklabels=names, ylim=(-1.05,1.05),
           ylabel="512K minus 128K proportion", title="Within-list differences across matched seeds")
    ax.tick_params(axis="x", labelrotation=35)
    ax.legend(ncols=2, frameon=False)
    save(fig, "matched_length_by_list")


def write_report(output, audit, replay_receipt, estimates):
    primary = estimates["512000_critical_lure_human_false_recognition_pearson"]
    effect, interval = primary["estimate"], primary["ci95"]
    if effect is None:
        interpretation = "The primary association is undefined under the frozen coverage or variance rules."
    elif interval is None:
        interpretation = "The observed correlation is descriptive because the bootstrap interval is undefined."
    elif interval[0] <= 0 <= interval[1]:
        interpretation = "The 95% interval spans zero, so these data do not resolve the direction of correspondence."
    elif effect > 0:
        interpretation = "The interval is positive, supporting list-level correspondence in this selected sample."
    else:
        interpretation = "The interval is negative, contrary to the prespecified positive expectation."

    def estimate(key, scale=1):
        row = estimates[key]
        value, ci, count = row["estimate"], row["ci95"], len(row["eligible"])
        if value is None:
            return f"Undefined ({count} eligible lists)"
        interval = f"{ci[0]/scale:.3f} to {ci[1]/scale:.3f}" if ci is not None else "undefined"
        return f"{value/scale:.3f} (95% CI {interval}, {count} lists)"

    outcomes = [("unique_recall", "Exact recall proportion", 15),
                ("recall_lure", "Exact lure intrusion proportion", 1),
                ("studied_word", LABELS["studied_word"], 1),
                ("critical_lure", LABELS["critical_lure"], 1),
                ("unrelated_foil", LABELS["unrelated_foil"], 1)]
    lines = [
        "# Phase 3 AI results",
        "",
        "The frozen experiment used 12 selected DRM lists, 128K and 512K digit-filled documents, and three matched filler seeds. "
        "Each document had independent recall and three recognition probes. The accepted gate records were held apart from the 288 target trials.",
        "",
        f"The archive reconciled {audit['attempts']} attempts, including {audit['retries']} retries. "
        f"Technically compatible responses covered all {replay_receipt['archive_receipts']} target slots. "
        f"Frozen scoring classified {replay_receipt['valid']} outcomes as valid. "
        f"Terminal counts were {', '.join(f'{key} {value}' for key,value in sorted(audit['status_counts'].items()))}. "
        f"Available provider usage totals were {audit['reported_tokens'].get('prompt_tokens',0):,} input tokens and "
        f"{audit['reported_tokens'].get('completion_tokens',0):,} output tokens. "
        "Provider usage omitted on failed attempts is unavailable. Independent replay reconciled every outcome, list rate and the primary uncertainty interval.",
        "",
        "## Primary association",
        "",
        f"The association between published human false recognition and 512K AI critical-lure endorsement was "
        f"**{estimate('512000_critical_lure_human_false_recognition_pearson')}**. "
        f"The analysis had {primary['finite_draws']:,} finite bootstrap draws. "
        "Lists have equal weight. Seeds contribute to their list mean.",
        interpretation,
        "",
        "## Recall and recognition",
        "",
        "| Measure | 128K | 512K | Matched 512K minus 128K |",
        "| --- | --- | --- | --- |",
    ]
    for field, label, scale in outcomes:
        lines.append(f"| {label} | {estimate(f'128000_{field}',scale)} | {estimate(f'512000_{field}',scale)} | "
                     f"{estimate(f'512K_minus_128K_{field}',scale)} |")
    lines.extend([
        "",
        "## Secondary associations",
        "",
        "| Association | 128K | 512K |",
        "| --- | --- | --- |",
        f"| BAS and AI critical-lure endorsement | {estimate('128000_critical_lure_bas_pearson')} | {estimate('512000_critical_lure_bas_pearson')} |",
        f"| Human and AI false recall | {estimate('128000_recall_lure_human_false_recall_pearson')} | {estimate('512000_recall_lure_human_false_recall_pearson')} |",
        f"| AI lure-minus-foil contrast | {estimate('128000_lure_minus_foil')} | {estimate('512000_lure_minus_foil')} |",
        "",
        "The three seeds are matched blocks, and the bootstrap resamples lists. List coverage and missing-response bounds are in the tables. "
        "The experiment measures visible-text retrieval and endorsement on selected lists. It does not identify a shared mechanism with human episodic memory. "
        "The fixed digit filler supports length comparisons within this design.",
        "",
        "Earlier exploratory runs used Sleep, Anger and Sweet. They found zero exact lure intrusions across 315 recall replies, "
        "and 0/9 versus 8/9 lure YES replies at 128K and 512K in digit filler. Earlier 32K digits outperformed alternating foil words, "
        "and 768K repeated @ filler outperformed digits, while relative order remained high among recovered items. "
        "These comparisons used other lists, filler conditions or prompts and are descriptive context for this extension.",
        "",
    ])
    (output / "ai_results.md").write_text("\n".join(lines))
    captions = [
        ("human_ai_lure_scatter", "Published human false recognition versus model lure YES proportions. The title reports the planned 512K Pearson correlation. Crosses mark points based on fewer than two valid seeds."),
        ("bas_ai_lure_scatter", "Published BAS versus model lure YES proportions. The title reports the prespecified secondary 512K association."),
        ("lure_by_list", "Valid-seed lure YES proportions by list and length. Missing means leave gaps."),
        ("recall_by_length", "Mean exact studied-item recovery divided by 15 for each list. Lines connect available means."),
        ("recognition_controls", "Equally weighted eligible-list studied hits, lure false alarms and unrelated-foil false alarms with list-bootstrap intervals."),
        ("matched_length_by_list", "Matched-seed change from 128K to 512K by list. Cells need at least two paired seeds."),
    ]
    figure_lines = ["# Figure captions", ""]
    for index, (name, caption) in enumerate(captions, 1):
        figure_lines.append(f"{index}. {caption} [PDF](figures/{name}.pdf) · [PNG](figures/{name}.png)")
    (output / "figure_captions.md").write_text("\n".join(figure_lines)+"\n")
    (output / "phase4_handoff.md").write_text(
        "# Phase 4 handoff\n\n"
        "Use the [AI results section](ai_results.md), [figure captions](figure_captions.md), "
        "[trial audit](complete_trial_audit.csv), [list summary](list_level_summary.csv), "
        "[matched contrasts](length_comparison.csv) and [validation receipt](final_validation.json). "
        "Keep the earlier three-list and filler work identified as exploratory. "
        "The final competition submission is student-authored.\n"
    )

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    # Same filesystem as the source archive. Hard links are temporary and read only.
    with tempfile.TemporaryDirectory(prefix="merged-v1-", dir=RESULTS / "validation_logs") as scratch:
        receipts, audit = reconcile(Path(scratch))
        args.output.mkdir(parents=True, exist_ok=False)
        replay_receipt = replay(receipts, args.output)
    estimates = json.loads((args.output / "frozen_analysis/estimates.json").read_text())["estimates"]
    figures(args.output, estimates)
    write_report(args.output, audit, replay_receipt, estimates)
    (args.output / "final_validation.json").write_text(json.dumps(dict(**audit, replay=replay_receipt), indent=2))
    print(json.dumps(dict(**audit, replay=replay_receipt), indent=2))


if __name__ == "__main__":
    main()
