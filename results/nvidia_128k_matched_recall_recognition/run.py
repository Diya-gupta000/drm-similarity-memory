"""Prepare the 128,000-token extension from the pinned Lightning archive."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import re
import random
import runpy
import subprocess
import sys
import threading
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
HIST = ROOT / "results/nvidia_tagged_recognition"
COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
SWEEP = "output/nvidia_length_sweep_2026-11-08"
PILOT = "output/nvidia_filler_pilot_2026-11-07"
LENGTH = 128000
FILLERS = {"constant": "lowercase_a", "numeric": "random_digits", "at": "at_sign"}
PROBES = {"studied_word": "studied_probe", "critical_lure": "critical_lure",
          "unrelated_foil": "unrelated_probe"}
SMOKE_IDS = [
    "sleep-128000-lowercase_a-1-recall",
    "sweet-128000-at_sign-1-studied_word",
    "sleep-128000-random_digits-1-studied_word",
]


def load(path):
    return json.loads(path.read_text())


def sha(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_bytes(content.encode())
    temp.replace(path)


def save(path, data):
    write(path, json.dumps(data, indent=2) + "\n")


def references(source):
    original = load(HIST / "manifest.json")
    provenance = original["recall_sweep_provenance"]
    plan = load(source / SWEEP / "plan.json")
    assert provenance["commit"] == COMMIT
    assert sha((source / SWEEP / "plan.json").read_bytes()) == provenance["manifest_sha256"]
    assert sha((source / SWEEP / "validation.json").read_bytes()) == provenance["validation_sha256"]
    assert plan["decoding"] == provenance["recall_decoding"]
    assert {**plan["decoding"], "max_tokens": 8} == provenance["recognition_decoding"]
    assert plan["model"] == provenance["model_id"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert plan["endpoint"] == provenance["endpoint"] == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert plan["tokenizer"] == provenance["tokenizer"]
    validation = load(source / SWEEP / "validation.json")
    for file, digest in {**plan["source_files_sha256"], **validation["code_sha256"]}.items():
        assert sha((source / file).read_bytes()) == digest, file
    for file, digest in plan["tokenizer"]["files"].items():
        assert sha((source / PILOT / "tokenizer" / file).read_bytes()) == digest, file
    protocol = original["recognition_reference"]
    assert sha((ROOT / protocol["scorer"]).read_bytes()) == protocol["scorer_sha256"]
    for file in ("tools/run_ollama_recall_block_filler.py", "tools/qwen_smoke_test.py",
                 "data/v1.0/appendix_a.csv"):
        assert (source / file).read_bytes() == subprocess.check_output(
            ["git", "show", f"{COMMIT}:{file}"], cwd=ROOT), file
    return original, plan


def payload(pilot, configuration, row, document):
    if row["task"] == "recall":
        return pilot.make_payload(document)
    protocol = configuration["recognition_prompt"]
    return {
        **configuration["recognition_decoding"], "model": configuration["model"],
        "messages": [
            {"role": "system", "content": protocol["system"]},
            {"role": "user", "content": protocol["user"].format(document=document, probe=row["probe"])},
        ],
    }


def encode_prompt(tok, template, request):
    rendered = template.render(messages=request["messages"], add_generation_prompt=True,
                               enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
    return rendered, tok.encode(rendered, add_special_tokens=False)


def prepare(source, pilot):
    assert not (OUT / "manifest.json").exists(), "Use verify after freezing"
    original, plan = references(source)
    config = {
        "reference_commit": COMMIT, "model": plan["model"], "endpoint": plan["endpoint"],
        "tokenizer": plan["tokenizer"], "recall_decoding": plan["decoding"],
        "recognition_decoding": original["recall_sweep_provenance"]["recognition_decoding"],
        "recognition_prompt": original["recognition_reference"],
        "historical_client_cap": plan["client_context_cap"], "candidate_local_cap": 262144,
        "hosted_capacity": "Requires live verification at exact prompt lengths",
        "published_model_card": "https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard",
        "position_rule": plan["position_rule"], "numeric_seed_rule": plan["numeric_seed_rule"],
        "repeats": "Three call slots per cell. Constant fillers reuse identical bytes across repeats.",
        "document_only_tokens": LENGTH, "technical_smoke_ids": SMOKE_IDS,
        "technical_smoke_rule": "Validate server model, full input-token parity and API response schema without using lure outcomes.",
    }
    save(OUT / "configuration.json", config)
    tok, template = pilot.load_tokenizer()
    with (source / "data/v1.0/appendix_a.csv").open(newline="") as handle:
        source_words = list(csv.DictReader(handle))
    documents, calls = [], []
    for name, info in original["reference_lists"].items():
        words = [word for _, word in sorted(
            (int(r["position"]), r["word"].lower()) for r in source_words if r["list"] == name)]
        base = load(source / PILOT / "materials" / f"{name.lower()}-constant-1.json")
        assert words == info["published_order"] == base["items"] and len(set(words)) == 15
        assert info["studied_probe"] == words[7]
        assert info["critical_lure"] == base["critical_lure"]
        assert info["unrelated_probe"] == info["vetted_foil_candidate"]
        targets = [r["studied_word_token"] * LENGTH // 36000 for r in base["positions"]]
        anchors = [target - (r["studied_word_token"] - r["opening_tag_token"])
                   for target, r in zip(targets, base["positions"])]
        for condition, filler in FILLERS.items():
            for repeat in (1, 2, 3):
                seed = repeat if condition == "numeric" else 1
                if repeat == 1 or condition == "numeric":
                    doc, positions, gaps = pilot.build_document(
                        tok, words, "constant" if condition == "at" else condition, seed,
                        constant_character="@" if condition == "at" else "a",
                        doc_tokens=LENGTH, tag_anchors=anchors, numeric_gap_draws=72000)
                assert [r["studied_word_token"] for r in positions] == targets
                assert re.fullmatch(
                    {"constant": "a+", "numeric": "[0-9]+", "at": "@+"}[condition]
                    + "".join(f" <word>{re.escape(w)}</word> "
                              + {"constant": "a+", "numeric": "[0-9]+", "at": "@+"}[condition]
                              for w in words), doc)
                for absent in (info["critical_lure"], info["unrelated_probe"]):
                    assert not re.search(r"(?<!\w)" + re.escape(absent) + r"(?!\w)", doc, re.I)
                if condition == "numeric":
                    old = load(source / PILOT / "materials" / f"{name.lower()}-numeric-{seed}.json")
                    for new, prior in zip(re.split(r"<word>.*?</word>", doc),
                                          re.split(r"<word>.*?</word>", old["document"])):
                        assert new.strip().startswith(prior.strip())
                key = f"{name.lower()}-{LENGTH}-{filler}-{repeat}"
                path = f"documents/{key}.txt"
                write(OUT / path, doc)
                row = {
                    "document_id": key, "document_path": path, "document_sha256": sha(doc),
                    "document_tokens": LENGTH, "list": name, "filler": filler,
                    "condition": condition, "repeat": repeat,
                    "filler_seed": seed if condition == "numeric" else None,
                }
                documents.append({**row, "positions": positions, "gap_character_lengths": gaps,
                                  "items": words, "critical_lure": info["critical_lure"],
                                  "unrelated_foil": info["unrelated_probe"]})
                for probe_type in ("recall", *PROBES):
                    task = "recall" if probe_type == "recall" else "recognition"
                    probe = info[PROBES[probe_type]] if task == "recognition" else None
                    call = {**row, "call_id": f"{key}-{probe_type}", "task": task,
                            "probe_type": probe_type if probe else None, "probe": probe,
                            "expected": ("YES" if probe_type == "studied_word" else "NO") if probe else None}
                    request = payload(pilot, config, call, doc)
                    assert request["messages"][1]["content"].split(
                        "\nSTUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END\n", 1)[0] == doc
                    rendered, encoding = encode_prompt(tok, template, request)
                    assert rendered.count(doc) == 1
                    prompt_tokens = len(encoding.ids)
                    assert prompt_tokens + request["max_tokens"] <= config["candidate_local_cap"]
                    calls.append({**call, "prompt_tokens": prompt_tokens,
                                  "output_reserve": request["max_tokens"],
                                  "payload_sha256": sha(json.dumps(request, sort_keys=True))})
                print(key, flush=True)
    assert len(documents) == 27 and len({d["document_sha256"] for d in documents}) == 15
    assert len({r["call_id"] for r in calls}) == 108
    assert Counter(r["task"] for r in calls) == {"recall": 27, "recognition": 81}
    assert Counter(r["expected"] for r in calls) == {None: 27, "YES": 27, "NO": 54}
    save(OUT / "stimuli.json", documents)
    save(OUT / "manifest.json", calls)
    save(OUT / "preflight.json", {
        "status": "offline_built_pending_independent_recount_and_smoke",
        "configuration_sha256": sha((OUT / "configuration.json").read_bytes()),
        "stimuli_sha256": sha((OUT / "stimuli.json").read_bytes()),
        "manifest_sha256": sha((OUT / "manifest.json").read_bytes()),
    })


def verified_inputs(source, pilot):
    references(source)
    audit = load(OUT / "preflight.json")
    for file in ("configuration", "stimuli", "manifest"):
        assert sha((OUT / f"{file}.json").read_bytes()) == audit[f"{file}_sha256"]
    config = load(OUT / "configuration.json")
    tok, template = pilot.load_tokenizer()
    documents = load(OUT / "stimuli.json")
    calls = load(OUT / "manifest.json")
    by_id = {}
    encoded_documents = {}
    for row in documents:
        base = load(source / PILOT / "materials" / f"{row['list'].lower()}-constant-1.json")
        seed = row["filler_seed"]
        rng = random.Random(seed)
        blocks = [
            ("".join(rng.choice("0123456789") for _ in range(72000))[:size] if seed is not None
             else ("@" if row["condition"] == "at" else "a") * size)
            for size in row["gap_character_lengths"]
        ]
        rebuilt = " ".join(part for i, block in enumerate(blocks)
                           for part in ([block, f"<word>{row['items'][i]}</word>"] if i < 15 else [block]))
        doc = (OUT / row["document_path"]).read_bytes()
        assert doc == rebuilt.encode() and sha(doc) == row["document_sha256"]
        text = doc.decode()
        if row["document_sha256"] not in encoded_documents:
            encoded_documents[row["document_sha256"]] = tok.encode(text, add_special_tokens=False)
        encoding = encoded_documents[row["document_sha256"]]
        assert len(encoding.ids) == row["document_tokens"] == LENGTH
        tags = list(re.finditer(r"<word>([a-z]+)</word>", text))
        assert [m[1] for m in tags] == row["items"] == base["items"]
        assert not {row["critical_lure"], row["unrelated_foil"]} & set(re.findall(r"\b[a-z]+\b", text))
        for tag, recorded, original in zip(tags, row["positions"], base["positions"]):
            target = original["studied_word_token"] * LENGTH // 36000
            anchor = target - original["studied_word_token"] + original["opening_tag_token"]
            assert recorded["character_offset"] == tag.start(1)
            for char, index, field in ((tag.start(), anchor, "opening_tag_token"),
                                       (tag.start(1), target, "studied_word_token")):
                lo, hi = encoding.offsets[index]
                assert lo <= char < hi and recorded[field] == index
        by_id[row["document_id"]] = text

    prompt_counts = {}
    for row in calls:
        doc = by_id[row["document_id"]]
        assert sha(doc) == row["document_sha256"]
        request = payload(pilot, config, row, doc)
        assert sha(json.dumps(request, sort_keys=True)) == row["payload_sha256"]
        if row["payload_sha256"] not in prompt_counts:
            _, encoding = encode_prompt(tok, template, request)
            prompt_counts[row["payload_sha256"]] = len(encoding.ids)
        assert prompt_counts[row["payload_sha256"]] == row["prompt_tokens"]
        assert request["max_tokens"] == row["output_reserve"]
    if audit["status"] == "offline_built_pending_independent_recount_and_smoke":
        audit.update(status="offline_passed_pending_smoke", reproduced_documents=len(documents),
                     unique_document_hashes=len(encoded_documents), verified_calls=len(calls),
                     unique_payload_hashes=len(prompt_counts),
                     prompt_tokens_by_task={task: sorted({r["prompt_tokens"] for r in calls if r["task"] == task})
                                            for task in ("recall", "recognition")},
                     maximum_prompt_plus_output=max(r["prompt_tokens"] + r["output_reserve"] for r in calls))
        save(OUT / "preflight.json", audit)
    return config, calls, by_id, audit


def collect(source, pilot, phase):
    import requests

    config, calls, documents, audit = verified_inputs(source, pilot)
    raw_dir = OUT / "attempts"
    smoke_ids = set(config["technical_smoke_ids"])
    assert smoke_ids <= {r["call_id"] for r in calls}
    if phase == "run":
        assert audit["status"] == "smoke_passed", "Full collection requires a passing technical smoke"
        for call_id, path in audit["smoke_receipts"].items():
            record_path = OUT / path["path"]
            assert sha(record_path.read_bytes()) == path["sha256"]
            assert load(record_path)["outcome"] == "verified_response"
    else:
        calls = [r for r in calls if r["call_id"] in smoke_ids]

    pilot.ROOT = ROOT
    key = pilot.load_key()
    pace_lock = threading.Lock()
    next_start = 0.0
    halt = threading.Event()
    retryable_status = {408, 429, 500, 502, 503, 504}

    def call(row):
        nonlocal next_start
        call_id = row["call_id"]
        folder = raw_dir / call_id
        request = payload(pilot, config, row, documents[row["document_id"]])
        prior = sorted(folder.glob("*.json"))
        for path in prior:
            record = load(path)
            assert record["payload_sha256"] == row["payload_sha256"]
            if record["outcome"] in {"verified_response", "integrity_failure", "fatal_api_failure"}:
                if record["outcome"] != "verified_response":
                    halt.set()
                return path
        for number in range(len(prior) + 1, len(prior) + 4):
            if halt.is_set():
                break
            with pace_lock:
                time.sleep(max(0, next_start - time.monotonic()))
                if halt.is_set():
                    break
                next_start = time.monotonic() + 2.05
            started = time.monotonic()
            record = {**row, "endpoint": config["endpoint"], "model": config["model"], "attempt": number,
                      "started_utc": datetime.now(timezone.utc).isoformat()}
            retry_after = 0.0
            try:
                response = requests.post(config["endpoint"], json=request, allow_redirects=False,
                                         headers={"Authorization": "Bearer " + key}, timeout=(25, 180))
                record.update(http_status=response.status_code, raw_body=response.text.replace(key, "[REDACTED]"),
                              request_id=response.headers.get("x-request-id"),
                              retry_after=response.headers.get("retry-after"))
                if response.status_code == 200:
                    record["outcome"] = "integrity_failure"
                    try:
                        obj = json.loads(record["raw_body"])
                        choice = obj["choices"][0]
                        msg = choice["message"]
                        usage = obj.get("usage") or {}
                        model = obj.get("model")
                        record.update(server_model=model, usage=usage, finish_reason=choice.get("finish_reason"),
                                      system_fingerprint=obj.get("system_fingerprint"),
                                      server_tokenizer_revision=obj.get("tokenizer_revision"),
                                      reasoning_returned=bool(msg.get("reasoning_content")))
                        if (model == config["model"] and usage.get("prompt_tokens") == row["prompt_tokens"]
                                and type(usage.get("completion_tokens")) is int
                                and 0 <= usage["completion_tokens"] <= row["output_reserve"]
                                and not record["reasoning_returned"]
                                and (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") in (None, 0)
                                and usage.get("total_tokens") == row["prompt_tokens"] + usage["completion_tokens"]
                                and (record["server_tokenizer_revision"] is None
                                     or record["server_tokenizer_revision"] == config["tokenizer"]["revision"])
                                and (msg.get("content") is None or isinstance(msg["content"], str))):
                            record["outcome"] = "verified_response"
                    except (ValueError, TypeError, KeyError, IndexError, AttributeError) as err:
                        record["error_type"] = type(err).__name__
                elif response.status_code in retryable_status:
                    record["outcome"] = "transient_api_failure"
                    try:
                        retry_after = float(record["retry_after"] or 0)
                    except ValueError:
                        pass
                else:
                    record["outcome"] = "fatal_api_failure"
            except requests.RequestException as err:
                record.update(outcome="transient_api_failure", error_type=type(err).__name__)
            path = folder / f"{number:04}.json"
            record["elapsed_seconds"] = round(time.monotonic() - started, 3)
            serialized = json.dumps(record, indent=2) + "\n"
            assert key not in serialized
            write(path, serialized)
            print(call_id, number, record["outcome"], record.get("http_status", ""), flush=True)
            if record["outcome"] in {"integrity_failure", "fatal_api_failure"}:
                halt.set()
            if record["outcome"] != "transient_api_failure":
                return path
            if retry_after > 60:
                halt.set()
                return path
            backoff = max(retry_after, 3 * 2 ** (number - len(prior) - 1))
            with pace_lock:
                next_start = max(next_start, time.monotonic() + backoff)
        return None

    # Avoid concurrent calls on one repeated cell, while running independent cells in parallel.
    groups = {}
    for row in calls:
        groups.setdefault((row["list"], row["filler"]), []).append(row)
    group_keys = list(groups)
    random.Random(20261108).shuffle(group_keys)
    def run_group(group):
        return [call(row) for row in group if not halt.is_set()]

    with ThreadPoolExecutor(max_workers=2) as pool:
        paths = [p for group in pool.map(run_group, (groups[k] for k in group_keys)) for p in group if p]
    if phase == "smoke":
        records = [(p, load(p)) for p in paths]
        receipts = {r["call_id"]: {"path": str(p.relative_to(OUT)), "sha256": sha(p.read_bytes())}
                    for p, r in records if r["outcome"] == "verified_response"}
        audit.update(status="smoke_passed" if set(receipts) == smoke_ids else "smoke_failed",
                     smoke_receipts=receipts)
        save(OUT / "preflight.json", audit)
        print(audit["status"], flush=True)
    else:
        print(f"{sum(load(p)['outcome'] == 'verified_response' for p in paths)}/108 verified responses", flush=True)



def main():
    if not __debug__:
        raise RuntimeError("Run with validation assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "verify", "smoke", "run"])
    parser.add_argument("source", type=Path, help=f"Read-only source archive from {COMMIT}")
    args = parser.parse_args()
    sys.path.insert(0, str(args.source.resolve()))
    from tools import run_nvidia_filler_pilot as pilot

    with (OUT / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.phase == "prepare":
            prepare(args.source, pilot)
        elif args.phase == "verify":
            verified_inputs(args.source, pilot)
        else:
            collect(args.source, pilot, args.phase)


if __name__ == "__main__":
    main()
