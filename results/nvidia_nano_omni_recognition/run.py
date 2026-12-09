"""Freeze byte-matched Nano Omni trials and run the smoke gate before the batch."""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

OUT = Path(__file__).resolve().parent
LIGHT = OUT.parent / "nvidia_tagged_recognition"
ROOT = OUT.parents[1]
MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
LIGHT_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
ENDPOINT = "https://integrate.api.nvidia.com/v1/chat/completions"
CAP = 262144
sys.path.insert(0, str(LIGHT))
import run_remaining as runner  # noqa: E402

# The shared request/attempt code uses only this study's directory.
runner.FULL = OUT


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def payload_hash(payload):
    return sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def prepare():
    manifest_path = LIGHT / "manifest.json"
    preflight = read(LIGHT / "full/preflight.json")
    assert digest(manifest_path) == preflight["manifest_sha256"]
    source = read(manifest_path)
    settings = preflight["decoding"]
    assert preflight["model"] == LIGHT_MODEL and preflight["endpoint"] == ENDPOINT
    assert settings == source["recall_sweep_provenance"]["recognition_decoding"]
    assert settings == {"temperature": 0.0, "top_p": 1.0, "seed": 20261103, "max_tokens": 8,
                        "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
    for identifier, value in preflight["smoke_sha256"].items():
        assert digest(LIGHT / "raw" / f"{identifier}.json") == value
    tokenizer_dir = OUT / "tokenizer"
    provenance = read(tokenizer_dir / "source.json")
    for name, value in provenance["files"].items():
        assert digest(tokenizer_dir / name) == value
    config = read(tokenizer_dir / "tokenizer_config.json")
    assert config["model_max_length"] == CAP
    tok = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (tokenizer_dir / "chat_template.jinja").read_text())
    (OUT / "payloads").mkdir(exist_ok=True)
    documents, payloads, rows = {}, {}, []
    for row in source["calls"]:
        original_hash = row["payload_sha256"]
        if original_hash not in payloads:
            original = read(LIGHT / "full/payloads" / f"{original_hash}.json")
            assert payload_hash(original) == original_hash
            assert original["model"] == LIGHT_MODEL
            assert {k: v for k, v in original.items() if k not in ("model", "messages")} == settings
            payload = {**original, "model": MODEL}
            user = original["messages"][1]["content"]
            document = user.split("\nSTUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END\n", 1)[0]
            doc_hash = sha256(document.encode()).hexdigest()
            assert doc_hash == row["document_sha256"]
            if doc_hash not in documents:
                documents[doc_hash] = len(tok.encode(document, add_special_tokens=False).ids)
            tags = re.findall(r"<word>(.*?)</word>", document)
            assert tags == source["reference_lists"][row["list"]]["published_order"]
            present = row["probe"] in tags
            assert (row["expected"] == "YES") == present
            if not present:
                assert row["probe"].casefold() not in document.casefold()
            rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                                       enable_thinking=False, bos_token=config["bos_token"], eos_token=config["eos_token"])
            local = len(tok.encode(rendered, add_special_tokens=False).ids)
            assert local + settings["max_tokens"] <= CAP
            nano_hash = payload_hash(payload)
            target = OUT / "payloads" / f"{nano_hash}.json"
            if target.exists():
                assert read(target) == payload
            else:
                runner.save(target, payload)
            payloads[original_hash] = nano_hash, local, doc_hash
        nano_hash, local, doc_hash = payloads[original_hash]
        assert doc_hash == row["document_sha256"]
        rows.append({**row, "lightning_payload_sha256": original_hash,
                     "lightning_prompt_tokens": row["prompt_tokens"],
                     "nano_document_tokens": documents[doc_hash], "prompt_tokens": local,
                     "payload_sha256": nano_hash, "status": "frozen_unattempted"})
    assert len(rows) == len({r["call_id"] for r in rows}) == 405
    assert len(documents) == 75 and len(payloads) == 225
    assert Counter(r["expected"] for r in rows) == {"YES": 135, "NO": 270}
    assert sum(r["planned_smoke"] for r in rows) == 9
    manifest = {
        "study": "Exploratory NVIDIA Nano Omni recognition replication",
        "source_commit": source["recall_sweep_provenance"]["commit"],
        "lightning_manifest_sha256": digest(manifest_path),
        "lightning_preflight_sha256": digest(LIGHT / "full/preflight.json"),
        "lightning_summary_sha256": digest(LIGHT / "full/summary.json"),
        "model": MODEL, "calls": rows,
    }
    for name, data in (
        ("manifest.json", manifest),
        ("configuration.json", {
            "model": MODEL, "endpoint": ENDPOINT, "decoding": settings,
            "local_reference_tokenizer": provenance, "client_context_cap": CAP,
            "hosted_catalog_context": "262K",
            "hosted_model_revision": "Unspecified by NVIDIA catalog. Inspect response metadata.",
            "planned_calls": 405, "max_in_flight": runner.MAX_IN_FLIGHT,
            "minimum_seconds_between_starts": runner.START_SPACING,
            "retryable_http": sorted(runner.TRANSIENT), "max_attempts_per_trial": runner.ATTEMPTS,
            "gate_call_id": runner.GATE, "planned_nano_prompt_tokens": sum(r["prompt_tokens"] for r in rows),
            "max_nano_prompt_with_reserve": max(r["prompt_tokens"] + settings["max_tokens"] for r in rows),
            "catalog": "https://build.nvidia.com/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
            "reasoning_docs": "https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-nano-omni-30b-a3b-reasoning",
        }),
    ):
        path = OUT / name
        if path.exists():
            assert read(path) == data
        else:
            runner.save(path, data)
    print("Frozen 405 trials, 225 distinct prompts, 75 byte-identical documents.",
          "Maximum Nano prompt plus reserve", max(r["prompt_tokens"] + 8 for r in rows), flush=True)


def credential():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("NVIDIA_API_KEY="):
            return line.partition("=")[2].strip().strip("'\"")
    raise RuntimeError("NVIDIA_API_KEY not found")


def matched_request(original):
    def send(row, receipt, scorer, key, attempt):
        # Revalidate the exact payload immediately before issuing the request.
        payload = read(OUT / "payloads" / f"{row['payload_sha256']}.json")
        baseline = read(LIGHT / "full/payloads" / f"{row['lightning_payload_sha256']}.json")
        assert payload_hash(payload) == row["payload_sha256"]
        assert payload == {**baseline, "model": MODEL}
        record = original(row, receipt, scorer, key, attempt)
        if record.get("http_status") == 200 and "usage" in record:
            body = json.loads(record["raw_body"])
            message = body["choices"][0]["message"]
            reasoning = message.get("reasoning_content") or message.get("reasoning")
            detail = record["usage"].get("completion_tokens_details") or {}
            record["reasoning_tokens"] = detail.get("reasoning_tokens")
            record["system_fingerprint"] = body.get("system_fingerprint")
            record["model_revision"] = body.get("model_revision") or body.get("model_version")
            record["reasoning_visible"] = bool(reasoning)
            if reasoning or record["reasoning_tokens"] not in (None, 0):
                record.update(outcome="invalid", correct=None, error_reason="reasoning_not_disabled")
        return record
    return send


async def smoke(rows, receipt, scorer, key):
    pacing = asyncio.Lock()
    loop = asyncio.get_running_loop()
    next_start = 0.0

    async def trial(row):
        nonlocal next_start
        folder = OUT / "attempts" / row["call_id"]
        folder.mkdir(parents=True, exist_ok=True)
        assert not list(folder.glob("*.pending")), f"Unresolved request marker: {row['call_id']}"
        for n in range(1, runner.ATTEMPTS + 1):
            result_path = folder / f"{n}.json"
            if result_path.exists():
                record = read(result_path)
                assert record["payload_sha256"] == row["payload_sha256"]
            else:
                async with pacing:
                    while next_start > loop.time():
                        await asyncio.sleep(next_start - loop.time())
                    next_start = loop.time() + runner.START_SPACING
                    marker = folder / f"{n}.pending"
                    with marker.open("x") as file:
                        file.write(runner.utc() + "\n")
                record = await asyncio.to_thread(runner.request, row, receipt, scorer, key, n)
                assert key not in json.dumps(record)
                runner.save(result_path, record)
                marker.unlink()
            if not record["retryable"] or n == runner.ATTEMPTS:
                print(row["call_id"], record.get("http_status"), record["outcome"],
                      record.get("error_reason"), record.get("usage", {}).get("prompt_tokens"), flush=True)
                return record
            next_start = max(next_start, loop.time() + max(record["retry_after_seconds"], 12))
        raise AssertionError("No terminal smoke record")

    queue = asyncio.Queue()
    for row in rows:
        queue.put_nowait(row)

    async def worker():
        results = []
        while not queue.empty():
            results.append(await trial(queue.get_nowait()))
        return results

    return [record for group in await asyncio.gather(*(worker() for _ in range(3))) for record in group]


async def collect(manifest, receipt, key, excluded=()):
    assert receipt["model"] == MODEL and receipt["endpoint"] == ENDPOINT
    scorer_path = runner.SCORER
    baseline = read(LIGHT / "manifest.json")
    assert digest(scorer_path) == baseline["recognition_reference"]["scorer_sha256"]
    scorer = runpy.run_path(str(scorer_path))["recognition"]
    runner.request = matched_request(runner.request)
    rows = manifest["calls"]
    smoke_records = await smoke([r for r in rows if r["planned_smoke"]], receipt, scorer, key)
    ok = all(r["outcome"] == "valid" and r["token_count_matches"] and not r["reasoning_visible"]
             for r in smoke_records)
    runner.save(OUT / "smoke_status.json", {"passed": ok,
                "outcomes": dict(Counter(r["outcome"] for r in smoke_records)),
                "call_ids": [r["call_id"] for r in smoke_records]})
    if not ok:
        print("BLOCKED: technical smoke gate failed; no batch launched.", flush=True)
        return
    print("Nine-call smoke passed. Running exact 60K capacity gate.", flush=True)
    gate = next(r for r in rows if r["call_id"] == runner.GATE)
    result, = await smoke([gate], receipt, scorer, key)
    gate_ok = result["outcome"] == "valid" and result["token_count_matches"] and not result["reasoning_visible"]
    runner.save(OUT / "capacity_status.json", {"passed": gate_ok, "call_id": gate["call_id"],
                "outcome": result["outcome"], "reason": result.get("error_reason")})
    if not gate_ok:
        print("BLOCKED: 60K capacity or response-format check failed; no batch launched.", flush=True)
        return
    await runner.collect([r for r in rows if not r["planned_smoke"] and r["call_id"] not in excluded],
                         receipt, scorer, key)


def resume_operations(manifest):
    """Keep ambiguous timeout attempts as failures and finish untouched trial IDs."""
    pending_markers = list((OUT / "attempts").glob("*/*.pending"))
    assert not pending_markers, "Unresolved in-flight marker. Inspect before resuming."
    excluded = []
    for row in manifest["calls"]:
        folder = OUT / "attempts" / row["call_id"]
        paths = sorted(folder.glob("*.json"))
        if not paths:
            continue
        last = read(paths[-1])
        if (last["outcome"] == "failure" and not last["retryable"]
                and last["error_reason"] == "ReadTimeout"):
            assert not row["planned_smoke"] and row["call_id"] != runner.GATE
            excluded.append({"call_id": row["call_id"], "attempt_file": str(paths[-1].relative_to(OUT)),
                             "sha256": digest(paths[-1]), "reason": "No response or server completion ID after read timeout"})
    assert excluded, "No ambiguous timeout to preserve."
    runner.MAX_IN_FLIGHT = 2
    runner.START_SPACING = 3.05
    index = len(list(OUT.glob("operational_resume_*.json"))) + 1
    runner.save(OUT / f"operational_resume_{index}.json", {
        "utc": runner.utc(), "reason": "Resume untouched trials after ambiguous timeout and observed rate limits",
        "new_max_in_flight": runner.MAX_IN_FLIGHT, "new_minimum_seconds_between_starts": runner.START_SPACING,
        "excluded_from_resubmission": excluded, "manifest_sha256": digest(OUT / "manifest.json"),
    })
    return {row["call_id"] for row in excluded}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "run", "resume-after-timeout"))
    phase = parser.parse_args().phase
    with (OUT / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if phase == "prepare":
            prepare()
        else:
            manifest = read(OUT / "manifest.json")
            excluded = resume_operations(manifest) if phase == "resume-after-timeout" else ()
            asyncio.run(collect(manifest, read(OUT / "configuration.json"), credential(), excluded))


if __name__ == "__main__":
    main()
