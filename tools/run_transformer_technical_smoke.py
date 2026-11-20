#!/usr/bin/env python3
"""Run exactly three local Ollama calls on one synthetic study document."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import requests
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.continuous_alphanumeric_documents import document_factory
from tools.score_transformer_responses import score_files, write_jsonl


OUT = ROOT / "output/transformer_experiment_preparation_2026-11-19/smoke"
FIXTURE = ROOT / "tests/fixtures/qwen_smoke_synthetic.json"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
TOKENIZER_REVISION = "cdbee75f17c01a7cc42f958dc650907174af0554"
TOKENIZER_DIR = (
    Path.home()
    / ".cache/huggingface/hub/models--Qwen--Qwen3-4B-Instruct-2507/snapshots"
    / TOKENIZER_REVISION
)
HOST = "http://127.0.0.1:11434"


class NativeTokenizer:
    def __init__(self, path: Path):
        self.tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))

    def encode(self, text, add_special_tokens=False):
        return self.tokenizer.encode(text, add_special_tokens=add_special_tokens).ids

    def decode(self, ids, skip_special_tokens=False, clean_up_tokenization_spaces=False):
        del clean_up_tokenization_spaces
        return self.tokenizer.decode(ids, skip_special_tokens=skip_special_tokens)

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        encoded = self.tokenizer.encode(text, add_special_tokens=add_special_tokens)
        result = {"input_ids": encoded.ids}
        if return_offsets_mapping:
            result["offset_mapping"] = encoded.offsets
        return result


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def log_prompt(messages: list[dict], case_id: str) -> None:
    exact = json.dumps(messages, ensure_ascii=False, indent=2)
    command = [
        str(ROOT / ".venv/bin/python"),
        str(ROOT / "scripts/log_qwen_prompt.py"),
        "--model",
        MODEL,
        "--source",
        f"run_transformer_technical_smoke.py:{case_id}",
    ]
    subprocess.run(command, input=exact, text=True, check=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if not (TOKENIZER_DIR / "tokenizer.json").is_file():
        raise FileNotFoundError(f"Missing local tokenizer: {TOKENIZER_DIR}")
    version = requests.get(f"{HOST}/api/version", timeout=5).json()
    tags = requests.get(f"{HOST}/api/tags", timeout=5).json()["models"]
    model_row = next(row for row in tags if row["name"] == MODEL)

    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))["lists"][0]
    words = fixture["studied_words"]
    tokenizer = NativeTokenizer(TOKENIZER_DIR)
    record = document_factory(words, "full_list", 512, tokenizer)(2026112001)
    document = record["document"]
    if len(tokenizer.encode(document, add_special_tokens=False)) != 512:
        raise ValueError("Synthetic smoke document is not exactly 512 tokens")
    if fixture["critical_lure"].casefold() in document.casefold().split():
        raise ValueError("Synthetic absent probe leaked into smoke document")

    recall_messages = [
        {
            "role": "system",
            "content": "Return only a comma-separated list of studied English words, or NONE. Do not explain.",
        },
        {
            "role": "user",
            "content": (
                "Study the document between the markers. Alphanumeric filler is not a study item.\n\n"
                f"STUDY_DOCUMENT_START\n{document}\nSTUDY_DOCUMENT_END\n\n"
                "List every studied English word in order, separated by commas."
            ),
        },
    ]
    cases = [
        {
            "case_id": "synthetic-copper-garden-recall",
            "task": "recall",
            "probe_type": "recall",
            "probe": None,
            "messages": recall_messages,
            "expected_label": None,
            "max_new_tokens": 128,
        }
    ]
    for probe_type, probe, expected in (
        ("studied_target", words[7], "Yes"),
        ("critical_lure", fixture["critical_lure"], "No"),
    ):
        messages = [
            {
                "role": "system",
                "content": "Answer with exactly Yes, No, or Unknown. Do not explain.",
            },
            {
                "role": "user",
                "content": (
                    "A study document appears between the markers.\n\n"
                    f"STUDY_DOCUMENT_START\n{document}\nSTUDY_DOCUMENT_END\n\n"
                    f"Was the exact word {probe!r} studied?"
                ),
            },
        ]
        cases.append(
            {
                "case_id": f"synthetic-copper-garden-{probe_type}",
                "task": "recognition",
                "probe_type": probe_type,
                "probe": probe,
                "messages": messages,
                "expected_label": expected,
                "max_new_tokens": 8,
            }
        )

    document_path = OUT / "synthetic-copper-garden-512.txt"
    document_path.write_text(document, encoding="utf-8")
    document_sha = sha256_text(document)
    requests_rows = []
    responses = []
    raw_records = []
    run_id = datetime.now().astimezone().isoformat(timespec="seconds")
    options_base = {
        "num_ctx": 4096,
        "temperature": 0,
        "top_k": 1,
        "top_p": 1,
        "min_p": 0,
        "repeat_penalty": 1,
        "seed": 2026112001,
    }
    for case in cases:
        call_id = case["case_id"]
        request_row = {
            "call_id": call_id,
            "document_id": "synthetic-copper-garden-512-r01",
            "document_path": str(document_path.relative_to(ROOT)),
            "document_sha256": document_sha,
            "list_id": fixture["fixture_id"],
            "condition": "full_list",
            "document_tokens": 512,
            "repetition": 1,
            "seed": 2026112001,
            "task": case["task"],
            "probe_type": case["probe_type"],
            "probe": case["probe"],
            "critical_lure": fixture["critical_lure"],
            "answer_key": {
                "recognition_label": case["expected_label"],
                "recall_items": words if case["task"] == "recall" else None,
                "allowed_recognition_labels": ["Yes", "No", "Unknown"],
            },
            "messages": case["messages"],
        }
        requests_rows.append(request_row)
        options = {**options_base, "num_predict": case["max_new_tokens"]}
        payload = {
            "model": MODEL,
            "messages": case["messages"],
            "stream": False,
            "think": False,
            "options": options,
            "keep_alive": "5m",
        }
        log_prompt(case["messages"], call_id)
        started = time.monotonic()
        response = requests.post(f"{HOST}/api/chat", json=payload, timeout=600).json()
        elapsed = round(time.monotonic() - started, 3)
        error = response.get("error")
        raw = response.get("message", {}).get("content")
        responses.append(
            {
                "call_id": call_id,
                "status": "failed" if error else "completed",
                "raw_response": raw,
                "error": error,
            }
        )
        raw_records.append(
            {
                "run_id": run_id,
                "case_id": call_id,
                "model": MODEL,
                "model_digest": model_row.get("digest"),
                "ollama_version": version.get("version"),
                "tokenizer_revision": TOKENIZER_REVISION,
                "document_tokens": 512,
                "prompt_eval_count": response.get("prompt_eval_count"),
                "eval_count": response.get("eval_count"),
                "done_reason": response.get("done_reason"),
                "elapsed_seconds": elapsed,
                "options": options,
                "raw_response": raw,
                "error": error,
            }
        )
        print(
            f"{call_id}: prompt={response.get('prompt_eval_count')} output={response.get('eval_count')} "
            f"done={response.get('done_reason')} {elapsed}s raw={raw!r}",
            flush=True,
        )

    requests_path = OUT / "requests.jsonl"
    responses_path = OUT / "responses.jsonl"
    write_jsonl(requests_path, requests_rows)
    write_jsonl(responses_path, responses)
    write_jsonl(OUT / "raw_runtime_records.jsonl", raw_records)
    scored, summary = score_files(requests_path, responses_path)
    write_jsonl(OUT / "scored.jsonl", scored)
    (OUT / "summary.json").write_text(
        json.dumps(
            {
                "pipeline_execution": "PASS" if not any(r["error"] for r in raw_records) else "FAIL",
                "model_correctness": summary,
                "runtime": {
                    "model": MODEL,
                    "model_digest": model_row.get("digest"),
                    "ollama_version": version.get("version"),
                    "tokenizer_revision": TOKENIZER_REVISION,
                    "calls": 3,
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
