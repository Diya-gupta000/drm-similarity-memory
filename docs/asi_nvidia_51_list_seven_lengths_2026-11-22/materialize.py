#!/usr/bin/env python3
"""Reproduce one canonical request from the candidate ledger without sending it."""
import argparse
import json
from pathlib import Path
import random

from build import HERE, WORDS, read, sha


def payload_for(call_id):
    trials = {row["call_id"]: row for row in read(HERE / "trial_manifest.csv")}
    documents = {row["document_id"]: row for row in read(HERE / "document_manifest.csv")}
    stimuli = {row["list_id"]: row for row in read(HERE / "stimuli.csv")}
    trial = trials[call_id]
    document_row = documents[trial["document_id"]]
    stimulus = stimuli[trial["list_id"]]
    words = [stimulus[key] for key in WORDS]
    rng = random.Random(int(document_row["filler_seed"]))
    gaps = ["".join(rng.choice("0123456789") for _ in range(72000))[:length]
            for length in json.loads(document_row["digit_gap_characters"])]
    document = "".join(f"{gap} <word>{word}</word> " for gap, word in zip(gaps, words)) + gaps[-1]
    if sha(document) != document_row["document_sha256"] or sha(document) != trial["document_sha256"]:
        raise ValueError(f"Frozen document digest mismatch: {call_id}")
    config = json.loads((HERE / "configuration.json").read_text())
    task = trial["task"]
    prompt = config[f"{task}_prompt"]
    messages = [dict(role="system", content=prompt["system"]),
                dict(role="user", content=prompt["user"].format(document=document, probe=trial["probe"]))]
    request = json.dumps(dict(config[f"{task}_decoding"], model=config["model"], messages=messages),
                         sort_keys=True).encode()
    if sha(request) != trial["payload_sha256"] or len(request) != int(trial["request_bytes"]):
        raise ValueError(f"Frozen request digest mismatch: {call_id}")
    return request


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("call_id")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    request = payload_for(args.call_id)
    with args.output.open("xb") as file:
        file.write(request)
