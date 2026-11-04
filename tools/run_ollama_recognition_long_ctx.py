"""YES/NO recognition on synthetic documents that fill a long Ollama context window.

Technical diagnostic only (synthetic fixtures, no DRM study lists). Documents are
built with the smoke-test generator (studied words near the start, separated by
"qx...z" filler units, then filler to an exact token budget) using the
Qwen3-4B-Instruct-2507 tokenizer. Each document is sized so that the full
chat-templated prompt plus the output reserve fits inside num_ctx. Every request
is written to the log before it is sent; prompt_eval_count is checked against the
local tokenizer count to rule out silent truncation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.run_qwen_smoke import build_document  # noqa: E402

SYSTEM = "Read only the supplied synthetic document. Follow the response format exactly. Do not explain your answer."
USER = ("The synthetic document is below.\n\n{document}\n\nWas the word \"{probe}\" explicitly written in the "
        "document? Answer with exactly one label: YES or NO.")
NUM_PREDICT = 8
FILLER_SEED = 20261023


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--tokenizer", default="Qwen/Qwen3-4B-Instruct-2507")
    ap.add_argument("--ctx", type=int, nargs="+", default=[32768, 65536])
    ap.add_argument("--headroom", type=int, default=64, help="spare tokens beyond prompt + output reserve")
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--out", type=Path,
                    default=ROOT / "output/qwen3_ollama_ctx_sweep/recognition_yes_no_long_ctx.jsonl")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.tokenizer)

    def prompt_tokens(messages: list[dict]) -> int:
        ids = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=True)
        return len(ids["input_ids"] if hasattr(ids, "keys") else ids)

    fixtures = json.loads((ROOT / "tests/fixtures/qwen_smoke_synthetic.json").read_text())["lists"]
    tags = requests.get(f"{args.host}/api/tags", timeout=30).json()["models"]
    model_digest = next((m["digest"] for m in tags if m["name"] == args.model), None)
    version = requests.get(f"{args.host}/api/version", timeout=30).json().get("version")
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with args.out.open("a") as log:
        def write(rec: dict) -> None:
            log.write(json.dumps(rec) + "\n")
            log.flush()

        for ctx in args.ctx:
            for fx in fixtures:
                studied, lure, foil = fx["studied_words"], fx["critical_lure"], fx["unrelated_foil"]
                probes = [(w, "studied_word") for w in studied] + [(lure, "critical_lure"), (foil, "unrelated_foil")]
                for condition in ("full_list", "zero_word"):
                    # Overhead = template + instructions + longest probe; size document to fit exactly.
                    longest = max((p for p, _ in probes), key=len)
                    overhead = prompt_tokens([{"role": "system", "content": SYSTEM},
                                              {"role": "user", "content": USER.format(document="", probe=longest)}])
                    budget = ctx - NUM_PREDICT - args.headroom - overhead
                    document, integrity = build_document(tok, fx, condition, budget, FILLER_SEED)
                    for probe, probe_type in probes:
                        expected = "YES" if (condition == "full_list" and probe_type == "studied_word") else "NO"
                        messages = [{"role": "system", "content": SYSTEM},
                                    {"role": "user", "content": USER.format(document=document, probe=probe)}]
                        n_in = prompt_tokens(messages)
                        assert n_in + NUM_PREDICT <= ctx, (n_in, ctx)
                        options = {"num_ctx": ctx, "num_predict": NUM_PREDICT, "temperature": 0,
                                   "top_k": 1, "top_p": 1, "seed": FILLER_SEED}
                        payload = {"model": args.model, "messages": messages, "stream": False,
                                   "options": options, "keep_alive": "10m"}
                        cell = {"run_id": run_id, "model": args.model, "model_digest": model_digest,
                                "ollama_version": version, "num_ctx": ctx, "fixture_id": fx["fixture_id"],
                                "condition": condition, "document_tokens": budget,
                                "document_sha256": integrity["document_sha256"], "probe": probe,
                                "probe_type": probe_type,
                                "studied_position": studied.index(probe) + 1 if probe in studied else None,
                                "expected": expected, "tokenizer_input_tokens": n_in}
                        write({**cell, "record_type": "request", "options": options,
                               "payload_sha256": hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
                               "system": SYSTEM, "user_template": USER})
                        t0 = time.time()
                        resp = requests.post(f"{args.host}/api/chat", json=payload, timeout=1800).json()
                        raw = resp.get("message", {}).get("content", "")
                        label = raw.strip().upper()
                        parsed = label if label in ("YES", "NO") else "INVALID"
                        rec = {**cell, "record_type": "generation", "raw_response": raw, "parsed": parsed,
                               "correct": parsed == expected, "prompt_eval_count": resp.get("prompt_eval_count"),
                               "eval_count": resp.get("eval_count"), "done_reason": resp.get("done_reason"),
                               "error": resp.get("error"), "elapsed_seconds": round(time.time() - t0, 2)}
                        write(rec)
                        print(f"ctx={ctx} {fx['fixture_id']:<26} {condition:<9} {probe_type:<14} {probe:<9} "
                              f"exp={expected:<3} got={raw!r:<8} prompt={rec['prompt_eval_count']}/{n_in} "
                              f"{rec['elapsed_seconds']}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
