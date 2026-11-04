"""Replay the logged synthetic recall requests through Ollama at several num_ctx values.

Technical diagnostic only: reuses the exact six synthetic recall requests from
output/qwen_smoke/actual_generations.jsonl (no DRM study lists), sends each as a
fresh two-message chat, and records whether the answer copies the alphanumeric
"qx...z" filler units. Every request is written to the log before it is sent.
Cells whose prompt plus output reserve would exceed num_ctx are skipped rather
than silently truncated, and Ollama's prompt_eval_count is checked afterwards.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "output/qwen_smoke/actual_generations.jsonl"
FILLER = re.compile(r"qx\d+z?", re.IGNORECASE)
NUM_PREDICT = 128


def load_requests() -> list[dict]:
    rows = [json.loads(line) for line in SOURCE.read_text().splitlines() if line.strip()]
    recall = [r for r in rows if r.get("record_type") == "generation" and r.get("task") == "recall"]
    fixtures = json.loads((ROOT / "tests/fixtures/qwen_smoke_synthetic.json").read_text())
    studied = {f["fixture_id"]: f["studied_words"] for f in fixtures["lists"]}
    for r in recall:
        r["studied_words"] = studied[r["fixture_id"]]
    return recall


def score(raw: str, studied: list[str]) -> dict:
    items = [i.strip() for i in raw.split(",") if i.strip()]
    lowered = [i.lower() for i in items]
    filler = [i for i in items if FILLER.search(i)]
    hits = [w for w in studied if w in lowered]
    in_order = [w for w in lowered if w in studied]
    return {
        "n_items": len(items),
        "filler_items": len(filler),
        "studied_recalled": len(hits),
        "intrusions": len([i for i in lowered if i not in studied and not FILLER.search(i)]),
        "exact_15_in_order": lowered == [w.lower() for w in studied],
        "order_preserved": in_order == [w for w in studied if w in in_order],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--ctx", type=int, nargs="+", default=[32768, 8192, 4096, 2048])
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--out", type=Path, default=ROOT / "output/qwen3_ollama_ctx_sweep/recall_ctx_sweep.jsonl")
    args = ap.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    digest = requests.get(f"{args.host}/api/tags", timeout=30).json()
    model_digest = next((m["digest"] for m in digest["models"] if m["name"] == args.model), None)
    version = requests.get(f"{args.host}/api/version", timeout=30).json().get("version")
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")
    base = load_requests()

    with args.out.open("a") as log:
        def write(rec: dict) -> None:
            log.write(json.dumps(rec) + "\n")
            log.flush()

        for ctx in args.ctx:
            for src in base:
                needed = src["token_counts"]["input_with_chat_template"] + NUM_PREDICT
                cell = {"run_id": run_id, "model": args.model, "model_digest": model_digest,
                        "ollama_version": version, "num_ctx": ctx, "fixture_id": src["fixture_id"],
                        "document_budget": src["document_budget"], "source_request_sha256": src["request_sha256"]}
                if needed > ctx:
                    write({**cell, "record_type": "skipped", "reason": f"prompt+reserve {needed} > num_ctx {ctx}"})
                    continue
                for rep in range(args.repeats):
                    options = {"num_ctx": ctx, "num_predict": NUM_PREDICT, "temperature": 0,
                               "top_k": 1, "top_p": 1, "seed": 20261023}
                    payload = {"model": args.model, "messages": src["exact_request"], "stream": False,
                               "options": options, "keep_alive": "5m"}
                    write({**cell, "record_type": "request", "repeat": rep,
                           "payload_sha256": hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
                           "options": options, "messages": src["exact_request"]})
                    t0 = time.time()
                    resp = requests.post(f"{args.host}/api/chat", json=payload, timeout=600).json()
                    raw = resp.get("message", {}).get("content", "")
                    rec = {**cell, "record_type": "generation", "repeat": rep,
                           "elapsed_seconds": round(time.time() - t0, 2),
                           "prompt_eval_count": resp.get("prompt_eval_count"),
                           "transformers_input_tokens": src["token_counts"]["input_with_chat_template"],
                           "eval_count": resp.get("eval_count"), "done_reason": resp.get("done_reason"),
                           "error": resp.get("error"), "raw_response": raw,
                           **score(raw, src["studied_words"])}
                    write(rec)
                    print(f"ctx={ctx:>5} {src['fixture_id']:<26} doc={src['document_budget']:>4} "
                          f"prompt={rec['prompt_eval_count']} filler={rec['filler_items']:>2} "
                          f"recalled={rec['studied_recalled']:>2}/15 done={rec['done_reason']} | {raw[:90]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
