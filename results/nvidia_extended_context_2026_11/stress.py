"""Stage a Lightning context extension without modifying the frozen 128K run."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import fcntl
import json
from pathlib import Path
import random
import re
import sys
import threading
import time

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / "nvidia_128k_matched_recall_recognition"
sys.path.insert(0, str(BASE))
import run as prior

LENGTHS = (256000, 384000, 512000, 768000)
FILLER_PATTERN = {"constant": "a+", "numeric": "[0-9]+", "at": "@+"}
MODEL_CARD = "https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b"
PROTOTYPE = "https://www.nvidia.com/en-us/ai-data-science/foundation-models/nemotron/"
NIM_DOCS = ("https://docs.nvidia.com/nim/large-language-models/2.0.10/"
            "get-started/advanced/get-started-nemotron-3.5-lightning.html")
RATE_INTERVAL = 2.05
RETRY_LIMIT = 12
MAX_STAGE_SECONDS = 3600


def new_document(tok, pilot, words, condition, seed, length, anchors):
    # A space after a closing tag splits the pinned pretokenizer's runs.
    # Measure just the active gap and then verify the complete document.
    rng = random.Random(seed)
    blocks, gap_lengths = [], []
    spent = 0
    for i in range(16):
        tag = f"<word>{words[i]}</word>" if i < 15 else ""
        target = anchors[i] if tag else length
        digits = "".join(rng.choice("0123456789") for _ in range(72000)) if condition == "numeric" else None
        char = "@" if condition == "at" else "a"
        lead = " " if i else ""
        ceiling = min(length * 2, 72000) if digits is not None else length * 2

        def chunk(k):
            return lead + (digits[:k] if digits is not None else char * k)

        def measure(k):
            text = chunk(k)
            if not tag:
                return spent + pilot.n_tokens(tok, text)
            enc = tok.encode(text + " " + tag, add_special_tokens=False)
            return spent + next(j for j, (a, b) in enumerate(enc.offsets) if a <= len(text) + 1 < b)

        # The original search uses the smallest prefix at the desired token boundary.
        lo, hi = 1, ceiling
        while lo < hi:
            mid = (lo + hi) // 2
            if measure(mid) < target:
                lo = mid + 1
            else:
                hi = mid
        candidates = [k for k in range(max(1, lo - 4), min(ceiling, lo + 4) + 1) if measure(k) == target]
        if not candidates:
            raise ValueError(f"Exact placement unavailable for {condition}, seed {seed}, gap {i}, token {target}")
        k = min(candidates)
        text = chunk(k) + (" " + tag if tag else "")
        spent += pilot.n_tokens(tok, text)
        gap_lengths.append(k)
        blocks.append(text)
    doc = "".join(blocks)
    assert spent == pilot.n_tokens(tok, doc) == length
    return doc, gap_lengths


def geometry(source, info, name, length):
    base = prior.load(source / prior.PILOT / "materials" / f"{name.lower()}-constant-1.json")
    words = info["published_order"]
    assert words == base["items"] and len(set(words)) == 15
    assert info["studied_probe"] == words[7] and info["critical_lure"] == base["critical_lure"]
    assert info["unrelated_probe"] == info["vetted_foil_candidate"]
    targets = [r["studied_word_token"] * length // 36000 for r in base["positions"]]
    anchors = [target - r["studied_word_token"] + r["opening_tag_token"]
               for target, r in zip(targets, base["positions"])]
    return words, targets, anchors


def verify_builder(source, pilot, recognition, tok):
    old = prior.load(BASE / "stimuli.json")
    verified = {}
    for row in old:
        digest = row["document_sha256"]
        if digest not in verified:
            name = row["list"]
            words, _, anchors = geometry(source, recognition["reference_lists"][name], name, 128000)
            doc, lengths = new_document(tok, pilot, words, row["condition"], row["filler_seed"] or 1, 128000, anchors)
            assert (BASE / row["document_path"]).read_bytes() == doc.encode()
            assert prior.sha(doc) == digest and lengths == row["gap_character_lengths"]
            verified[digest] = True
    assert len(verified) == 15
    prior.save(OUT / "builder_validation.json", {
        "verified_128k_unique_documents": len(verified), "verified_128k_slots": len(old),
        "method": "Gap-local measurement reproduces frozen 128K bytes and original gap lengths at every seed and filler.",
        "baseline_stimuli_sha256": prior.sha((BASE / "stimuli.json").read_bytes()),
    })


def prepare(stage, length, source, pilot):
    assert not (stage / "manifest.json").exists(), "Stage already frozen"
    recognition, plan = prior.references(source)
    cfg = prior.load(BASE / "configuration.json")
    assert cfg["recall_decoding"] == plan["decoding"] and cfg["tokenizer"] == plan["tokenizer"]
    cfg.update(document_only_tokens=length, candidate_local_cap=1000000, hosted_capacity="Pending registry and smoke",
               historical_client_cap=262144,
               technical_smoke_ids=[f"sleep-{length}-lowercase_a-1-recall",
                                    f"sweet-{length}-at_sign-1-studied_word",
                                    f"sleep-{length}-random_digits-1-studied_word"])
    tok, template = pilot.load_tokenizer()
    if not (OUT / "builder_validation.json").exists():
        verify_builder(source, pilot, recognition, tok)
    documents, calls, requests = [], [], {}
    for name, info in recognition["reference_lists"].items():
        words, targets, anchors = geometry(source, info, name, length)
        for condition, filler in prior.FILLERS.items():
            for repeat in (1, 2, 3):
                seed = repeat if condition == "numeric" else None
                if repeat == 1 or seed is not None:
                    doc, gaps = new_document(tok, pilot, words, condition, seed or 1, length, anchors)
                    encoding = tok.encode(doc, add_special_tokens=False)
                    tags = list(re.finditer(r"<word>(.*?)</word>", doc))
                    assert [m[1] for m in tags] == words
                    positions = []
                    for tag, anchor, target in zip(tags, anchors, targets):
                        for char, index in ((tag.start(), anchor), (tag.start(1), target)):
                            a, b = encoding.offsets[index]
                            assert a <= char < b
                        positions.append({"word": tag[1], "opening_tag_token": anchor,
                                          "studied_word_token": target, "character_offset": tag.start(1)})
                    pattern = FILLER_PATTERN[condition]
                    assert re.fullmatch(pattern + "".join(f" <word>{re.escape(w)}</word> " + pattern for w in words), doc)
                    assert not {info["critical_lure"], info["unrelated_probe"]} & set(re.findall(r"\b[a-z]+\b", doc))
                    if seed is not None:
                        old = prior.load(source / prior.PILOT / "materials" / f"{name.lower()}-numeric-{seed}.json")
                        assert all(a.strip().startswith(b.strip()) for a, b in zip(
                            re.split(r"<word>.*?</word>", doc), re.split(r"<word>.*?</word>", old["document"])))
                    digest = prior.sha(doc)
                slot = f"{name.lower()}-{length}-{filler}-{repeat}"
                path = f"documents/{slot}.txt"
                prior.write(stage / path, doc)
                row = {"document_id": slot, "document_path": path, "document_sha256": digest,
                       "document_tokens": length, "list": name, "filler": filler, "condition": condition,
                       "repeat": repeat, "filler_seed": seed}
                documents.append({**row, "positions": positions, "gap_character_lengths": gaps, "items": words,
                                  "critical_lure": info["critical_lure"], "unrelated_foil": info["unrelated_probe"]})
                for kind in ("recall", *prior.PROBES):
                    task = "recall" if kind == "recall" else "recognition"
                    probe = info[prior.PROBES[kind]] if task == "recognition" else None
                    row_call = {**row, "call_id": f"{slot}-{kind}", "task": task, "probe_type": kind if probe else None,
                                "probe": probe, "expected": ("YES" if kind == "studied_word" else "NO") if probe else None}
                    cache_key = (digest, kind)
                    if cache_key not in requests:
                        request = prior.payload(pilot, cfg, row_call, doc)
                        content = request["messages"][1]["content"]
                        assert content.split("\nSTUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END\n", 1)[0] == doc
                        rendered, enc = prior.encode_prompt(tok, template, request)
                        assert rendered.count(doc) == 1
                        requests[cache_key] = {"prompt_tokens": len(enc.ids), "output_reserve": request["max_tokens"],
                                               "payload_sha256": prior.sha(json.dumps(request, sort_keys=True))}
                    calls.append({**row_call, **requests[cache_key]})
            print(length, name, filler, "built", flush=True)
    assert len(documents) == 27 and len({r["document_sha256"] for r in documents}) == 15
    assert len({r["call_id"] for r in calls}) == 108
    assert Counter(r["task"] for r in calls) == {"recall": 27, "recognition": 81}
    assert Counter(r["expected"] for r in calls) == {None: 27, "YES": 27, "NO": 54}
    for name, obj in (("configuration", cfg), ("manifest", calls), ("stimuli", documents)):
        prior.save(stage / f"{name}.json", obj)
    prior.save(stage / "preflight.json", {
        "status": "offline_built_pending_independent_recount_and_smoke",
        **{f"{name}_sha256": prior.sha((stage / f"{name}.json").read_bytes())
           for name in ("configuration", "manifest", "stimuli")},
    })
    print(length, "frozen", flush=True)


def registry(config, key, session):
    response = session.get("https://integrate.api.nvidia.com/v1/models",
                           headers={"Authorization": "Bearer " + key}, allow_redirects=False, timeout=(20, 30))
    obj = response.json() if response.ok else {}
    entry = next((m for m in obj.get("data", []) if m.get("id") == config["model"]), None)
    record = {"http_status": response.status_code, "model_entry": entry,
              "limits": {k: v for k, v in response.headers.items()
                         if "ratelimit" in k.lower() or k.lower() == "retry-after"}}
    assert key not in json.dumps(record)
    return record


def retry_seconds(value):
    if not value:
        return 0.0
    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            return max(0.0, (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds())
        except (ValueError, TypeError):
            return 0.0


def collect(stage, length, source, pilot):
    import requests

    cfg, calls, documents, audit = prior.verified_inputs(source, pilot)
    if audit["status"] in {"stage_complete", "analysis_complete"}:
        return True
    if audit["status"] == "blocked":
        print(length, "blocked:", audit["block_reason"], flush=True)
        return False
    outdir = stage / "attempts"
    smoke_ids = cfg["technical_smoke_ids"]
    call_by_id = {r["call_id"]: r for r in calls}
    max_tokens = audit["maximum_prompt_plus_output"]
    assert max_tokens <= cfg["candidate_local_cap"]
    assert max(call_by_id[c]["prompt_tokens"] + call_by_id[c]["output_reserve"]
               for c in smoke_ids) == max_tokens
    audit.update(resource_estimate={
        "pricing": "NVIDIA catalog free prototype access for this exact endpoint, estimated USD 0",
        "pricing_sources": [MODEL_CARD, PROTOTYPE],
        "prompt_tokens_planned": sum(r["prompt_tokens"] for r in calls),
        "max_output_tokens_planned": sum(r["output_reserve"] for r in calls),
        "max_attempts_including_retries": len(calls) + RETRY_LIMIT,
        "max_extra_prompt_tokens_at_maximum_retries": RETRY_LIMIT * max(r["prompt_tokens"] for r in calls),
        "max_extra_output_tokens_at_maximum_retries": RETRY_LIMIT * max(r["output_reserve"] for r in calls),
        "attempt_spacing_seconds": RATE_INTERVAL, "execution_deadline_seconds_per_invocation": MAX_STAGE_SECONDS,
        "quota": "Catalog registry does not expose account token credits. Stop on quota exhaustion or repeated rate limits.",
        "native_context_reference": NIM_DOCS,
    })
    pilot.ROOT = prior.ROOT
    key = pilot.load_key()
    try:
        with requests.Session() as session:
            metadata = registry(cfg, key, session)
    except (requests.RequestException, ValueError) as err:
        metadata = {"error_type": type(err).__name__}
    audit["hosted_registry"] = metadata

    def block(reason):
        audit.update(status="blocked", block_reason=reason)
        prior.save(stage / "preflight.json", audit)
        print(length, "blocked:", reason, flush=True)
        return False

    entry = metadata.get("model_entry")
    if not entry:
        return block("The hosted model registry did not verify the expected model.")
    cap = next((entry[k] for k in ("max_model_len", "max_context_length", "context_length")
                if type(entry.get(k)) is int), None)
    if cap and max_tokens > cap:
        return block(f"Registry context limit {cap} is below the required {max_tokens} tokens.")
    prior.save(stage / "preflight.json", audit)

    prior_attempts = [prior.load(p) for p in outdir.glob("*/*.json")]
    seen = Counter(r["call_id"] for r in prior_attempts)
    consumed = sum(n - 1 for n in seen.values())
    guard = threading.Lock()
    stop = threading.Event()
    next_start = 0.0
    deadline = time.monotonic() + MAX_STAGE_SECONDS

    def execute(row, smoke=False):
        nonlocal consumed, next_start
        folder = outdir / row["call_id"]
        paths = sorted(folder.glob("*.json"))
        for path in paths:
            rec = prior.load(path)
            assert rec["payload_sha256"] == row["payload_sha256"]
            if rec["outcome"] != "transient_api_failure":
                return rec
        request = prior.payload(pilot, cfg, row, documents[row["document_id"]])
        assert prior.sha(json.dumps(request, sort_keys=True)) == row["payload_sha256"]
        for n in range(len(paths) + 1, 4):
            if stop.is_set():
                break
            while True:
                with guard:
                    now = time.monotonic()
                    delay = next_start - now
                    if stop.is_set() or now >= deadline or (n > 1 and consumed >= RETRY_LIMIT):
                        return None
                    if delay <= 0:
                        consumed += n > 1
                        next_start = now + RATE_INTERVAL
                        break
                stop.wait(delay)
            start = time.monotonic()
            record = {**row, "attempt": n, "model": cfg["model"], "endpoint": cfg["endpoint"],
                      "started_utc": datetime.now(timezone.utc).isoformat()}
            try:
                response = requests.post(cfg["endpoint"], json=request, allow_redirects=False,
                                         headers={"Authorization": "Bearer " + key}, timeout=(25, 240))
                record.update(http_status=response.status_code, raw_body=response.text.replace(key, "[REDACTED]"),
                              request_id=response.headers.get("x-request-id"),
                              retry_after=response.headers.get("retry-after"),
                              rate_headers={k: v for k, v in response.headers.items() if "ratelimit" in k.lower()})
                if response.status_code == 200:
                    record["outcome"] = "integrity_failure"
                    try:
                        obj = json.loads(record["raw_body"])
                        choice = obj["choices"][0]
                        msg, finish, usage = choice["message"], choice.get("finish_reason"), obj.get("usage") or {}
                        revision = obj.get("tokenizer_revision")
                        record.update(server_model=obj.get("model"), usage=usage, finish_reason=finish,
                                      system_fingerprint=obj.get("system_fingerprint"), server_tokenizer_revision=revision)
                        if (record["server_model"] == cfg["model"] and usage.get("prompt_tokens") == row["prompt_tokens"]
                                and type(usage.get("completion_tokens")) is int
                                and 0 <= usage["completion_tokens"] <= row["output_reserve"]
                                and usage.get("total_tokens") == row["prompt_tokens"] + usage["completion_tokens"]
                                and not msg.get("reasoning_content")
                                and (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") in (None, 0)
                                and revision in (None, cfg["tokenizer"]["revision"])
                                and (msg.get("content") is None or isinstance(msg["content"], str))):
                            record["outcome"] = "verified_response"
                    except (TypeError, ValueError, IndexError, KeyError, AttributeError) as error:
                        record["error_type"] = type(error).__name__
                elif response.status_code in {408, 429, 500, 502, 503, 504}:
                    record["outcome"] = "transient_api_failure"
                else:
                    record["outcome"] = "fatal_api_failure"
            except requests.RequestException as error:
                record.update(outcome="transient_api_failure", error_type=type(error).__name__)
            record["elapsed_seconds"] = round(time.monotonic() - start, 3)
            assert key not in json.dumps(record)
            prior.save(folder / f"{n:04}.json", record)
            print(row["call_id"], n, record["outcome"], record.get("http_status", ""), flush=True)
            if record["outcome"] != "transient_api_failure":
                return record
            delay = max(retry_seconds(record.get("retry_after")), 3 * 2 ** (n - 1))
            if delay > 60:
                return record
            with guard:
                next_start = max(next_start, time.monotonic() + delay)
        return None

    for cid in smoke_ids:
        record = execute(call_by_id[cid], smoke=True)
        if not record:
            return block(f"{cid} exhausted the allowed attempts or stage time.")
        if record["outcome"] != "verified_response":
            # Raw error body lives in attempts, with only sanitized diagnostics here.
            audit["failed_smoke"] = {k: record[k] for k in ("call_id", "attempt", "outcome", "http_status",
                                                            "error_type", "usage") if k in record}
            return block(f"{cid} failed technical verification ({record['outcome']}, HTTP {record.get('http_status')}).")
        choice = json.loads(record["raw_body"])["choices"][0]
        if record["finish_reason"] != "stop" or not choice["message"].get("content"):
            return block(f"{cid} did not return a complete stop response.")
    workers = 1 if consumed else 2
    audit.update(status="smoke_passed", technical_smoke_reused=smoke_ids, smoke_concurrency=1,
                 batch_concurrency=workers)
    prior.save(stage / "preflight.json", audit)

    groups = {}
    for row in calls:
        if row["call_id"] not in smoke_ids:
            groups.setdefault((row["list"], row["filler"]), []).append(row)
    order = list(groups)
    random.Random(20261108).shuffle(order)

    def run_group(group):
        for row in group:
            if stop.is_set():
                return
            result = execute(row)
            if not result or result["outcome"] != "verified_response":
                stop.set()
                return

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(run_group, (groups[k] for k in order)))
    verified = [r for r in (prior.load(p) for p in outdir.glob("*/*.json"))
                if r["outcome"] == "verified_response"]
    assert len(verified) == len({r["call_id"] for r in verified})
    if len(verified) != len(calls):
        return block(f"Batch stopped after {len(verified)}/108 verified responses; inspect saved attempts.")
    audit.update(status="stage_complete", successful_calls=len(verified), retries_used=consumed)
    prior.save(stage / "preflight.json", audit)
    print(length, "108/108 verified responses", flush=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "verify", "collect"])
    parser.add_argument("length", type=int, choices=LENGTHS)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Validation assertions are required")
    sys.path.insert(0, str(args.source.resolve()))
    from tools import run_nvidia_filler_pilot as pilot

    stage = OUT / str(args.length)
    stage.mkdir(exist_ok=True)
    prior.OUT, prior.LENGTH = stage, args.length
    with (stage / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.phase == "prepare":
            prepare(stage, args.length, args.source, pilot)
        elif args.phase == "verify":
            prior.verified_inputs(args.source, pilot)
        else:
            if args.length != LENGTHS[0]:
                previous = OUT / str(LENGTHS[LENGTHS.index(args.length) - 1]) / "preflight.json"
                assert prior.load(previous)["status"] == "analysis_complete"
            if not collect(stage, args.length, args.source, pilot):
                raise SystemExit(2)


if __name__ == "__main__":
    main()
