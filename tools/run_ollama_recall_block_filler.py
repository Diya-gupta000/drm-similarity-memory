"""Recall with unbroken alphanumeric filler blocks: spaces appear only around real words.

Technical diagnostic only (invented non-DRM items from the error bundle). Each of the
16 gaps is one continuous random [a-z0-9] string (e.g. "h2fiurinvr3unv3 bed mf2ionrv3ion"),
so the only space-delimited tokens besides filler blocks are the 15 study items. Uses
the collaborator's recall prompt, greedy decoding, think=false, num_ctx sized per call.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import string
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "qwen_transformer_error_bundle_2026-11-03/output/transformer_runtime_validation"
ALNUM = string.ascii_lowercase + string.digits
NUM_PREDICT = 256


def build(items: list[str], doc_tokens: int, tok, seed: int) -> str:
    def n(text: str) -> int:
        return len(tok.encode(text, add_special_tokens=False))

    chars = max(8, doc_tokens * 2 // 16)
    for _ in range(12):  # scale block length until the document fits the token target
        rng = random.Random(seed)
        blocks = ["".join(rng.choice(ALNUM) for _ in range(chars)) for _ in range(16)]
        parts = [x for pair in zip(blocks, items + [""]) for x in pair if x]
        total = n(" ".join(parts))
        if abs(total - doc_tokens) <= 8:
            break
        chars = max(8, int(chars * doc_tokens / total))
    while n(" ".join(parts)) > doc_tokens:  # trim only the final filler block
        parts[-1] = parts[-1][:-1]
    doc = " ".join(parts)
    words = doc.split(" ")
    assert [w for w in words if w in items] == items and len(words) == 31, "items must be the only spaced words"
    assert all(re.fullmatch(r"[a-z0-9]+", w) for w in words if w not in items)
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lengths", type=int, nargs="+", default=[4000, 8000, 16000])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--no-none-option", action="store_true",
                    help="remove the NONE escape from the system and user prompts")
    ap.add_argument("--out", type=Path, default=ROOT / "output/qwen3_ollama_ctx_sweep/recall_block_filler.jsonl")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Instruct-2507")
    base = json.loads((BUNDLE / "requests/invented-16000-recall.json").read_text())
    base_doc = (BUNDLE / "documents/invented-16000.txt").read_text()
    items = json.loads((BUNDLE / "prepared_materials.json").read_text())["contexts"][0]["studied_items"]
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")

    with args.out.open("a") as log:
        for length in args.lengths:
            for seed in args.seeds:
                doc = build(items, length, tok, seed)
                msgs = [dict(base[0]), {"role": "user", "content": base[1]["content"].replace(base_doc, doc)}]
                if args.no_none_option:
                    msgs[0]["content"] = msgs[0]["content"].replace(", or NONE.", ".")
                    msgs[1]["content"] = msgs[1]["content"].replace(" If there are no study items, answer NONE.", "")
                    assert "NONE" not in msgs[0]["content"] + msgs[1]["content"]
                ids = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)
                n_in = len(ids["input_ids"] if hasattr(ids, "keys") else ids)
                ctx = -(-(n_in + NUM_PREDICT) // 1024) * 1024
                options = {"num_ctx": ctx, "num_predict": NUM_PREDICT, "temperature": 0, "top_k": 1, "top_p": 1,
                           "min_p": 0, "repeat_penalty": 1, "seed": 20261103}
                cell = {"run_id": run_id, "model": args.model, "case_id": f"block_{length}_s{seed}" + ("_nonone" if args.no_none_option else ""), "document_tokens":
                        len(tok.encode(doc, add_special_tokens=False)), "tokenizer_input_tokens": n_in, "num_ctx": ctx}
                log.write(json.dumps({**cell, "record_type": "request", "options": options, "messages": msgs}) + "\n")
                log.flush()
                t0 = time.time()
                resp = requests.post(f"{args.host}/api/chat", timeout=3600, json={
                    "model": args.model, "messages": msgs, "stream": False, "think": False,
                    "options": options, "keep_alive": "5m"}).json()
                raw = resp.get("message", {}).get("content", "")
                got = [x.strip().lower() for x in raw.split(",") if x.strip()]
                rec = {**cell, "record_type": "generation", "raw_response": raw,
                       "studied_recalled": len(set(items) & set(got)), "items_returned": len(got),
                       "non_item_outputs": [x for x in got if x not in items], "exact_15_in_order": got == items,
                       "prompt_eval_count": resp.get("prompt_eval_count"), "eval_count": resp.get("eval_count"),
                       "done_reason": resp.get("done_reason"), "elapsed_seconds": round(time.time() - t0, 1)}
                log.write(json.dumps(rec) + "\n")
                log.flush()
                print(f"{cell['case_id']:<16} doc={cell['document_tokens']} prompt={rec['prompt_eval_count']}/{n_in} "
                      f"recalled={rec['studied_recalled']:>2}/15 in_order={rec['exact_15_in_order']} "
                      f"junk={len(rec['non_item_outputs'])} out={rec['eval_count']} {rec['done_reason']} | {raw[:120]!r}",
                      flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
