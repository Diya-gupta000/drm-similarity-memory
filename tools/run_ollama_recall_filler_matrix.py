"""Discriminating matrix for the filler-copying recall failure (~4k-token documents).

Technical diagnostic only (invented non-DRM items from the error bundle). Varies one
factor at a time from the collaborator's failing format: item layout, filler style,
prompt wording, and output allowance. Greedy, think=false, num_ctx sized per call.
"""
from __future__ import annotations

import json
import random
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "qwen_transformer_error_bundle_2026-11-03/output/transformer_runtime_validation"
CONSONANTS = "bcdfghjklmnpqrstvwxyz"
OUT = ROOT / "output/qwen3_ollama_ctx_sweep/recall_filler_matrix.jsonl"


def friend_unit(rng):
    return rng.choice(CONSONANTS) + str(rng.randrange(10))


def qx_unit(rng):
    return f"qx{rng.randrange(10**8):08d}{rng.randrange(10)}z"


def build(items, doc_tokens, tok, layout, unit, seed):
    """layout: even (16 equal gaps), start (1 unit between items, rest after), end (rest before)."""
    rng = random.Random(seed)
    def count(parts):
        return len(tok.encode(" ".join(parts), add_special_tokens=False))
    if layout == "even":
        per = len(tok.encode(" " + unit(random.Random(0)), add_special_tokens=False))
        item_tokens = sum(len(tok.encode(" " + w, add_special_tokens=False)) for w in items)
        g = max(1, (doc_tokens - item_tokens) // per // 16)
        parts = []
        for w in items:
            parts += [unit(rng) for _ in range(g)] + [w]
        parts += [unit(rng) for _ in range(g + 64)]
        while count(parts) > doc_tokens:
            parts.pop()
        return " ".join(parts)
    core = []
    for w in items:
        core += [unit(rng), w]
    core.append(unit(rng))
    pad = []
    while count(core + pad) < doc_tokens:
        pad += [unit(rng) for _ in range(32)]
    while count(core + pad) > doc_tokens:
        pad.pop()
    return " ".join(core + pad) if layout == "start" else " ".join(pad + core)


def main() -> int:
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Instruct-2507")
    base = json.loads((BUNDLE / "requests/invented-16000-recall.json").read_text())
    base_doc = (BUNDLE / "documents/invented-16000.txt").read_text()
    items = json.loads((BUNDLE / "prepared_materials.json").read_text())["contexts"][0]["studied_items"]
    smoke = json.loads((ROOT / "experiments/qwen_smoke_config.json").read_text())["messages"]["recall"]
    hint = ("\n\nThere are exactly 15 study items, each an ordinary English word. Filler units are a "
            "consonant followed by a digit (for example f9 or q7); never output them.")

    def friend_msgs(doc, extra=""):
        return [dict(base[0]), {"role": "user", "content": base[1]["content"].replace(base_doc, doc) + extra}]

    def smoke_msgs(doc):
        return [dict(smoke[0]), {"role": "user", "content": smoke[1]["content"].format(document=doc)}]

    N = 4000
    cases = [
        ("A_friend_even_friendfiller_friendprompt", friend_msgs(build(items, N, tok, "even", friend_unit, 1)), 256),
        ("B_start_layout", friend_msgs(build(items, N, tok, "start", friend_unit, 1)), 256),
        ("C_end_layout", friend_msgs(build(items, N, tok, "end", friend_unit, 1)), 256),
        ("D_even_qx_filler", friend_msgs(build(items, N, tok, "even", qx_unit, 1)), 256),
        ("E_start_qx_filler", friend_msgs(build(items, N, tok, "start", qx_unit, 1)), 256),
        ("F_even_smoke_prompt", smoke_msgs(build(items, N, tok, "even", friend_unit, 1)), 256),
        ("G_even_prompt_with_filler_hint", friend_msgs(build(items, N, tok, "even", friend_unit, 1), hint), 256),
        ("H_even_1024_output", friend_msgs(build(items, N, tok, "even", friend_unit, 1)), 1024),
        ("I_even_seed2", friend_msgs(build(items, N, tok, "even", friend_unit, 2)), 256),
        ("J_start_layout_8000", friend_msgs(build(items, 8000, tok, "start", friend_unit, 1)), 256),
        ("K_even_hint_8000", friend_msgs(build(items, 8000, tok, "even", friend_unit, 1), hint), 256),
    ]
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")
    with OUT.open("a") as log:
        for case_id, msgs, num_predict in cases:
            ids = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)
            n_in = len(ids["input_ids"] if hasattr(ids, "keys") else ids)
            ctx = -(-(n_in + num_predict) // 1024) * 1024
            options = {"num_ctx": ctx, "num_predict": num_predict, "temperature": 0, "top_k": 1, "top_p": 1,
                       "min_p": 0, "repeat_penalty": 1, "seed": 20261103}
            payload = {"model": "qwen3:4b-instruct", "messages": msgs, "stream": False, "think": False,
                       "options": options, "keep_alive": "5m"}
            cell = {"run_id": run_id, "case_id": case_id, "tokenizer_input_tokens": n_in, "num_ctx": ctx}
            log.write(json.dumps({**cell, "record_type": "request", "options": options, "messages": msgs}) + "\n")
            log.flush()
            t0 = time.time()
            resp = requests.post("http://127.0.0.1:11434/api/chat", json=payload, timeout=1800).json()
            raw = resp.get("message", {}).get("content", "")
            got = [x.strip().lower() for x in raw.split(",") if x.strip()]
            filler = sum(1 for x in got if x[:1] in CONSONANTS and any(c.isdigit() for c in x))
            rec = {**cell, "record_type": "generation", "raw_response": raw,
                   "studied_recalled": len(set(items) & set(got)), "items_returned": len(got),
                   "filler_items": filler, "exact_15_in_order": got == items,
                   "prompt_eval_count": resp.get("prompt_eval_count"), "eval_count": resp.get("eval_count"),
                   "done_reason": resp.get("done_reason"), "elapsed_seconds": round(time.time() - t0, 1)}
            log.write(json.dumps(rec) + "\n")
            log.flush()
            print(f"{case_id:<40} prompt={rec['prompt_eval_count']}/{n_in} recalled={rec['studied_recalled']:>2}/15 "
                  f"filler={filler:>3} out={rec['eval_count']} {rec['done_reason']} | {raw[:110]!r}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
