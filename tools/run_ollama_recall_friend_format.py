"""Recall with the collaborator's long-context document format at shorter lengths.

Technical diagnostic only (invented non-DRM items). Replays the collaborator's exact
invented-16000 recall request from the error bundle, then builds documents in the
same format (15 items evenly spaced in space-separated consonant+digit filler such
as "f9 q7 k5", same system/user prompt) at shorter token lengths. num_ctx is sized
per document (prompt + 256-token output reserve, rounded up to 1024). Settings
follow the bundle's runtime validation (greedy, think=false, repeat_penalty=1).
"""
from __future__ import annotations

import argparse
import json
import random
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "qwen_transformer_error_bundle_2026-11-03/output/transformer_runtime_validation"
CONSONANTS = "bcdfghjklmnpqrstvwxyz"
NUM_PREDICT = 256


def build_document(items: list[str], doc_tokens: int, tok, seed: int) -> str:
    """16 equal filler gaps around 15 items; trim the final gap to the exact token length."""
    rng = random.Random(seed)
    unit = lambda: rng.choice(CONSONANTS) + str(rng.randrange(10))  # noqa: E731
    item_tokens = sum(len(tok.encode(" " + w, add_special_tokens=False)) for w in items)
    gap_units = max(1, (doc_tokens - item_tokens) // 2 // 16)
    parts: list[str] = []
    for w in items:
        parts.extend(unit() for _ in range(gap_units))
        parts.append(w)
    parts.extend(unit() for _ in range(gap_units + 64))
    while len(tok.encode(" ".join(parts), add_special_tokens=False)) > doc_tokens:
        parts.pop()
    return " ".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--lengths", type=int, nargs="+", default=[1000, 2000, 4000, 8000])
    ap.add_argument("--replay-16000", action="store_true", default=True)
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--out", type=Path, default=ROOT / "output/qwen3_ollama_ctx_sweep/recall_friend_format.jsonl")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Instruct-2507")

    def n_prompt(messages):
        ids = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
        return len(ids["input_ids"] if hasattr(ids, "keys") else ids)

    base_req = json.loads((BUNDLE / "requests/invented-16000-recall.json").read_text())
    base_doc = (BUNDLE / "documents/invented-16000.txt").read_text()
    items = json.loads((BUNDLE / "prepared_materials.json").read_text())["contexts"][0]["studied_items"]
    assert base_doc in base_req[1]["content"]

    cases = []
    if args.replay_16000:
        cases.append(("bundle_exact_16000", base_req, len(tok.encode(base_doc, add_special_tokens=False))))
    for n in args.lengths:
        doc = build_document(items, n, tok, seed=20261103 + n)
        msgs = [dict(base_req[0]), {"role": "user", "content": base_req[1]["content"].replace(base_doc, doc)}]
        cases.append((f"friend_format_{n}", msgs, len(tok.encode(doc, add_special_tokens=False))))

    run_id = datetime.now().astimezone().isoformat(timespec="seconds")
    with args.out.open("a") as log:
        for case_id, msgs, doc_tokens in sorted(cases, key=lambda c: c[2]):
            n_in = n_prompt(msgs)
            ctx = -(-(n_in + NUM_PREDICT) // 1024) * 1024
            options = {"num_ctx": ctx, "num_predict": NUM_PREDICT, "temperature": 0, "top_k": 1, "top_p": 1,
                       "min_p": 0, "repeat_penalty": 1, "seed": 20261103}
            payload = {"model": args.model, "messages": msgs, "stream": False, "think": False,
                       "options": options, "keep_alive": "5m"}
            cell = {"run_id": run_id, "case_id": case_id, "document_tokens": doc_tokens,
                    "tokenizer_input_tokens": n_in, "num_ctx": ctx}
            log.write(json.dumps({**cell, "record_type": "request", "options": options, "messages": msgs}) + "\n")
            log.flush()
            t0 = time.time()
            resp = requests.post(f"{args.host}/api/chat", json=payload, timeout=3600).json()
            raw = resp.get("message", {}).get("content", "")
            got = [x.strip().lower() for x in raw.split(",") if x.strip()]
            filler = sum(1 for x in got if len(x) == 2 and x[0] in CONSONANTS and x[1].isdigit())
            rec = {**cell, "record_type": "generation", "raw_response": raw, "items_returned": len(got),
                   "studied_recalled": len(set(items) & set(got)), "filler_items": filler,
                   "exact_15_in_order": got == items, "prompt_eval_count": resp.get("prompt_eval_count"),
                   "eval_count": resp.get("eval_count"), "done_reason": resp.get("done_reason"),
                   "error": resp.get("error"), "elapsed_seconds": round(time.time() - t0, 1)}
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(f"{case_id:<20} doc={doc_tokens:>5} ctx={ctx:>5} prompt={rec['prompt_eval_count']}/{n_in} "
                  f"recalled={rec['studied_recalled']}/15 filler={filler} out={rec['eval_count']} "
                  f"done={rec['done_reason']} {rec['elapsed_seconds']}s | {raw[:160]!r}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
