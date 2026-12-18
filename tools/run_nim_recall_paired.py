"""Paired-seed block-filler recall on small hosted NVIDIA NIM models via OmniRoute.

Technical diagnostic only (invented non-DRM items from the error bundle). Unlike
run_ollama_recall_block_filler.build(), each of the 16 filler gaps is drawn from its
own seeded character stream (seed, gap index), so for a fixed seed every longer
document is the shorter one with each gap stretched: same study list, same filler
streams, same even-spacing placement rule. Lengths are therefore nested within a seed
and per-seed trajectories across lengths are genuinely paired.

Document length is counted with the Qwen3-4B-Instruct-2507 tokenizer to match the
Ollama runs; the hosted model's own prompt token count is recorded from the API.
Prompt, scoring, and the 15 items are reused unchanged from the Ollama runner.
Hosted Nemotron models reason before answering and cannot reliably disable it, so
the answer is scored from the final message content only and the reasoning length
is recorded separately.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_ollama_recall_block_filler import (  # noqa: E402
    ALNUM, BUNDLE, ROOT, inspect_filler, score_response, sha256_text,
)

OMNIROUTE = "http://localhost:20128/v1/chat/completions"
SEND_SEED = True


def gap_stream(seed: int, gap: int, n: int) -> str:
    rng = random.Random(f"{seed}:{gap}")
    return "".join(rng.choice(ALNUM) for _ in range(n))


def build_nested(items: list[str], doc_tokens: int, tok, seed: int, cache: dict) -> str:
    """Even-spaced document whose 16 gaps are prefixes of fixed per-gap streams."""
    def n(text: str) -> int:
        return len(tok.encode(text, add_special_tokens=False))

    max_chars = doc_tokens * 2 + 64
    key = (seed, max_chars)
    if key not in cache:
        cache[key] = [gap_stream(seed, g, max_chars) for g in range(16)]
    streams = cache[key]

    def doc_for(chars: int, last_extra: int = 0) -> str:
        blocks = [s[:chars] for s in streams[:15]] + [streams[15][:chars + last_extra]]
        parts = [x for pair in zip(blocks, items + [""]) for x in pair if x]
        return " ".join(parts)

    lo, hi = 8, max_chars // 2  # largest equal block length whose doc fits the target
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if n(doc_for(mid)) <= doc_tokens:
            lo = mid
        else:
            hi = mid - 1
    extra = 0
    while n(doc_for(lo, extra)) < doc_tokens:  # top up only the final gap, same stream
        extra += 1
    doc = doc_for(lo, extra)
    while n(doc) > doc_tokens:
        extra -= 1
        doc = doc_for(lo, extra)
    if n(doc) != doc_tokens:
        raise RuntimeError(f"seed {seed}: could not hit {doc_tokens} tokens exactly (got {n(doc)})")
    words = doc.split(" ")
    assert [w for w in words if w in items] == items and len(words) == 31
    return doc


def call(model: str, msgs: list[dict], max_tokens: int, timeout: int, reasoning_effort: str | None) -> dict:
    body = {"model": model, "messages": msgs, "max_tokens": max_tokens, "temperature": 0, "stream": False}
    if SEND_SEED:  # some free OpenRouter providers reject seed/top_p with HTTP 400
        body.update({"top_p": 1, "seed": 20261103})
    if reasoning_effort:
        body["reasoning_effort"] = reasoning_effort
    r = requests.post(OMNIROUTE, json=body, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    return r.json()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="OmniRoute model ids")
    ap.add_argument("--lengths", type=int, nargs="+", default=[8000, 16000, 24000, 32000, 36000, 40000, 48000, 64000])
    ap.add_argument("--seeds", type=int, nargs="+", default=list(range(1, 11)))
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--reasoning-effort", default=None,
                    help='e.g. "none" to disable hosted reasoning (closest to Ollama think=false)')
    ap.add_argument("--backoff", type=int, default=20, help="seconds x attempt between technical retries")
    ap.add_argument("--no-seed", action="store_true", help="omit seed/top_p from the request")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    global SEND_SEED
    SEND_SEED = not args.no_seed

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Instruct-2507")
    base = json.loads((BUNDLE / "requests/invented-16000-recall.json").read_text())
    base_doc = (BUNDLE / "documents/invented-16000.txt").read_text()
    items = json.loads((BUNDLE / "prepared_materials.json").read_text())["contexts"][0]["studied_items"]
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")

    done = set()
    if args.out.exists():
        for line in args.out.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("record_type") == "generation":
                if rec.get("reasoning_effort") == args.reasoning_effort:
                    done.add((rec["model"], rec["requested_document_tokens"], rec["filler_seed"]))

    cache: dict = {}
    docs = {}
    for seed in args.seeds:
        prev = None
        for length in sorted(args.lengths):
            doc = build_nested(items, length, tok, seed, cache)
            v = inspect_filler(doc, items)
            assert v["continuous_blocks_verified"]
            if prev is not None:  # nesting check: every gap of the shorter doc is a prefix
                a = [w for w in prev.split(" ") if w not in items]
                b = [w for w in doc.split(" ") if w not in items]
                assert all(y.startswith(x) for x, y in zip(a, b)), f"seed {seed} not nested at {length}"
            prev = doc
            docs[(length, seed)] = (doc, v)
        print(f"seed {seed}: built {len(args.lengths)} nested docs", flush=True)

    jobs = []
    for model in args.models:
        for length in args.lengths:
            for seed in args.seeds:
                if (model, length, seed) not in done:
                    jobs.append((model, length, seed))
    print(f"{len(jobs)} jobs pending", flush=True)
    if args.dry_run:
        return 0

    lock = threading.Lock()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    log = args.out.open("a", encoding="utf-8")

    def write(rec: dict) -> None:
        with lock:
            log.write(json.dumps(rec) + "\n")
            log.flush()

    def run(job):
        model, length, seed = job
        doc, v = docs[(length, seed)]
        msgs = [dict(base[0]), {"role": "user", "content": base[1]["content"].replace(base_doc, doc)}]
        cell = {"run_id": run_id, "model": model, "requested_document_tokens": length,
                "document_tokens_qwen": len(tok.encode(doc, add_special_tokens=False)),
                "filler_seed": seed, "document_sha256": v["document_sha256"],
                "filler_block_char_lengths": v["filler_block_char_lengths"],
                "max_tokens": args.max_tokens, "temperature": 0,
                "reasoning_effort": args.reasoning_effort, "sent_seed": SEND_SEED,
                "prompt_sha256": sha256_text(json.dumps(msgs))}
        for attempt in range(1, args.retries + 2):
            t0 = time.time()
            try:
                resp = call(model, msgs, args.max_tokens, args.timeout, args.reasoning_effort)
                break
            except Exception as error:
                write({**cell, "record_type": "error", "attempt": attempt, "error": str(error)[:500],
                       "elapsed_seconds": round(time.time() - t0, 1)})
                print(f"{model} {length} s{seed}: attempt {attempt} error {str(error)[:120]}", flush=True)
                time.sleep(args.backoff * attempt)
        else:
            return
        choice = resp["choices"][0]
        msg = choice["message"]
        content = msg.get("content") or ""
        reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
        scoring = score_response(content, items, doc, msgs)
        usage = resp.get("usage") or {}
        rec = {**cell, "record_type": "generation", "attempt": attempt, "raw_response": content,
               "reasoning_chars": len(reasoning), "reasoning_tail": reasoning[-400:],
               "finish_reason": choice.get("finish_reason"), "usage": usage,
               "served_model": resp.get("model"),
               "answer_missing": not content.strip(),
               **scoring, "studied_recalled": scoring["distinct_studied_recalled"],
               "elapsed_seconds": round(time.time() - t0, 1)}
        write(rec)
        print(f"{model.split('/')[-1]:<40} {length:>6} s{seed:<2} prompt={usage.get('prompt_tokens')} "
              f"recalled={rec['studied_recalled']:>2}/15 order={rec['exact_15_in_order']} "
              f"fin={rec['finish_reason']} | {content[:80]!r}", flush=True)

    with cf.ThreadPoolExecutor(args.workers) as ex:
        list(ex.map(run, jobs))
    log.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
