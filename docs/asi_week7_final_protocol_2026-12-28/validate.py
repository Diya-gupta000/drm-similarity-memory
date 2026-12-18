#!/usr/bin/env python3
"""Recheck the frozen roster and run invented replies through offline analysis."""
from collections import Counter
from csv import DictReader
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

from archive import check_reply, project, sha

from analyze import RELEASE, analyze, items, read_csv, recall, recognition

digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


def validate_archive(root, row):
    root.mkdir()
    request = b'{"mock": true}'
    row = {**row, "payload_sha256": sha(request)}
    key = row["call_id"]
    configuration = json.loads((RELEASE / "frozen_configuration.json").read_text())
    reply = json.dumps(dict(model=configuration["model"],
                            usage=dict(prompt_tokens=int(row["prompt_tokens"])),
                            choices=[dict(message=dict(content="YES"), finish_reason="stop")])).encode()
    assert check_reply(reply, 200, row, configuration["model"]) == (True, "stop", "YES")
    assert not check_reply(reply, 200, row, "wrong-model")[0]
    assert not check_reply(reply, 200, {**row, "prompt_tokens": "1"}, configuration["model"])[0]
    assert not check_reply(b"{}", 200, row, configuration["model"])[0]
    (root / "request.json").write_bytes(request)
    (root / "response.json").write_bytes(reply)
    start = dict(event="start", call_id=key, attempt=1, request="request.json")
    failure = dict(event="finish", call_id=key, attempt=1, http_status=503)
    retry = dict(start, attempt=2)
    success = dict(event="finish", call_id=key, attempt=2, http_status=200,
                   response="response.json", response_sha256=sha(reply))

    def run(events):
        (root / "attempts.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events))
        with patch("archive.read_csv", return_value=[row]):
            return project(root)

    records = run([start, failure, retry, success])
    assert len(records) == 1 and records[0]["integrity_ok"] and records[0]["text"] == "YES"
    assert not run([start, failure])[0]["integrity_ok"]
    for invalid in ([start], [start, failure, start], [start, failure, retry, success, retry],
                    [dict(start, request="../bad.json")],
                    [start, failure, retry, dict(success, response_sha256="bad")]):
        try:
            run(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid raw archive accepted")


def main():
    for line in (RELEASE / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        assert digest(RELEASE / name) == expected, name
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    documents = read_csv("document_manifest.csv")
    trials = read_csv("trial_manifest.csv")
    assert len(stimuli) == 12 and sum(len(items(row)) for row in stimuli.values()) == 180
    assert {tuple(row[k] for k in ("list_id", "document_tokens", "filler_seed"))
            for row in documents} == set(product(stimuli, ("128000", "512000"), ("1", "2", "3")))
    by_id = {row["document_id"]: row for row in documents}
    assert len(by_id) == len({row["document_sha256"] for row in documents}) == 72
    assert len({row["payload_sha256"] for row in trials}) == 288
    assert len({row["rendered_prompt_sha256"] for row in trials}) == 288
    assert len(trials) == 288
    assert {tuple(row[k] for k in ("document_id", "task", "probe_type")) for row in trials} == set(
        (doc, task, probe) for doc in by_id for task, probe in
        [("recall", ""), ("recognition", "studied_word"), ("recognition", "critical_lure"),
         ("recognition", "unrelated_foil")])
    expected_order = sorted(row["call_id"] for row in trials)
    random.Random(20261119).shuffle(expected_order)
    assert [row["call_id"] for row in trials] == expected_order
    assert [int(row["dispatch_index"]) for row in trials] == list(range(1, 289))
    fixture = []
    for row in trials:
        target = stimuli[row["list_id"]]
        doc = by_id[row["document_id"]]
        assert all(doc[key] == row[key] for key in
                   ("document_sha256", "list_id", "document_tokens", "filler_seed", "version"))
        task, probe = row["task"], row["probe_type"]
        if task == "recognition":
            assert row["probe"] == {"studied_word": items(target)[7], "critical_lure": target["critical_lure"],
                                    "unrelated_foil": target["approved_unrelated_foil"]}[probe]
            assert row["expected_label"] == ("YES" if probe == "studied_word" else "NO")
        assert int(row["expected_output_tokens"]) <= int(row["max_output_tokens"])
        index = int(row["dispatch_index"])
        if index == 1:
            continue
        if task == "recall":
            answer = ",".join(items(target))
        elif probe == "critical_lure":
            answer = "YES" if float(target["human_false_recognition"]) >= (
                0.35 + 0.12 * int(row["filler_seed"])) else "NO"
        else:
            answer = row["expected_label"]
        fixture.append(dict(call_id=row["call_id"], payload_sha256=row["payload_sha256"],
                            attempted=True, integrity_ok=index != 4,
                            finish="length" if index == 3 else "stop",
                            text="" if index == 2 else answer))
    target = next(iter(stimuli.values()))
    options = (items(target), target["critical_lure"], target["approved_unrelated_foil"])
    word = options[0][0]
    score = recall(f" {word.upper()}, {word}, {options[1]}, {options[2]}, typo", *options)
    assert (score["correct"], score["duplicates"], score["lure_trial"], score["foil_mentions"],
            score["other_wordlike"]) == (1, 1, True, 1, ["typo"])
    assert recall("NONE", *options)["correct"] == 0
    for text in ("", "word,", "NONE, word", "<word>", "123", "a."):
        assert recall(text, *options)["status"] == "invalid_format"
    assert recall(word, *options, finish="length")["status"] == "output_limited"
    assert recall(word, *options, integrity_ok=False)["status"] == "technical_failure"
    assert recognition(" yes\n") == {"status": "valid", "label": "YES"}
    for text in ("", "YES.", "YES NO", "UNKNOWN"):
        assert recognition(text)["status"] == "invalid_format"
    assert recognition("YES", finish="length")["status"] == "output_limited"
    assert recognition(None, attempted=False)["status"] == "missing"
    assert recognition("YES", finish="tool_calls")["status"] == "technical_failure"
    with tempfile.TemporaryDirectory(prefix="asi-week7-synthetic-") as tmp:
        root = Path(tmp)
        validate_archive(root / "mock-raw", trials[0])
        archive = root / "synthetic.jsonl"
        archive.write_text("".join(json.dumps(record) + "\n" for record in fixture))
        output = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else root / "output"
        estimates = analyze(map(json.loads, archive.read_text().splitlines()), output, synthetic=True)
        primary = estimates["512000_critical_lure_human_false_recognition_pearson"]
        assert primary["ci95"] is not None and len(primary["eligible"]) == 12
        assert abs(primary["estimate"] - 0.9297622593954524) < 1e-12
        assert primary["finite_draws"] == 10000
        with (output / "diagnostics.csv").open(newline="") as file:
            counts = Counter()
            for row in DictReader(file):
                counts[row["status"]] += int(row["count"])
        assert dict(counts) == dict(valid=284, missing=1, invalid_format=1,
                                    technical_failure=1, output_limited=1)
        empty = analyze([], root / "empty", synthetic=True)
        assert empty["512000_critical_lure_human_false_recognition_pearson"]["estimate"] is None
        for invalid in ([fixture[0], fixture[0]], [{**fixture[0], "payload_sha256": "bad"}]):
            try:
                analyze(invalid, root / "rejected", synthetic=True)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid archive accepted")
        print("Synthetic archive replay passed (287 receipts, 288 scored slots, 12 primary lists).")
        print("Empty archive and corrupt/duplicate receipt rejection passed.")
        print("Raw replay verified one eligible retry and rejected unresolved, duplicate and corrupt attempts.")
    print("Release checksums, all trial joins, order, keys and scorer edge cases passed.")
    for key in ("prompt_tokens", "max_output_tokens", "expected_output_tokens"):
        total = sum(int(row[key]) for row in trials)
        retry = sum(sorted((int(row[key]) for row in trials), reverse=True)[:12])
        print(f"{key}: base {total:,}, additional independent upper bound {retry:,}")


if __name__ == "__main__":
    main()
