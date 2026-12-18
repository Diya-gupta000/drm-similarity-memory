#!/usr/bin/env python3
"""Materialize the verified target suffix without any provider access."""
import argparse
import csv
import json
import os
from pathlib import Path
import random

from collector_v1 import CONFIG, HERE, sha
from analyze import items, read_csv


def prepare(manifest, output):
    trials = read_csv("trial_manifest.csv")[4:]
    with manifest.open(newline="") as file:
        if list(csv.DictReader(file)) != trials:
            raise ValueError("Checkpoint does not match the frozen 284-slot suffix")
    documents = {row["document_id"]: row for row in read_csv("document_manifest.csv")}
    stimuli = {row["list_id"]: row for row in read_csv("frozen_12_list_manifest.csv")}
    streams = {}
    for seed in CONFIG["filler_seeds"]:
        rng = random.Random(seed)
        streams[seed] = ["".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16)]

    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    saved_documents = {}
    for trial in trials:
        document_id = trial["document_id"]
        if document_id not in saved_documents:
            meta = documents[document_id]
            words = items(stimuli[meta["list_id"]])
            gaps = [block[:size] for block, size in zip(streams[int(meta["filler_seed"])],
                                                        json.loads(meta["digit_gap_characters"]))]
            document = "".join(f"{gap} <word>{word}</word> " for gap, word in zip(gaps, words)) + gaps[-1]
            if sha(document.encode()) != meta["document_sha256"]:
                raise ValueError(f"Document hash mismatch: {document_id}")
            saved_documents[document_id] = document
        document = saved_documents[document_id]
        meta = documents[document_id]
        if meta["document_sha256"] != trial["document_sha256"]:
            raise ValueError(f"Trial document hash mismatch: {trial['call_id']}")
        task = trial["task"]
        prompt = CONFIG[f"{task}_prompt"]
        messages = [
            {"role": "system", "content": prompt["system"]},
            {"role": "user", "content": prompt["user"].format(document=document, probe=trial["probe"])},
        ]
        payload = dict(CONFIG[f"{task}_decoding"], model=CONFIG["model"], messages=messages)
        wire = json.dumps(payload, sort_keys=True).encode()
        if sha(wire) != trial["payload_sha256"]:
            raise ValueError(f"Canonical request hash mismatch: {trial['call_id']}")
        with (output / f"{trial['call_id']}.request").open("xb") as file:
            file.write(wire)
    receipt = dict(status="prepared_not_dispatched", request_count=len(trials), first_index=5, last_index=288,
                   manifest_sha256=sha(manifest.read_bytes()), confirmed_paid_overage_protection=False)
    with (output / "preparation_receipt.json").open("x") as file:
        json.dump(receipt, file, indent=2)
        file.write("\n")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    print(json.dumps(prepare(HERE / "remaining_target_trials.csv", args.output)))
