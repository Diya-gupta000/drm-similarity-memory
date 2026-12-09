"""Resume the frozen NVIDIA recognition manifest without modifying smoke artifacts."""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import fcntl
import json
from pathlib import Path
import re
import runpy
import sys

import requests

from run_smoke import COMMIT, OUT, ROOT, SCORER, SWEEP, load, payload_for, render, save

FULL = OUT / "full"
GATE = "sleep-60000-lowercase_a-1-studied_word"
TRANSIENT = {408, 429, 500, 502, 503, 504}
ATTEMPTS = 3
MAX_IN_FLIGHT = 3
START_SPACING = 2.05  # below 30 starts per minute, including retries


def utc():
    return datetime.now(timezone.utc).isoformat()


def verify(source, pilot):
    manifest_path = OUT / "manifest.json"
    manifest = load(manifest_path)
    provenance = manifest["recall_sweep_provenance"]
    plan = load(source / SWEEP / "plan.json")
    assert manifest["status"] == "smoke_recorded" and manifest["attempted_calls"] == 9
    assert provenance["commit"] == COMMIT
    assert provenance["manifest_sha256"] == pilot.sha((source / SWEEP / "plan.json").read_bytes())
    assert provenance["validation_sha256"] == pilot.sha((source / SWEEP / "validation.json").read_bytes())
    assert provenance["model_id"] == plan["model"] == pilot.MODEL == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert provenance["endpoint"] == plan["endpoint"] == pilot.ENDPOINT == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert provenance["tokenizer"] == plan["tokenizer"]
    assert provenance["context_tokens"] == plan["client_context_cap"] == 65536
    protocol = manifest["recognition_reference"]
    assert protocol["labels"] == ["YES", "NO"] and protocol["output_reserve_tokens"] == 8
    assert provenance["recognition_decoding"] == {**plan["decoding"], "max_tokens": 8}
    assert pilot.sha((ROOT / protocol["protocol"]).read_text()) == protocol["protocol_sha256"]
    assert pilot.sha(SCORER.read_bytes()) == protocol["scorer_sha256"]
    for name, digest in provenance["tokenizer"]["files"].items():
        assert pilot.sha((pilot.OUT / "tokenizer" / name).read_bytes()) == digest
    scorer = runpy.run_path(str(SCORER))["recognition"]
    rows = manifest["calls"]
    assert len(rows) == len({r["call_id"] for r in rows}) == 405
    assert Counter(r["expected"] for r in rows) == {"YES": 135, "NO": 270}
    assert {r["document_tokens"] for r in rows} == {16000, 32000, 36000, 48000, 60000}
    assert {r["filler"] for r in rows} == {"lowercase_a", "random_digits", "at_sign"}
    assert {r["list"] for r in rows} == {"Sleep", "Anger", "Sweet"}
    design = Counter((r["document_tokens"], r["filler"], r["list"], r["probe_type"]) for r in rows)
    assert len(design) == 135 and set(design.values()) == {3}
    smoke = {r["call_id"]: r for r in rows if r["planned_smoke"]}
    files = {p.stem: p for p in (OUT / "raw").glob("*.json")}
    assert len(smoke) == 9 and smoke.keys() == files.keys()
    for call_id, path in files.items():
        original, row = load(path), smoke[call_id]
        assert all(original[k] == v for k, v in row.items() if k != "status")
        assert original["correct"] and original["outcome"] == row["status"] == "valid"
        assert original["http_status"] == 200 and original["token_count_matches"]
        body = json.loads(original["raw_body"])
        choice = body["choices"][0]
        assert body["model"] == original["server_model"] == provenance["model_id"]
        assert body["usage"] == original["usage"] and body["usage"]["prompt_tokens"] == row["prompt_tokens"]
        assert choice["finish_reason"] == original["finish_reason"] == "stop"
        score = scorer(choice["message"]["content"], policy="binary")
        assert score == original["score"] and score["label"] == row["expected"]

    tok, template = pilot.load_tokenizer()
    checks = load(OUT / "document_checks.json")
    materials, payloads = {}, {}
    for row in rows:
        path = row["material"]
        if path not in materials:
            file = source / path
            material = load(file)
            check = checks[path]
            assert pilot.sha(file.read_bytes()) == check["file_sha256"]
            doc = material["document"]
            tags = re.findall(r"<word>(.*?)</word>", doc)
            info = manifest["reference_lists"][row["list"]]
            assert tags == material["items"] == info["published_order"]
            assert len(tags) == 15 and pilot.sha(doc) == material["document_sha256"]
            assert pilot.n_tokens(tok, doc) == row["document_tokens"] == check["document_tokens"]
            gaps = re.split(r"<word>.*?</word>", doc)
            pattern = {"lowercase_a": "a+", "random_digits": "[0-9]+", "at_sign": "@+"}[row["filler"]]
            assert len(gaps) == 16 and all(re.fullmatch(pattern, g.strip()) for g in gaps)
            materials[path] = material
        material = materials[path]
        assert material["document_sha256"] == row["document_sha256"]
        if row["filler"] == "random_digits":
            assert row["filler_seed"] in (1, 2, 3) and row["filler_seed"] == row["seed_slot"]
        else:
            assert row["filler_seed"] is None
        info = manifest["reference_lists"][row["list"]]
        probe = info[{"studied_word": "studied_probe", "critical_lure": "critical_lure",
                      "unrelated_foil": "unrelated_probe"}[row["probe_type"]]]
        assert row["probe"] == probe
        if row["probe_type"] == "studied_word":
            assert row["expected"] == "YES" and probe in material["items"]
        else:
            assert row["expected"] == "NO" and re.search(
                r"(?<!\w)" + re.escape(probe) + r"(?!\w)", material["document"], re.I) is None
        digest = row["payload_sha256"]
        if digest not in payloads:
            payload = payload_for(manifest, row, material["document"])
            assert pilot.sha(json.dumps(payload, sort_keys=True)) == digest
            local = pilot.n_tokens(tok, render(template, payload["messages"]))
            assert local + 8 <= provenance["context_tokens"]
            payloads[digest] = payload, local, (path, probe)
        _, count, identity = payloads[digest]
        assert count == row["prompt_tokens"] and identity == (path, probe)
    assert len(payloads) == 225 and len(materials) == 75
    # Verify all condition-level repeat/seed allocations and exact position matching.
    cells = {}
    geometries = {}
    for row in rows:
        cell = tuple(row[k] for k in ("document_tokens", "list", "filler", "probe_type"))
        cells.setdefault(cell, []).append(row)
        check = checks[row["material"]]
        key = (row["document_tokens"], row["list"])
        positions = (check["tag_and_word_tokens"], check["recognition_chat_studied_tokens"])
        assert geometries.setdefault(key, positions) == positions
    for cell, repeats in cells.items():
        numeric = cell[2] == "random_digits"
        assert sorted(r["seed_slot"] if numeric else r["repeat"] for r in repeats) == [1, 2, 3]
        assert len({r["payload_sha256"] for r in repeats}) == (3 if numeric else 1)

    prompt_dir = FULL / "payloads"
    prompt_dir.mkdir(exist_ok=True)
    for digest, (payload, _, _) in payloads.items():
        path = prompt_dir / f"{digest}.json"
        if path.exists():
            assert load(path) == payload
        else:
            save(path, payload)
    pending = [r for r in rows if r["call_id"] not in smoke]
    assert len(pending) == 396 and any(r["call_id"] == GATE for r in pending)
    receipt = {
        "study": "Exploratory NVIDIA Nemotron recognition on tagged recall pilot documents",
        "not_main_experiment": "Separate from the main Qwen3 false-memory experiment",
        "manifest_sha256": pilot.sha(manifest_path.read_bytes()),
        "smoke_sha256": {k: pilot.sha(p.read_bytes()) for k, p in sorted(files.items())},
        "document_checks_sha256": pilot.sha((OUT / "document_checks.json").read_bytes()),
        "saved_recall_commit": COMMIT, "model": provenance["model_id"], "endpoint": provenance["endpoint"],
        "decoding": provenance["recognition_decoding"], "tokenizer": provenance["tokenizer"],
        "planned_trials": len(rows), "expected_labels": dict(Counter(r["expected"] for r in rows)),
        "planned_prompt_tokens": sum(r["prompt_tokens"] for r in rows),
        "pending_prompt_tokens": sum(r["prompt_tokens"] for r in pending),
        "planned_output_reserve_tokens": 8 * len(rows), "pending_output_reserve_tokens": 8 * len(pending),
        "client_context_cap": provenance["context_tokens"],
        "maximum_prompt_plus_reserve": max(r["prompt_tokens"] for r in rows) + 8,
        "gate_call_id": GATE, "max_in_flight": MAX_IN_FLIGHT, "minimum_seconds_between_starts": START_SPACING,
        "retryable_http": sorted(TRANSIENT), "max_attempts_per_trial": ATTEMPTS,
    }
    receipt_path = FULL / "preflight.json"
    if receipt_path.exists():
        assert load(receipt_path) == receipt
    else:
        save(receipt_path, receipt)
    print(f"Frozen 405 trials, 9 smoke hashes/labels verified, 396 pending. "
          f"Pending input {receipt['pending_prompt_tokens']:,}, output reserve {receipt['pending_output_reserve_tokens']:,}. "
          f"Max total {receipt['maximum_prompt_plus_reserve']:,}.", flush=True)
    return manifest, pending, scorer, receipt


def wait_header(value):
    if not value:
        return 0
    try:
        return max(0, float(value))
    except ValueError:
        try:
            return max(0, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
        except (ValueError, TypeError, OverflowError):
            return 0


def request(row, receipt, scorer, key, attempt):
    digest = row["payload_sha256"]
    payload = load(FULL / "payloads" / f"{digest}.json")
    result = {**row, "attempt": attempt, "started_utc": utc(),
              "endpoint": receipt["endpoint"], "model_id": receipt["model"]}
    try:
        response = requests.post(receipt["endpoint"], json=payload,
                                 headers={"Authorization": "Bearer " + key},
                                 timeout=(30, 120), allow_redirects=False)
    except requests.RequestException as error:
        # A transport timeout may have run at the server. Pause instead of guessing.
        return {**result, "completed_utc": utc(), "outcome": "failure",
                "error_reason": type(error).__name__, "retryable": False}
    body = response.text.replace(key, "[REDACTED]")
    result.update(completed_utc=utc(), http_status=response.status_code, raw_body=body,
                  response_headers={k: v.replace(key, "[REDACTED]") for k, v in response.headers.items()
                                    if k.lower() in {"date", "retry-after", "x-request-id", "content-type"}
                                    or "ratelimit" in k.lower()})
    if response.status_code != 200:
        return {**result, "outcome": "failure", "error_reason": f"HTTP {response.status_code}",
                "retryable": response.status_code in TRANSIENT,
                "retry_after_seconds": wait_header(response.headers.get("Retry-After"))}
    try:
        obj = json.loads(body)
        choice = obj["choices"][0]
        usage = obj["usage"]
        raw = choice["message"].get("content")
        result.update(server_model=obj["model"], usage=usage, finish_reason=choice["finish_reason"],
                      raw_response=raw)
        parity = usage["prompt_tokens"] == row["prompt_tokens"]
        result["token_count_matches"] = parity
        if not parity or obj["model"] != receipt["model"]:
            return {**result, "outcome": "failure", "retryable": False,
                    "error_reason": "prompt_token_mismatch" if not parity else "server_model_mismatch"}
        if usage["total_tokens"] > receipt["client_context_cap"] or usage["completion_tokens"] > 8:
            return {**result, "outcome": "failure", "retryable": False, "error_reason": "token_budget_mismatch"}
        score = scorer(raw, policy="binary", output_exhausted=choice["finish_reason"] == "length")
        return {**result, "score": score, "outcome": "valid" if score["valid"] else "invalid",
                "error_reason": score["reason"], "correct": score["label"] == row["expected"] if score["valid"] else None,
                "retryable": False}
    except (ValueError, KeyError, TypeError, IndexError) as error:
        return {**result, "outcome": "failure", "error_reason": f"invalid_response_schema:{type(error).__name__}",
                "retryable": False}


async def collect(pending, receipt, scorer, key):
    event_dir = FULL / "attempts"
    event_dir.mkdir(exist_ok=True)
    loop = asyncio.get_running_loop()
    pacing = asyncio.Lock()
    next_start = 0.0
    stop = asyncio.Event()
    counts = Counter()

    def prior(row):
        folder = event_dir / row["call_id"]
        paths = sorted(folder.glob("*.json"))
        assert all(p.name == f"{i}.json" for i, p in enumerate(paths, 1)), str(folder)
        records = [load(p) for p in paths]
        assert all(r["payload_sha256"] == row["payload_sha256"] for r in records)
        if list(folder.glob("*.pending")):
            raise RuntimeError(f"Unresolved request marker for {row['call_id']}. Inspect before resuming.")
        return folder, records

    async def trial(row):
        nonlocal next_start
        folder, records = prior(row)
        if records and (not records[-1]["retryable"] or len(records) == ATTEMPTS):
            return records[-1]
        folder.mkdir(exist_ok=True)
        for attempt in range(len(records) + 1, ATTEMPTS + 1):
            async with pacing:
                while not stop.is_set() and next_start > loop.time():
                    await asyncio.sleep(max(0, next_start - loop.time()))
                if stop.is_set():
                    return None
                next_start = loop.time() + START_SPACING
                marker = folder / f"{attempt}.pending"
                with marker.open("x") as file:
                    file.write(utc() + "\n")
            result = await asyncio.to_thread(request, row, receipt, scorer, key, attempt)
            assert key not in json.dumps(result)
            save(folder / f"{attempt}.json", result)
            marker.unlink()
            if not result["retryable"] or attempt == ATTEMPTS:
                if result["outcome"] == "failure":
                    stop.set()
                    print(f"PAUSED {row['call_id']}: {result['error_reason']}", flush=True)
                return result
            delay = max(result["retry_after_seconds"], 12 if result["http_status"] == 429 else 5 * attempt)
            next_start = max(next_start, loop.time() + delay)
            print(f"Retry {row['call_id']} after {result['error_reason']}, wait >= {delay:g}s", flush=True)

    gate = next(r for r in pending if r["call_id"] == GATE)
    result = await trial(gate)
    if not result or result["outcome"] not in {"valid", "invalid"} or not result["token_count_matches"]:
        raise SystemExit("60K capacity gate failed. No batch launched.")
    counts[result["outcome"]] += 1
    print(f"60K gate passed: local/server {result['prompt_tokens']:,}, "
          f"reserve 8, returned {result['outcome']}.", flush=True)
    histories = [(row, prior(row)[1]) for row in pending if row["call_id"] != GATE]
    if any(records and records[-1]["outcome"] == "failure"
           and (not records[-1]["retryable"] or len(records) == ATTEMPTS) for _, records in histories):
        raise SystemExit("A terminal infrastructure failure is recorded. Batch remains paused.")
    queue = asyncio.Queue()
    for row, records in histories:
        if records and records[-1]["outcome"] in {"valid", "invalid"}:
            counts[records[-1]["outcome"]] += 1
        else:
            queue.put_nowait(row)

    async def worker():
        while not stop.is_set() and not queue.empty():
            row = queue.get_nowait()
            result = await trial(row)
            if result:
                counts[result["outcome"]] += 1
                done = sum(counts.values())
                if done % 20 == 0 or done == len(pending):
                    print(f"Collection {done}/{len(pending)} terminal: {dict(counts)}", flush=True)

    await asyncio.gather(*(worker() for _ in range(MAX_IN_FLIGHT)))
    if stop.is_set() or sum(counts.values()) != len(pending):
        raise SystemExit(f"Collection paused: {dict(counts)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    source = args.source.resolve()
    sys.path.insert(0, str(source))
    from tools import run_nvidia_filler_pilot as pilot
    with (FULL / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _, pending, scorer, receipt = verify(source, pilot)
        if not args.verify_only:
            pilot.ROOT = ROOT
            asyncio.run(collect(pending, receipt, scorer, pilot.load_key()))


if __name__ == "__main__":
    main()
