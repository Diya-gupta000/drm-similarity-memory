"""Audit actual response text and replay scores from the read-only baseline archive."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE.parent
ROOT = PROTOCOL.parents[1]
sys.path.insert(0, str(PROTOCOL))
from validate_controls import END, START, load_tokenizer

CODE = re.compile(r"(?:[A-Z][0-9]){3}")


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def limited_form(text, record, after_record):
    if text and len(text) < len(record) and record.startswith(text):
        return "label and partial visible code"
    if text.isascii() and text.isdigit() and after_record.lstrip("\n").startswith(text):
        return "digits immediately after visible record"
    return "other"


def score(text, stop, trial):
    if stop == "length":
        return "OUTPUT LIMIT"
    assert stop == "stop"
    trimmed = text.strip()
    if not trimmed:
        return "EMPTY"
    if trimmed == trial["expected"]:
        return "CORRECT"
    if trimmed == "NOT FOUND":
        return "MISS"
    if CODE.fullmatch(trimmed):
        return "WRONG CODE" if trial["control"] == "present" else "FALSE ALARM"
    return "INVALID FORMAT"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path, help="New or empty directory for generated audit files")
    args = parser.parse_args()

    plan = read_csv(PROTOCOL / "proposed_trials.csv")
    docs = {r["document_id"]: r for r in read_csv(PROTOCOL / "document_manifest.csv")}
    run = PROTOCOL / "collection_results_2026-11-18/baseline_run"
    original = {r["trial_id"]: r["outcome"] for r in read_csv(run / "scored_trials.csv")}
    original_summary = json.loads((run / "summary.json").read_bytes())
    probe_specs = json.loads((PROTOCOL / "pre_collection_2026-11-18/request_receipt.json").read_bytes())
    probes = {row["probe_id"]: row for row in probe_specs["probes_verified"]}
    by_id = {r["call_id"]: r for r in plan}
    assert len(by_id) == len(original) == 60 and original.keys() == by_id.keys()
    attempts = defaultdict(list)
    with sqlite3.connect(args.archive.resolve().as_uri() + "?mode=ro", uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        for record in db.execute("""SELECT trial, number, hash, request, finished, status, response, error, metadata
                                    FROM attempts ORDER BY started, number"""):
            attempts[record[0]].append(record)
        assert db.execute("SELECT count(*) FROM quarantine").fetchone() == (0,)
    assert set(attempts) == by_id.keys() | probes.keys()
    assert list(attempts) == list(probes) + list(by_id)

    config = json.loads((ROOT / "results/nvidia_128k_matched_recall_recognition/configuration.json").read_bytes())
    with tempfile.TemporaryDirectory() as scratch:
        tokenizer, _ = load_tokenizer(ROOT, config, Path(scratch))

    def tokens(text):
        return len(tokenizer.encode(text, add_special_tokens=False).ids)

    limited, wrong, empty_errors, followup, probe_checks = [], [], [], [], []
    cells = Counter()
    outcomes = Counter()
    metadata_counts = Counter()
    for trial_id, records in attempts.items():
        trial = by_id.get(trial_id)
        spec = trial or probes[trial_id]
        for rec in records:
            assert rec[2] == spec["payload_sha256"] == sha(rec[3])
            assert rec[4] is not None
        assert len(records) in (1, 2)
        if len(records) == 2:
            first = records[0]
            assert first[1] == 1 and first[5] is None and first[7] == "timeout"
            assert records[1][1] == 2 and first[3] == records[1][3]
            empty_errors.append(dict(trial_id=trial_id, attempt=1, transport_error=first[7]))
        terminal = records[-1]
        assert terminal[5] == 200 and terminal[7] is None
        payload = json.loads(terminal[3])
        response = json.loads(terminal[6])
        assert response["model"] == payload["model"] == config["model"]
        assert len(response["choices"]) == 1
        choice = response["choices"][0]
        message = choice["message"]
        usage = response["usage"]
        prompt_tokens = int(spec["prompt_tokens"])
        assert usage["prompt_tokens"] == prompt_tokens
        assert type(usage["completion_tokens"]) is int and 0 <= usage["completion_tokens"] <= 8
        assert usage["total_tokens"] == prompt_tokens + usage["completion_tokens"]
        assert not message.get("reasoning_content") and not message.get("tool_calls")
        headers = json.loads(terminal[8])
        assert headers.get("x-truncated", "").lower() not in {"true", "1", "yes"}
        assert not headers.get("x-truncation-warning") and "truncat" not in headers.get("warning", "").lower()
        text = message["content"]
        assert text is None or isinstance(text, str)
        text = text or ""
        stop = choice["finish_reason"]
        assert payload["max_tokens"] == 8
        revised = dict(payload, max_tokens=16)
        assert dict(revised, max_tokens=8) == payload
        followup.append(dict(trial_id=trial_id, original_hash=terminal[2],
                             proposed_hash=sha(json.dumps(revised, sort_keys=True).encode()),
                             unchanged_prompt_tokens=prompt_tokens))
        if trial is None:
            assert stop == "stop" and (CODE.fullmatch(text.strip()) or text.strip() == "NOT FOUND")
            probe_checks.append(dict(trial_id=trial_id, server_input_tokens=prompt_tokens,
                                     visible_output=text, server_completion_tokens=usage["completion_tokens"]))
            continue

        doc = docs[trial["document_id"]]
        system, user = payload["messages"]
        document = user["content"].split(START, 1)[1].split(END, 1)[0]
        assert sha(document.encode()) == doc["document_sha256"] == trial["document_sha256"]
        record = doc["present_label"] + " " + doc["present_code"]
        _, following = document.split(f"<record>{record}</record>", 1)
        category = score(text, stop, trial)
        assert original[trial_id] == category
        cell = (int(trial["document_tokens"]), int(trial["position_percent"]), trial["control"],
                int(trial["filler_seed"]))
        cells[cell, category] += 1
        outcomes[trial["control"], category] += 1
        reasoning = usage.get("completion_tokens_details", {}).get("reasoning_tokens")
        local_count = tokens(text)
        metadata_counts[stop, usage["completion_tokens"], local_count, reasoning] += 1
        common = dict(trial_id=trial_id, document_tokens=cell[0], position_percent=cell[1],
                      query_type=cell[2], seed=cell[3], query_label=trial["query_label"],
                      expected_answer=trial["expected"], visible_label=doc["present_label"],
                      visible_code=doc["present_code"], visible_output=text)
        if category == "OUTPUT LIMIT":
            assert usage["completion_tokens"] == 8
            limited.append(dict(**common, server_completion_tokens=usage["completion_tokens"],
                                local_visible_tokens=local_count, stop_reason=stop,
                                server_reasoning_tokens=reasoning,
                                exposed_reasoning=bool(message.get("reasoning_content")),
                                server_cached_prompt_tokens=usage.get("prompt_tokens_details", {}).get("cached_tokens"),
                                refusal=message.get("refusal"), http_status=terminal[5], attempts=len(records),
                                diagnostic_form=limited_form(text, record, following)))
        elif category in {"WRONG CODE", "FALSE ALARM"}:
            trimmed = text.strip()
            qtext = user["content"].split(END, 1)[1]
            wrong.append(dict(**common, outcome=category, copies_visible_code=trimmed == doc["present_code"],
                              copies_visible_label=trimmed == doc["present_label"],
                              copies_query_label=trimmed == trial["query_label"],
                              document_occurrences=document.count(trimmed), query_occurrences=qtext.count(trimmed),
                              total_message_occurrences=system["content"].count(trimmed) + user["content"].count(trimmed)))

    summaries = []
    for length, pos, control in product((128000, 512000), (10, 30, 50, 70, 90), ("present", "absent")):
        seed_values = [cells[(length, pos, control, seed), "OUTPUT LIMIT"] for seed in (1, 2, 3)]
        summaries.append(dict(document_tokens=length, position_percent=pos, query_type=control,
                              seed_1_capped=seed_values[0], seed_2_capped=seed_values[1],
                              seed_3_capped=seed_values[2], capped=sum(seed_values), planned=3))
    assert len(limited) == 27 and len(wrong) == 17
    replay = {
        "planned": len(plan), "http_200": len(plan), "output_limit": len(limited),
        "technically_valid": len(plan) - len(limited), "present_correct": outcomes["present", "CORRECT"],
        "absent_correct": outcomes["absent", "CORRECT"], "absent_false_alarms": outcomes["absent", "FALSE ALARM"],
        "present_wrong_codes": outcomes["present", "WRONG CODE"],
    }
    replay["all_planned_exact_success"] = replay["present_correct"] + replay["absent_correct"]
    assert (replay["output_limit"], replay["technically_valid"], replay["present_correct"],
            replay["absent_correct"], replay["absent_false_alarms"], replay["all_planned_exact_success"]) == (
        27, 33, 11, 5, 7, 16)
    assert original_summary["baseline"]["correct"] == replay["all_planned_exact_success"]
    measurements = {r["present_label"] + " " + r["present_code"]: tokens(r["present_label"] + " " + r["present_code"])
                    for r in docs.values()}
    plain = {r["present_code"]: tokens(r["present_code"]) for r in docs.values()}
    plain["NOT FOUND"] = tokens("NOT FOUND")
    args.output.mkdir(exist_ok=True)
    write_csv(args.output / "output_limit_trials.csv", limited)
    write_csv(args.output / "exclusion_by_condition.csv", summaries)
    write_csv(args.output / "wrong_code_audit.csv", wrong)
    write_csv(args.output / "proposed_16_token_hashes.csv", followup)
    receipt = dict(replay=replay, probe_checks=probe_checks, recovered_attempts=empty_errors,
                   capped_forms=dict(Counter(r["diagnostic_form"] for r in limited)),
                   capped_text_counts=dict(Counter(r["visible_output"] for r in limited)),
                   wrong_text_counts=dict(Counter(r["visible_output"] for r in wrong)),
                   usage_comparison=[dict(stop=stop, server=server, local=local, reasoning=reasoning, count=count)
                                     for (stop, server, local, reasoning), count in sorted(metadata_counts.items())],
                   local_target_tokens=plain, local_label_and_code_tokens=measurements)
    with (args.output / "audit_receipt.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
