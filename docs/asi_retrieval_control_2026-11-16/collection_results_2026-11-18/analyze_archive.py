"""Re-score the frozen 60-slot experiment from a read-only collector archive."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sqlite3
import sys

PROTOCOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROTOCOL / "live_preflight_2026-11-18"))
from live_collector import Blocked, archived_attempts
from collector import COMPLETED, Trial, load_trials, probe_issues, read_rows, reconcile
from prepare_requests import MODEL

LENGTHS = (128000, 512000)
POSITIONS = (10, 30, 50, 70, 90)
CONTROLS = ("present", "absent")


def rescore(db, trial, *, probe=False):
    try:
        events = archived_attempts(db, trial)
    except Blocked as exc:
        if "unknown delivery" not in str(exc):
            raise
        return "UNRESOLVED DELIVERY", False, None, None
    outcome = reconcile(trial, events, closed=True)["outcome"]
    if not events:
        return outcome.category, False, None, None
    issues = probe_issues(trial, events[-1])
    category = ("TRUNCATION INDICATOR" if "TRUNCATION INDICATOR" in issues
                else outcome.category)
    returned = events[-1].body
    usage = returned.get("usage") if isinstance(returned, dict) else None
    prompt_tokens = usage.get("prompt_tokens") if isinstance(usage, dict) else None
    return category, outcome.copied_distractor and category == "FALSE ALARM", prompt_tokens, not issues if probe else None


def counts(rows):
    outcomes = Counter(r["outcome"] for r in rows)
    valid = sum(outcomes[k] for k in COMPLETED)
    correct = outcomes["CORRECT"]
    controls = {row["control"] for row in rows}
    technical = {key: value for key, value in outcomes.items() if key not in COMPLETED}
    return dict(planned=len(rows), technically_completed=valid, correct=correct,
                accuracy=correct / valid if valid else None,
                planned_success=correct / len(rows), false_alarms=outcomes["FALSE ALARM"],
                false_alarm_rate=outcomes["FALSE ALARM"] / valid
                if valid and controls == {"absent"} else None,
                misses=outcomes["MISS"],
                miss_rate=outcomes["MISS"] / valid if valid and controls == {"present"} else None,
                wrong_codes=outcomes["WRONG CODE"], invalid_format=outcomes["INVALID FORMAT"],
                invalid_format_rate=outcomes["INVALID FORMAT"] / valid if valid else None,
                empty=outcomes["EMPTY"], distractor_copies=sum(r["copied_distractor"] for r in rows),
                missing=outcomes["MISSING"], unresolved_delivery=outcomes["UNRESOLVED DELIVERY"],
                technical_failures=sum(technical.values()) - outcomes["MISSING"] - outcomes["UNRESOLVED DELIVERY"],
                outcomes=dict(outcomes))


def position_pattern(rows):
    measures = []
    for length in LENGTHS:
        for seed in (1, 2, 3):
            block = {r["position"]: r["outcome"] for r in rows
                     if r["length"] == length and r["control"] == "present" and r["seed"] == seed}
            if not all(block[pos] in COMPLETED for pos in (10, 50, 90)):
                measures.append(dict(length=length, seed=seed, edge_minus_middle=None, both_edges_higher=None))
                continue
            early, middle, late = (int(block[pos] == "CORRECT") for pos in (10, 50, 90))
            measures.append(dict(length=length, seed=seed, edge_minus_middle=(early + late) / 2 - middle,
                                 both_edges_higher=early > middle and late > middle))
    return measures


def analyze(db):
    probe_receipt = json.loads((PROTOCOL / "pre_collection_2026-11-18/request_receipt.json").read_bytes())
    candidate = next(r for r in read_rows("candidates.csv") if r["candidate_id"] == "RC-07")
    trials = load_trials()
    probes = []
    for length, spec in zip(LENGTHS, probe_receipt["probes_verified"], strict=True):
        trial = Trial(spec["probe_id"], "present", candidate["code"], candidate["code"], MODEL,
                      spec["prompt_tokens"], 8, spec["payload_sha256"], length, 50, 901)
        category, _, server, passed = rescore(db, trial, probe=True)
        probes.append(dict(trial_id=trial.trial_id, expected_input_tokens=trial.prompt_tokens,
                           reported_input_tokens=server, outcome=category, passed=passed))
    expected_ids = {t.trial_id for t in trials} | {r["trial_id"] for r in probes}
    if {r[0] for r in db.execute("SELECT DISTINCT trial FROM attempts")} - expected_ids:
        raise ValueError("Archive contains request IDs outside the frozen experiment")
    rows = []
    for trial in trials:
        category, copied, server, _ = rescore(db, trial)
        rows.append(dict(trial_id=trial.trial_id, length=trial.length, position=trial.position,
                         seed=trial.seed, control=trial.control, expected=trial.expected,
                         outcome=category, copied_distractor=copied, server_input_tokens=server))
    cells = [
        dict(length=length, position=pos, control=control, **counts([
            r for r in rows if (r["length"], r["position"], r["control"]) == (length, pos, control)
        ]))
        for length in LENGTHS for pos in POSITIONS for control in CONTROLS
    ]
    summary = dict(probes=probes, baseline=counts(rows),
                   by_control={control: counts([r for r in rows if r["control"] == control])
                               for control in CONTROLS},
                   by_seed_and_control=[
                       dict(seed=seed, control=control, **counts([
                           r for r in rows if r["seed"] == seed and r["control"] == control
                       ]))
                       for seed in (1, 2, 3) for control in CONTROLS
                   ],
                   cells=cells, paired_position_contrasts=position_pattern(rows))
    indexed = {(r["length"], r["position"], r["seed"], r["control"]): r["outcome"] for r in rows}
    summary["paired_length_contrasts"] = []
    for pos in POSITIONS:
        for seed in (1, 2, 3):
            for control in CONTROLS:
                short, long = (indexed[(length, pos, seed, control)] for length in LENGTHS)
                delta = int(long == "CORRECT") - int(short == "CORRECT") if {short, long} <= COMPLETED else None
                summary["paired_length_contrasts"].append(
                    dict(position=pos, seed=seed, control=control, long_minus_short=delta))
    summary["all_slots_technically_completed"] = (
        all(r["passed"] for r in probes) and summary["baseline"]["technically_completed"] == 60)
    attempts = [dict(zip(("trial_id", "attempt", "payload_sha256", "started_utc_epoch",
                          "finished_utc_epoch", "http_status", "transport_error"), record, strict=True))
                for record in db.execute("""SELECT trial, number, hash, started, finished, status, error
                                            FROM attempts ORDER BY started, trial, number""")]
    return rows, summary, attempts


def plot(cells, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True, layout="constrained")
    for control, ax, title in zip(CONTROLS, axes, ("Present label: exact code", "Absent label: NOT FOUND"), strict=True):
        for length, color, marker in zip(LENGTHS, ("#126B61", "#996326"), ("o", "s"), strict=True):
            values = {r["position"]: r["accuracy"] for r in cells
                      if (r["control"], r["length"]) == (control, length)}
            ax.plot(POSITIONS, [float("nan") if values[pos] is None else values[pos] for pos in POSITIONS],
                    color=color, marker=marker, label=f"{length // 1000}K")
        ax.set(title=title, xlabel="Visible record position (%)", xticks=POSITIONS, ylim=(-0.05, 1.05))
        ax.grid(axis="y", alpha=0.25)
        ax.legend(frameon=False)
    axes[0].set_ylabel("Accuracy among technically completed calls")
    fig.savefig(out, dpi=180)
    plt.close(fig)


def write_csv(path, rows, fields):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path, help="New output directory; existing results are preserved")
    args = parser.parse_args()
    with sqlite3.connect(f"{args.database.resolve().as_uri()}?mode=ro", uri=True) as db:
        db.execute("BEGIN")  # Use a consistent snapshot of attempts and responses.
        rows, summary, attempts = analyze(db)
    if not attempts:
        parser.exit(1, "Archive contains zero dispatches; no results were written.\n")
    args.output.mkdir(mode=0o700)
    write_csv(args.output / "raw_response_index.csv", attempts, list(attempts[0]))
    write_csv(args.output / "scored_trials.csv", rows, list(rows[0]))
    cell_fields = [key for key in summary["cells"][0] if key != "outcomes"]
    write_csv(args.output / "position_accuracy.csv", summary["cells"], cell_fields)
    with (args.output / "summary.json").open("x") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    if summary["baseline"]["technically_completed"]:
        plot(summary["cells"], args.output / "retrieval_by_position.png")


if __name__ == "__main__":
    main()
