"""Run the approved ASI v1.1 experiment using the original collector."""
import argparse
import csv
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE.parent
sys.path.insert(0, str(PROTOCOL / "live_preflight_2026-11-18"))
from live_collector import (Blocked, ROOT, archive, archived_attempts, check_limits,
                            credential, payload_hash, prepare, run_trial, send)

CAP = 16
LIMITS = {
    "max_request_bytes": 512614, "max_context_tokens": 512117,
    "authorized_requests": 124, "authorized_input_tokens": 39692524,
    "authorized_output_tokens": 1984, "minimum_start_interval_seconds": 5,
    "timeout_seconds": 240,
}


def revision_rows():
    path = PROTOCOL / "output_limit_diagnostics_2026-11-18/proposed_16_token_hashes.csv"
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def revised_requests(documents):
    with tempfile.TemporaryDirectory() as scratch:
        probes, trials = prepare(documents, Path(scratch) / "probes")
    original = probes + trials
    revised = []
    for (trial, payload), recorded in zip(original, revision_rows(), strict=True):
        request = dict(payload, max_tokens=CAP)
        digest = payload_hash(request)
        if (recorded["trial_id"] != trial.trial_id or recorded["original_hash"] != trial.payload_hash
                or digest != recorded["proposed_hash"] or trial.prompt_tokens != int(recorded["unchanged_prompt_tokens"])
                or payload_hash(dict(request, max_tokens=8)) != trial.payload_hash or payload["max_tokens"] != 8):
            raise Blocked(f"Revision hash or setting mismatch for {trial.trial_id}")
        revised.append((replace(trial, max_tokens=CAP, payload_hash=digest), request))
    if len(probes) != 2 or len(trials) != 60:
        raise Blocked("Unexpected number of frozen slots")
    return revised


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", type=Path)
    parser.add_argument("archive_path", type=Path)
    parser.add_argument("--stage", choices=("early-check", "remaining"))
    args = parser.parse_args()
    revised = revised_requests(args.documents)
    audit = json.loads((PROTOCOL / "output_limit_diagnostics_2026-11-18/audit_receipt.json").read_bytes())
    if max(audit["local_target_tokens"].values()) + 1 > CAP:
        raise Blocked("Expected answers do not fit")
    local_probe = max(len(x["visible_output"]) for x in audit["probe_checks"])
    if local_probe + 1 > CAP:
        raise Blocked("Expected probe answer does not fit")
    size = max(len(json.dumps(request, sort_keys=True).encode()) for _, request in revised)
    config = dict(LIMITS, account_evidence="Research team authorized v1.1 on the existing NVIDIA Build service.",
                  reviewed_by="Phoebe Song (run authorization)")
    check_limits(config, size)
    if args.stage is None:
        print(json.dumps(dict(version="v1.1", probes=2, experimental_payloads=60,
                              payload_hashes_matched=len(revised), original_document_hashes_verified=30,
                              only_request_change={"max_tokens": [8, CAP]},
                              largest_request_bytes=size, largest_prompt_plus_output=512101 + CAP,
                              input_tokens_first_attempts=sum(t.prompt_tokens for t, _ in revised),
                              local_target_tokens=audit["local_target_tokens"],
                              output_reserve_first_attempts=len(revised) * CAP), indent=2))
        return
    key = credential(os.environ, ROOT / ".env")
    with archive(args.archive_path) as db:
        # A foreign archive fails the original per-request hash check before a resend.
        transport = lambda request, seconds: send(request, key, seconds)
        if args.stage == "remaining":
            for index, (trial, _) in enumerate(revised[:4]):
                row = db.execute("SELECT receipt FROM outcomes WHERE trial=?", (trial.trial_id,)).fetchone()
                if row is None:
                    raise Blocked("The two probes and first two baseline slots must be completed and reviewed")
                receipt = json.loads(row[0])
                if receipt["outcome"]["pause"] or receipt["issues"] or (
                    index < 2 and receipt["probe_passed"] is not True
                ):
                    raise Blocked(f"Technical gate failed for {trial.trial_id}")
        selection = enumerate(revised[:4]) if args.stage == "early-check" else enumerate(revised[4:], start=4)
        for index, (trial, payload) in selection:
            result = run_trial(db, trial, payload, config, transport, probe=index < 2)
            if index < 4:
                body = archived_attempts(db, trial)[-1].body
                choice = body["choices"][0]
                print(json.dumps(dict(trial_id=trial.trial_id, finish_reason=choice["finish_reason"],
                                      completion_tokens=body["usage"]["completion_tokens"],
                                      output=choice["message"]["content"], **result)), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Blocked as exc:
        sys.exit(f"Replication paused: {exc}")
