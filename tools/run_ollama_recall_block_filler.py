"""Recall with unbroken alphanumeric filler blocks: spaces appear only around real words.

Technical diagnostic only (invented non-DRM items from the error bundle). Each of the
16 gaps is one continuous random [a-z0-9] string (e.g. "h2fiurinvr3unv3 bed mf2ionrv3ion"),
so the only space-delimited tokens besides filler blocks are the 15 study items. Uses
the collaborator's recall prompt, greedy decoding, think=false, num_ctx sized per call.
"""
from __future__ import annotations

import argparse
from collections import Counter
from difflib import SequenceMatcher
import hashlib
import json
import os
import random
import re
import string
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "qwen_transformer_error_bundle_2026-11-03/output/transformer_runtime_validation"
ALNUM = string.ascii_lowercase + string.digits
NUM_PREDICT = 256
DEFAULT_MODEL = "qwen3:4b-instruct-2507-q4_K_M"
EXPECTED_MODEL_DIGEST = "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"
DEFAULT_PROMPT_LOG_HELPER = Path(
    "/Users/diyagupta/Documents/GitHub/drm-similarity-memory/scripts/log_qwen_prompt.py"
)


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
    # The scaling loop can land a few tokens below target because token count is
    # not proportional to character count. Extend only the final continuous
    # filler block, using the same seeded RNG stream, until the exact tokenizer
    # target is reached.
    while n(" ".join(parts)) < doc_tokens:
        parts[-1] += rng.choice(ALNUM)
    doc = " ".join(parts)
    assert n(doc) == doc_tokens, f"document has {n(doc)} tokens, expected {doc_tokens}"
    words = doc.split(" ")
    assert [w for w in words if w in items] == items and len(words) == 31, "items must be the only spaced words"
    assert all(re.fullmatch(r"[a-z0-9]+", w) for w in words if w not in items)
    return doc


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def inspect_filler(doc: str, items: list[str]) -> dict:
    words = doc.split(" ")
    blocks = [word for word in words if word not in items]
    return {
        "space_delimited_segments": len(words),
        "filler_block_count": len(blocks),
        "studied_item_count": len(words) - len(blocks),
        "continuous_blocks_verified": (
            len(words) == 31
            and len(blocks) == 16
            and all(re.fullmatch(r"[a-z0-9]+", block) for block in blocks)
            and [word for word in words if word in items] == items
        ),
        "filler_block_char_lengths": [len(block) for block in blocks],
        "document_sha256": sha256_text(doc),
        "first_block_prefix": blocks[0][:64],
        "last_block_suffix": blocks[-1][-64:],
    }


def edit_distance(left: str, right: str) -> int:
    previous = list(range(len(right) + 1))
    for i, lchar in enumerate(left, 1):
        current = [i]
        for j, rchar in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j - 1] + (lchar != rchar)))
        previous = current
    return previous[-1]


def score_response(raw: str, items: list[str], doc: str, messages: list[dict]) -> dict:
    got = [value.strip().lower() for value in raw.split(",") if value.strip()]
    item_positions = {item: index + 1 for index, item in enumerate(items)}
    recovered_positions = [item_positions[value] for value in got if value in item_positions]
    missing = [
        {"item": item, "original_position": position}
        for position, item in enumerate(items, 1)
        if item not in got
    ]
    counts = Counter(got)
    duplicates = [
        {"output": value, "count": count}
        for value, count in counts.items() if count > 1
    ]
    non_items = [value for value in got if value not in item_positions]

    misspellings = []
    for output_index, value in enumerate(got, 1):
        if value in item_positions:
            continue
        candidates = []
        for position, item in enumerate(items, 1):
            distance = edit_distance(value, item)
            ratio = SequenceMatcher(None, value, item).ratio()
            if distance <= 2 and ratio >= 0.72:
                candidates.append((distance, -ratio, position, item, ratio))
        if candidates:
            distance, _, position, item, ratio = min(candidates)
            misspellings.append({
                "output_index": output_index,
                "returned": value,
                "likely_item": item,
                "original_position": position,
                "edit_distance": distance,
                "similarity_ratio": round(ratio, 3),
            })

    prefix_length = 0
    for returned, expected in zip(got, items):
        if returned != expected:
            break
        prefix_length += 1
    first_divergence = None
    if got != items:
        index = prefix_length
        first_divergence = {
            "output_position": index + 1,
            "expected": items[index] if index < len(items) else None,
            "returned": got[index] if index < len(got) else None,
        }

    inversions = []
    for left, right in zip(recovered_positions, recovered_positions[1:]):
        if right < left:
            inversions.append({"before_position": left, "after_position": right})

    missing_positions = [entry["original_position"] for entry in missing]
    error_regions = []
    for label, start, end in (("early", 1, 5), ("middle", 6, 10), ("late", 11, 15)):
        if any(start <= position <= end for position in missing_positions):
            error_regions.append(label)

    filler_outputs = [value for value in non_items if len(value) >= 8 and value in doc.lower()]
    instruction_text = "\n".join(message["content"] for message in messages)
    document_start = instruction_text.find(doc)
    if document_start >= 0:
        instruction_text = instruction_text[:document_start] + instruction_text[document_start + len(doc):]
    instruction_words = set(re.findall(r"[a-z0-9_]+", instruction_text.lower()))
    instruction_outputs = [
        value for value in non_items
        if len(value) >= 2 and value != "none" and value in instruction_words
    ]

    return {
        "parsed_outputs": got,
        "distinct_studied_recalled": len(set(items) & set(got)),
        "items_returned": len(got),
        "exact_15_in_order": got == items,
        "missing_items": missing,
        "misspellings": misspellings,
        "duplicates": duplicates,
        "recovered_original_positions_in_output_order": recovered_positions,
        "order_errors": inversions,
        "non_item_outputs": non_items,
        "longest_correct_initial_sequence": prefix_length,
        "first_divergence": first_divergence,
        "error_regions": error_regions,
        "copies_filler": bool(filler_outputs),
        "filler_copy_outputs": filler_outputs,
        "copies_instructions": bool(instruction_outputs),
        "instruction_copy_outputs": instruction_outputs,
    }


def read_swapusage() -> str:
    completed = subprocess.run(
        ["sysctl", "vm.swapusage"], check=False, capture_output=True, text=True
    )
    return (completed.stdout or completed.stderr).strip()


def verify_server_log(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    kv_patterns = (
        r'OLLAMA_KV_CACHE_TYPE["=: ]+q8_0',
        r'kv(?:[_ ]cache)?(?:[_ ]type)?["=: ]+q8_0',
    )
    flash_patterns = (
        r'OLLAMA_FLASH_ATTENTION["=: ]+(?:1|true)',
        r'flash(?:[_ ]attention)?["=: ]+(?:1|true|enabled)',
    )
    kv_verified = any(re.search(pattern, text, re.IGNORECASE) for pattern in kv_patterns)
    flash_verified = any(re.search(pattern, text, re.IGNORECASE) for pattern in flash_patterns)
    if not (kv_verified and flash_verified):
        raise RuntimeError(
            f"server log {path} does not verify both q8_0 KV cache and flash attention"
        )
    matching_lines = [
        line for line in text.splitlines()
        if "KV_CACHE" in line.upper() or "FLASH_ATTENTION" in line.upper()
    ]
    return {
        "ollama_kv_cache_type": "q8_0",
        "ollama_flash_attention": True,
        "verification_method": "server startup/configuration log",
        "server_log": str(path.resolve()),
        "server_log_sha256_at_preflight": sha256_text(text),
        "matching_startup_lines": matching_lines[:8],
    }


def get_server_metadata(host: str, model: str, expected_digest: str) -> dict:
    version_response = requests.get(f"{host}/api/version", timeout=30)
    version_response.raise_for_status()
    tags_response = requests.get(f"{host}/api/tags", timeout=30)
    tags_response.raise_for_status()
    matches = [entry for entry in tags_response.json().get("models", [])
               if entry.get("name") == model or entry.get("model") == model]
    if len(matches) != 1:
        available = [entry.get("name") for entry in tags_response.json().get("models", [])]
        raise RuntimeError(f"exact model tag {model!r} not present on side server; available={available}")
    digest = matches[0].get("digest")
    if digest != expected_digest:
        raise RuntimeError(
            f"model digest mismatch for {model}: got {digest}, expected {expected_digest}"
        )
    return {
        "ollama_version": version_response.json().get("version"),
        "model_tag": model,
        "model_digest": digest,
        "model_details": matches[0].get("details"),
    }


def log_qwen_prompt(helper: Path, model: str, source: str, messages: list[dict]) -> str:
    prompt = json.dumps(messages, ensure_ascii=False, indent=2)
    completed = subprocess.run(
        [sys.executable, str(helper), "--model", model, "--source", source],
        input=prompt, text=True, capture_output=True
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"QWEN prompt logging failed; request not sent: {completed.stderr.strip()}"
        )
    return sha256_text(prompt)


def completed_cases(path: Path) -> set[str]:
    if not path.exists():
        return set()
    cases = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get("record_type") in {"generation", "error"}:
            cases.add(record.get("case_id"))
    return cases


def append_jsonl(path: Path, record: dict) -> None:
    """Append durably while tolerating an external replacement of the path."""
    with path.open("a", encoding="utf-8") as output:
        output.write(json.dumps(record) + "\n")
        output.flush()
        os.fsync(output.fileno())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lengths", type=int, nargs="+", default=[4000, 8000, 16000])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--expected-model-digest", default=EXPECTED_MODEL_DIGEST)
    ap.add_argument("--host", default="http://127.0.0.1:11434")
    ap.add_argument("--server-log", type=Path, required=True)
    ap.add_argument("--prompt-log-helper", type=Path, default=DEFAULT_PROMPT_LOG_HELPER)
    ap.add_argument("--num-ctx", type=int,
                    help="use this fixed context size instead of rounding to the smallest fitting KiB")
    ap.add_argument("--max-technical-retries", type=int, default=0,
                    help="retry a seed this many times after request/transport failures")
    ap.add_argument("--dry-run", action="store_true",
                    help="build and inspect documents without logging prompts or calling Ollama")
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
    server_config = verify_server_log(args.server_log)
    server_metadata = get_server_metadata(args.host, args.model, args.expected_model_digest)
    finished = completed_cases(args.out)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("a", encoding="utf-8") as log:
        for length in args.lengths:
            for seed in args.seeds:
                case_id = f"block_{length}_s{seed}" + ("_nonone" if args.no_none_option else "")
                if case_id in finished:
                    print(f"{case_id}: already has a terminal record; skipping", flush=True)
                    continue
                doc = build(items, length, tok, seed)
                filler_verification = inspect_filler(doc, items)
                if not filler_verification["continuous_blocks_verified"]:
                    raise RuntimeError(f"continuous filler verification failed for {case_id}")
                msgs = [dict(base[0]), {"role": "user", "content": base[1]["content"].replace(base_doc, doc)}]
                if args.no_none_option:
                    msgs[0]["content"] = msgs[0]["content"].replace(", or NONE.", ".")
                    msgs[1]["content"] = msgs[1]["content"].replace(" If there are no study items, answer NONE.", "")
                    assert "NONE" not in msgs[0]["content"] + msgs[1]["content"]
                ids = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)
                n_in = len(ids["input_ids"] if hasattr(ids, "keys") else ids)
                ctx = args.num_ctx or (-(-(n_in + NUM_PREDICT) // 1024) * 1024)
                if n_in + NUM_PREDICT > ctx:
                    raise RuntimeError(f"input plus reserved output does not fit num_ctx for {case_id}")
                system_content_tokens = len(tok.encode(msgs[0]["content"], add_special_tokens=False))
                user_content_tokens = len(tok.encode(msgs[1]["content"], add_special_tokens=False))
                user_instruction_text = msgs[1]["content"].replace(doc, "")
                user_instruction_tokens = len(tok.encode(user_instruction_text, add_special_tokens=False))
                chat_template_overhead_tokens = n_in - system_content_tokens - user_content_tokens
                options = {"num_ctx": ctx, "num_predict": NUM_PREDICT, "temperature": 0, "top_k": 1, "top_p": 1,
                           "min_p": 0, "repeat_penalty": 1, "seed": 20261103}
                cell = {
                    "run_id": run_id,
                    "model": args.model,
                    "model_digest": server_metadata["model_digest"],
                    "ollama_version": server_metadata["ollama_version"],
                    "case_id": case_id,
                    "requested_document_tokens": length,
                    "document_tokens": len(tok.encode(doc, add_special_tokens=False)),
                    "tokenizer_input_tokens": n_in,
                    "system_instruction_tokens": system_content_tokens,
                    "user_instruction_tokens_without_document": user_instruction_tokens,
                    "user_message_content_tokens": user_content_tokens,
                    "chat_template_overhead_tokens": chat_template_overhead_tokens,
                    "non_document_request_tokens": n_in - len(tok.encode(doc, add_special_tokens=False)),
                    "reserved_output_tokens": NUM_PREDICT,
                    "num_ctx": ctx,
                    "context_headroom_tokens": ctx - n_in,
                    "filler_seed": seed,
                    "model_sampling_seed": options["seed"],
                    "filler_verification": filler_verification,
                    "server_config": server_config,
                }
                print(
                    f"{case_id}: filler verified: {filler_verification['filler_block_count']} continuous blocks, "
                    f"{filler_verification['space_delimited_segments']} segments, doc={cell['document_tokens']} "
                    f"prompt={n_in}, ctx={ctx}", flush=True
                )
                if args.dry_run:
                    continue
                resp = None
                for attempt in range(1, args.max_technical_retries + 2):
                    prompt_sha256 = log_qwen_prompt(
                        args.prompt_log_helper, args.model,
                        f"tools/run_ollama_recall_block_filler.py:{case_id}:attempt{attempt}", msgs
                    )
                    swap_before = read_swapusage()
                    append_jsonl(args.out, {
                        **cell, "record_type": "request", "attempt": attempt,
                        "options": options, "messages": msgs,
                        "prompt_log_payload_sha256": prompt_sha256,
                        "swapusage_before_request": swap_before,
                    })
                    t0 = time.time()
                    try:
                        response = requests.post(f"{args.host}/api/chat", timeout=3600, json={
                            "model": args.model, "messages": msgs, "stream": False, "think": False,
                            "options": options, "keep_alive": "5m"})
                        response.raise_for_status()
                        resp = response.json()
                        break
                    except Exception as error:
                        rec = {
                            **cell, "record_type": "error", "attempt": attempt,
                            "will_retry": attempt <= args.max_technical_retries,
                            "error_type": type(error).__name__, "error": str(error),
                            "elapsed_seconds": round(time.time() - t0, 1),
                            "swapusage_after_request": read_swapusage(),
                        }
                        append_jsonl(args.out, rec)
                        print(f"{case_id}: request error on attempt {attempt}: {error}", flush=True)
                if resp is None:
                    continue
                raw = resp.get("message", {}).get("content", "")
                scoring = score_response(raw, items, doc, msgs)
                rec = {
                    **cell, "record_type": "generation", "raw_response": raw, **scoring,
                    "studied_recalled": scoring["distinct_studied_recalled"],
                    "prompt_eval_count": resp.get("prompt_eval_count"),
                    "eval_count": resp.get("eval_count"),
                    "done_reason": resp.get("done_reason"),
                    "elapsed_seconds": round(time.time() - t0, 1),
                    "complete_input_verified_no_truncation": resp.get("prompt_eval_count") == n_in,
                    "swapusage_after_request": read_swapusage(),
                }
                append_jsonl(args.out, rec)
                print(f"{cell['case_id']:<16} doc={cell['document_tokens']} prompt={rec['prompt_eval_count']}/{n_in} "
                      f"recalled={rec['studied_recalled']:>2}/15 in_order={rec['exact_15_in_order']} "
                      f"junk={len(rec['non_item_outputs'])} out={rec['eval_count']} {rec['done_reason']} | {raw[:120]!r}",
                      flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
