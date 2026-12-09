"""Re-score archived v1.1 responses and pair them with the frozen v1.0 scores."""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys

from run_replication import CAP, PROTOCOL, revision_rows
from collector import COMPLETED, Trial, load_trials, read_rows
from prepare_requests import MODEL

sys.path.insert(0, str(PROTOCOL / "collection_results_2026-11-18"))
from analyze_archive import (CONTROLS, LENGTHS, POSITIONS, analyze as analyze_v10, counts,
                             plot, position_pattern, rescore, write_csv)


def analyze(db):
    revisions = revision_rows()
    trials = [replace(t, max_tokens=CAP, payload_hash=r["proposed_hash"])
              for t, r in zip(load_trials(), revisions[2:], strict=True)
              if t.trial_id == r["trial_id"] and t.payload_hash == r["original_hash"]]
    if len(trials) != 60:
        raise ValueError("Experimental hashes do not match revision ledger")
    candidate = next(row["code"] for row in read_rows("candidates.csv") if row["candidate_id"] == "RC-07")
    probes = [Trial(r["trial_id"], "present", candidate, candidate, MODEL, int(r["unchanged_prompt_tokens"]),
                    CAP, r["proposed_hash"], length, 50, 901)
              for length, r in zip(LENGTHS, revisions[:2], strict=True)]
    attempts = [dict(zip(("trial_id", "attempt", "payload_sha256", "started_utc_epoch",
                          "finished_utc_epoch", "http_status", "transport_error"), values, strict=True))
                for values in db.execute("""SELECT trial, number, hash, started, finished, status, error
                                            FROM attempts ORDER BY started""")]
    starts = [a["trial_id"] for a in attempts if a["attempt"] == 1]
    if starts != [t.trial_id for t in (probes + trials)[:len(starts)]]:
        raise ValueError("Archived requests do not follow frozen order")
    visible_records = {r["document_id"]: f"{r['present_label']} {r['present_code']}"
                       for r in read_rows("document_manifest.csv")}
    probe_results = []
    rows = []
    for trial in probes + trials:
        is_probe = trial in probes
        category, copied, server, passed = rescore(db, trial, probe=is_probe)
        terminal = db.execute("SELECT response FROM attempts WHERE trial=? ORDER BY number DESC LIMIT 1",
                              (trial.trial_id,)).fetchone()
        try:
            body = json.loads(terminal[0]) if terminal and terminal[0] else {}
        except (ValueError, UnicodeError):
            body = {}
        usage = body.get("usage") if isinstance(body, dict) else None
        usage = usage if isinstance(usage, dict) else {}
        choices = body.get("choices") if isinstance(body, dict) else None
        choice = choices[0] if isinstance(choices, list) and choices and isinstance(choices[0], dict) else {}
        message = choice.get("message")
        output = message.get("content") if isinstance(message, dict) else None
        normalized = output.strip() if isinstance(output, str) else ""
        record_echo = normalized == visible_records.get(trial.trial_id.rsplit("-", 1)[0])
        measured = dict(outcome=category, server_input_tokens=server,
                        completion_tokens=usage.get("completion_tokens"),
                        reasoning_tokens=(usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                        finish_reason=choice.get("finish_reason"), visible_output=output,
                        exact_visible_label_plus_code=record_echo)
        if is_probe:
            probe_results.append(dict(trial_id=trial.trial_id, passed=passed, **measured))
        else:
            rows.append(dict(trial_id=trial.trial_id, length=trial.length, position=trial.position, seed=trial.seed,
                             control=trial.control, expected=trial.expected, copied_distractor=copied, **measured))
    return rows, probe_results, attempts


def cells(rows):
    return [dict(length=length, position=position, control=control,
                 **counts([r for r in rows if (r["length"], r["position"], r["control"]) ==
                           (length, position, control)]))
            for length, position, control in product(LENGTHS, POSITIONS, CONTROLS)]


def summary(rows):
    return dict(overall=counts(rows),
                by_control={c: counts([r for r in rows if r["control"] == c]) for c in CONTROLS},
                by_length_and_control=[dict(length=l, control=c, **counts([
                    r for r in rows if r["length"] == l and r["control"] == c
                ])) for l, c in product(LENGTHS, CONTROLS)],
                by_seed_and_control=[dict(seed=s, control=c, **counts([
                    r for r in rows if r["seed"] == s and r["control"] == c
                ])) for s, c in product((1, 2, 3), CONTROLS)],
                cells=cells(rows), paired_position_contrasts=position_pattern(rows))


def write_json(path, obj):
    with path.open("x") as stream:
        json.dump(obj, stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("replication", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.original.resolve().as_uri() + "?mode=ro", uri=True) as original:
        old_rows, _, _ = analyze_v10(original)
    with sqlite3.connect(args.replication.resolve().as_uri() + "?mode=ro", uri=True) as replica:
        replica.execute("BEGIN")
        new_rows, probes, attempts = analyze(replica)
    if not attempts:
        raise ValueError("No actual v1.1 attempts to analyze")
    old_by_id = {r["trial_id"]: r for r in old_rows}
    pairs = [dict(trial_id=r["trial_id"], length=r["length"], position=r["position"], seed=r["seed"],
                  control=r["control"], original=old_by_id[r["trial_id"]]["outcome"], replication=r["outcome"])
             for r in new_rows]
    both = {}
    for control in CONTROLS:
        comparable = [r for r in pairs if r["control"] == control and
                      {r["original"], r["replication"]} <= COMPLETED]
        both[control] = dict(slots=len(comparable), original_correct=sum(r["original"] == "CORRECT" for r in comparable),
                             replication_correct=sum(r["replication"] == "CORRECT" for r in comparable))
    cap_transitions = {c: dict(Counter(r["replication"] for r in pairs
                                      if r["control"] == c and r["original"] == "OUTPUT LIMIT"))
                       for c in CONTROLS}
    result = dict(original=summary(old_rows), replication=summary(new_rows), probes=probes,
                  both_technically_valid=both, original_cap_transitions=cap_transitions,
                  actual_attempts=dict(Counter(str(a["http_status"]) if a["http_status"] is not None
                                                else a["transport_error"] or "in_flight" for a in attempts)))
    args.output.mkdir(mode=0o700)
    write_csv(args.output / "scored_trials.csv", new_rows, list(new_rows[0]))
    write_csv(args.output / "paired_trials.csv", pairs, list(pairs[0]))
    write_csv(args.output / "raw_response_index.csv", attempts, list(attempts[0]))
    position = [dict(version=version, **cell) for version in ("original", "replication") for cell in result[version]["cells"]]
    fields = [name for name in position[0] if name != "outcomes"]
    write_csv(args.output / "position_accuracy.csv", position, fields)
    write_json(args.output / "comparison.json", result)
    write_json(args.output / "technical_probe_receipts.json", probes)
    if result["replication"]["overall"]["technically_completed"]:
        plot(result["replication"]["cells"], args.output / "retrieval_by_position_16.png")
        plot(result["original"]["cells"], args.output / "retrieval_by_position_8.png")


if __name__ == "__main__":
    main()
