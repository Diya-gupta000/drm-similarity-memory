#!/usr/bin/env python3
"""Offline assessment and material verification for gate policy v1.0.1."""
import argparse
import json
from pathlib import Path

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

from collector_v1 import CONFIG, HERE, gate_inputs, sha, recall, recognition

AMENDMENT_SHA = "49d8e00cb4deb507e1f4a98807628291e934967009cf54c05d4001112b0bf70b"


def assess(slot, response, finish):
    """Return behavioral diagnostics after the technical response checks pass."""
    if finish["http_status"] != 200 or finish["transport"] is not None:
        raise ValueError("HTTP or transport failure")
    headers = finish["headers"]
    if (headers.get("x-truncated", "").lower() in ("1", "true", "yes")
            or headers.get("x-truncation-warning") or "truncat" in headers.get("warning", "").lower()):
        raise ValueError("Input truncation signal")
    body = json.loads(response)
    choice, = body["choices"]
    usage = body["usage"]
    reason, text = choice["finish_reason"], choice["message"]["content"]
    prompt, completion = usage["prompt_tokens"], usage["completion_tokens"]
    if body["model"] != CONFIG["model"] or finish["model"] != body["model"]:
        raise ValueError("Model mismatch")
    if type(prompt) is not int or prompt != slot["prompt_tokens"]:
        raise ValueError("Prompt token mismatch")
    if (type(completion) is not int or not 0 <= completion <= slot["max_output_tokens"]
            or ("total_tokens" in usage and usage["total_tokens"] != prompt + completion)):
        raise ValueError("Invalid completion or total token count")
    if reason not in ("stop", "length") or not isinstance(text, str):
        raise ValueError("Incompatible completion")
    if finish["usage"] != usage or finish["finish_reason"] != reason:
        raise ValueError("Response and journal metadata disagree")
    expected = slot["expected"]
    if expected == "YES":
        return recognition(text, reason)
    return recall(text, expected.split(", "), "absentlure", "absentfoil", reason)


def prepare(materials, original):
    amendment = HERE / "gate_acceptance_amendment_v1.0.1.md"
    if sha(amendment.read_bytes()) != AMENDMENT_SHA:
        raise ValueError("Finalized amendment digest mismatch")
    slots, payloads = gate_inputs(materials)
    tokenizer_dir = materials / "_tokenizer"
    for name, digest in CONFIG["tokenizer"]["files"].items():
        assert sha((tokenizer_dir / name).read_bytes()) == digest, name
    tokenizer = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    environment = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
    template = environment.from_string((tokenizer_dir / "chat_template.jinja").read_text())
    for slot in slots:
        payload = json.loads(payloads[slot["call_id"]])
        rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                                   enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
        assert sha(rendered.encode()) == slot["rendered_prompt_sha256"]
        assert len(tokenizer.encode(rendered, add_special_tokens=False).ids) == slot["prompt_tokens"]

    journal = (original / "attempts.jsonl").read_bytes()
    validation = (original / "validation_receipt.json").read_bytes()
    assert sha(journal) == "bd32d22f0bd4f9b317aa6385e7d52278041b827d4b0ca268cb42e58e80d37259"
    assert sha(validation) == "943f4a9843bddd9f03f52b914a2dc3b633263c6455add84d8dfac06d5db4e1e9"
    start, finish = map(json.loads, journal.splitlines())
    old, *remaining = json.loads(validation)["gates"]
    slot = slots[0]
    assert start["event"] == "start" and finish["event"] == "finish"
    assert start["call_id"] == finish["call_id"] == old["call_id"] == slot["call_id"]
    assert start["attempt"] == finish["attempt"] == 1
    assert old["status"] == "failed_exact_recall" and finish["classification"] == "gate_failed"
    assert all(row["status"] == "not_dispatched" for row in remaining)
    assert [row["call_id"] for row in remaining] == [row["call_id"] for row in slots[1:]]
    request = (original / start["request"]).read_bytes()
    response = (original / finish["response"]).read_bytes()
    assert request == payloads[slot["call_id"]]
    assert sha(request) == start["payload_sha256"] == old["request_sha256"]
    assert sha(response) == finish["response_sha256"] == old["response_sha256"]
    diagnostics = assess(slot, response, finish)
    pending = [dict(call_id=row["call_id"], payload_sha256=row["payload_sha256"],
                    prompt_tokens=row["prompt_tokens"], max_output_tokens=row["max_output_tokens"])
               for row in slots[1:]]
    return dict(amendment_sha256=AMENDMENT_SHA, parent="asi-nvidia-drm-v1.0.0",
                historical_gate=slot["call_id"], historical_verdict="FAILED",
                amended_historical_technical_assessment="PASS", diagnostics=diagnostics,
                original_journal_sha256=sha(journal), original_receipt_sha256=sha(validation),
                request_sha256=sha(request), response_sha256=sha(response),
                remaining_slots=pending, live_requests=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("materials", type=Path)
    parser.add_argument("original_archive", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    result = prepare(args.materials, args.original_archive)
    with args.receipt.open("x") as file:
        json.dump(result, file, indent=2)
        file.write("\n")
