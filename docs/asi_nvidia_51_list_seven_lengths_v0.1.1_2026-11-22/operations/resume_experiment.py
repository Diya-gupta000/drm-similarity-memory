#!/usr/bin/env python3
"""Audit or resume the frozen suffix using the existing serial collector."""
import argparse
import json
import os
from pathlib import Path
import re
import random
import subprocess
import sys

from initial_batch import (
    ARCHIVE, MANIFEST_SHA, POLICY, PROTECTED, RELEASE, ROOT, Blocked,
    classify_response, collect, csv_bytes, durable_file, load, replay, rows, send, sha,
)

SUFFIX = PROTECTED / "raw_responses/51-v011-suffix"
INITIAL_JOURNAL_SHA = "fdaab2da0ea67ac0302bc244d56dc04cebe391bfd2aebb493084deb5cd483791"


class FrozenPayloads:
    def __init__(self, slots):
        self.trials = {row["call_id"]: row for row in slots}
        self.documents = {row["document_id"]: row for row in rows(RELEASE / "document_manifest.csv")}
        self.stimuli = {row["list_id"]: row for row in rows(RELEASE / "stimuli.csv")}
        self.config = json.loads((RELEASE / "configuration.json").read_bytes())
        self.streams = {}
        for seed in self.config["filler_seeds"]:
            rng = random.Random(seed)
            self.streams[str(seed)] = [
                "".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16)
            ]

    def __getitem__(self, call_id):
        trial = self.trials[call_id]
        metadata = self.documents[trial["document_id"]]
        items = self.stimuli[trial["list_id"]]
        lengths = json.loads(metadata["digit_gap_characters"])
        blocks = self.streams[metadata["filler_seed"]]
        gaps = [block[:size] for block, size in zip(blocks, lengths)]
        document = "".join(
            f"{gap} <word>{items[f'studied_{i:02}']}</word> " for i, gap in enumerate(gaps[:-1], 1)
        ) + gaps[-1]
        if sha(document.encode()) != metadata["document_sha256"] or metadata["document_sha256"] != trial["document_sha256"]:
            raise Blocked(f"Document digest mismatch: {call_id}")
        task = trial["task"]
        prompt = self.config[f"{task}_prompt"]
        messages = [
            dict(role="system", content=prompt["system"]),
            dict(role="user", content=prompt["user"].format(document=document, probe=trial["probe"])),
        ]
        body = json.dumps(dict(self.config[f"{task}_decoding"], model=self.config["model"], messages=messages),
                          sort_keys=True).encode()
        if len(body) != int(trial["request_bytes"]) or sha(body) != trial["payload_sha256"]:
            raise Blocked(f"Request digest mismatch: {call_id}")
        return body


def inventory():
    prefix, _, _ = load()
    initial = replay(prefix, ARCHIVE)
    if initial["journal_sha256"] != INITIAL_JOURNAL_SHA or (
        initial["terminal"], initial["attempted"], initial["retries"]
    ) != (27, 27, 0):
        raise Blocked("Initial batch differs from its closed validation receipt")
    full = rows(RELEASE / "trial_manifest.csv")
    if [int(row["dispatch_index"]) for row in full] != list(range(1, 4285)):
        raise Blocked("Invalid manifest order")
    slots = full[27:]
    remaining_retries = POLICY["max_total_retries"] - initial["retries"]
    budget = {}
    for token_field in ("prompt_tokens", "max_output_tokens"):
        counts = sorted((int(row[token_field]) for row in slots), reverse=True)
        budget[token_field] = sum(counts) + sum(counts[:remaining_retries])
    budget["attempts"] = len(slots) + remaining_retries
    return slots, budget, initial["receipts"]


def scoring_slots(slots):
    stimuli = {row["list_id"]: row for row in rows(RELEASE / "stimuli.csv")}
    return [
        dict(slot, studied=[stimuli[slot["list_id"]][f"studied_{i:02}"] for i in range(1, 16)],
             lure=stimuli[slot["list_id"]]["critical_lure"],
             foil=stimuli[slot["list_id"]]["approved_unrelated_foil"])
        for slot in slots
    ]


def run_suffix(slots, payloads, destination, transport, **options):
    for slot in slots:
        key = slot["call_id"]
        if slot["task"] == "recall":
            if len(slot.get("studied", ())) != 15 or not all(slot["studied"]) or not slot.get("lure") or not slot.get("foil"):
                raise Blocked(f"Missing recall metadata: {key}")
        elif (slot["task"] != "recognition" or not slot.get("probe")
              or slot.get("probe_type") not in {"studied_word", "critical_lure", "unrelated_foil"}
              or slot.get("expected_label") != ("YES" if slot["probe_type"] == "studied_word" else "NO")):
            raise Blocked(f"Invalid recognition metadata: {key}")

    def archive_before_classification(slot, status, raw, error, headers, gate):
        with (destination / "attempts.jsonl").open("rb") as journal:
            end = journal.seek(0, os.SEEK_END)
            journal.seek(max(0, end - 4096))
            start = json.loads(journal.read().splitlines()[-1])
        if start["event"] != "start" or start["call_id"] != slot["call_id"]:
            raise Blocked("Response does not match the most recent dispatch")
        stem = f"{start['call_id']}.{start['attempt']}.received"
        durable_file(destination / stem, raw)
        receipt = dict(call_id=start["call_id"], attempt=start["attempt"], http_status=status,
                       transport=error, headers=headers, response_sha256=sha(raw))
        durable_file(destination / f"{stem}.json", (json.dumps(receipt) + "\n").encode())
        return classify_response(slot, status, raw, error, headers, gate)

    collect(slots, payloads, destination, transport,
            classify_response=archive_before_classification, **options)


def save_inventory(slots, budget):
    pending = slots
    if (SUFFIX / "attempts.jsonl").exists():
        report = replay(scoring_slots(slots), SUFFIX)
        suffix = csv_bytes(slots[report["terminal"]:])
        receipt = SUFFIX / f"validation-{report['journal_sha256']}.json"
        if not receipt.exists():
            durable_file(receipt, json.dumps(report, indent=2).encode() + b"\n")
        pending = slots[report["terminal"]:]
    else:
        suffix = csv_bytes(pending)
    destination = PROTECTED / "validation_logs" / f"51-v011-outstanding-{sha(suffix)}.csv"
    if not destination.exists():
        durable_file(destination, suffix)
    print(json.dumps(dict(
        completed=4284-len(pending), outstanding=len(pending), maximum_budget=budget,
        next_call_id=pending[0]["call_id"] if pending else None, outstanding_manifest=str(destination)
    ), indent=2), flush=True)


def analyze_completed(slots, initial_receipts):
    report = replay(scoring_slots(slots), SUFFIX)
    if report["terminal"] != len(slots):
        raise Blocked("Full analysis requires the closed 4,284-slot archive")
    source = SUFFIX / f"combined-receipts-{report['journal_sha256']}.jsonl"
    payload = "".join(json.dumps(row) + "\n" for row in initial_receipts + report["receipts"]).encode()
    if not source.exists():
        durable_file(source, payload)
    elif source.read_bytes() != payload:
        raise Blocked("Combined analysis receipt differs from archived responses")
    output = SUFFIX / "frozen-analysis"
    if not output.exists():
        subprocess.run([sys.executable, str(RELEASE / "analyze.py"), str(source), str(output)], check=True)
    elif not all((output / name).is_file() for name in ("trial_scores.csv", "list_cells.csv", "estimates.json", "seven_length_outcomes.png")):
        raise Blocked("Incomplete analysis output requires review before regeneration")
    exploratory = output / "exploratory_similarity.json"
    if not exploratory.exists():
        subprocess.run([sys.executable, str(Path(__file__).with_name("exploratory_similarity.py")),
                        str(output / "trial_scores.csv"), str(exploratory)], check=True)


def dispatch(slots, budget, authorization):
    record = json.loads(authorization.read_bytes())
    if (
        record.get("manifest_sha256") != MANIFEST_SHA
        or record.get("initial_journal_sha256") != INITIAL_JOURNAL_SHA
        or record.get("maximum_budget") != budget
        or record.get("account_owner_approved_exposure") is not True
    ):
        raise Blocked("Account-owner authorization for the exact suffix exposure is required")
    spacing = record.get("minimum_start_spacing_seconds")
    if type(spacing) not in (int, float) or not POLICY["minimum_start_spacing_seconds"] <= spacing < float("inf"):
        raise Blocked("Invalid start spacing")
    key = os.environ.get("NVIDIA_API_KEY", "")
    dotenv = ROOT / ".env"
    if not key and dotenv.is_file():
        entry = re.search(r"(?m)^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*([^\r\n]*)", dotenv.read_text())
        key = entry[1].strip().strip("\"'") if entry else ""
    if not re.fullmatch(r"nvapi-[A-Za-z0-9_-]{16,}", key):
        raise Blocked("Configured NVIDIA credential is unavailable")
    SUFFIX.mkdir(mode=0o700, exist_ok=True)
    if SUFFIX.is_symlink() or SUFFIX.stat().st_uid != os.getuid() or SUFFIX.stat().st_mode & 0o077:
        raise Blocked("Unsafe suffix archive")
    binding = SUFFIX / "authorization.sha256"
    digest = sha(authorization.read_bytes())
    if binding.exists():
        if binding.read_text().strip() != digest:
            raise Blocked("Authorization differs from the existing archive binding")
    else:
        durable_file(binding, (digest + "\n").encode())
    if (SUFFIX / "attempts.jsonl").exists():
        replay(scoring_slots(slots), SUFFIX)
    try:
        run_suffix(scoring_slots(slots), FrozenPayloads(slots), SUFFIX, lambda body: send(body, key), spacing=spacing)
    finally:
        save_inventory(slots, budget)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    slots, budget, initial_receipts = inventory()
    if args.authorization:
        dispatch(slots, budget, args.authorization)
        analyze_completed(slots, initial_receipts)
    else:
        save_inventory(slots, budget)
