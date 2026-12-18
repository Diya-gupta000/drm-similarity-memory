"""Reconstruct and verify requests locally. This module has no network transport."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from collector import PROTOCOL, load_trials, payload_hash, read_rows

sys.path.insert(0, str(PROTOCOL))
import validate_controls as baseline

MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
ENDPOINT = "https://integrate.api.nvidia.com/v1/chat/completions"
SETTINGS = dict(temperature=0.0, top_p=1.0, seed=20261103, max_tokens=8, stream=False,
                chat_template_kwargs={"enable_thinking": False})
REVIEW = PROTOCOL / "final_review_2026-11-18"


def make_request(document, label):
    return dict(SETTINGS, model=MODEL, messages=[
        {"role": "system", "content": baseline.SYSTEM},
        {"role": "user", "content": baseline.USER.format(document=document, label=label)},
    ])


def baseline_requests(documents_dir):
    docs = {row["document_id"]: row for row in read_rows("document_manifest.csv")}
    trials = {trial.trial_id: trial for trial in load_trials()}
    validated = {}
    for key, row in docs.items():
        raw = (documents_dir / f"{key}.txt").read_bytes()
        if baseline.sha(raw) != row["document_sha256"]:
            raise ValueError(f"Document hash mismatch for {key}")
        validated[key] = raw.decode()
    for row in read_rows("proposed_trials.csv"):
        trial = trials[row["call_id"]]
        payload = make_request(validated[row["document_id"]], row["query_label"])
        if payload_hash(payload) != trial.payload_hash:
            raise ValueError(f"Payload hash mismatch for {trial.trial_id}")
        yield trial, payload


def build_probes(output):
    root = PROTOCOL.parents[1]
    config = baseline.load(root / "results/nvidia_128k_matched_recall_recognition/configuration.json")
    if (config["model"], config["endpoint"], config["recognition_decoding"]) != (MODEL, ENDPOINT, SETTINGS):
        raise ValueError("Archived configuration drift")
    specs = baseline.load(REVIEW / "validation_receipt.json")["smoke_probes_not_sent"]
    candidate = next(row for row in read_rows("candidates.csv") if row["candidate_id"] == "RC-07")
    output.mkdir()
    receipt = []
    with tempfile.TemporaryDirectory() as scratch:
        tokenizer, template = baseline.load_tokenizer(root, config, Path(scratch))
        for size, spec in zip((128000, 512000), specs, strict=True):
            document, _ = baseline.build(tokenizer, size, size // 2,
                                         baseline.digit_stream(901, "left", size),
                                         baseline.digit_stream(901, "right", size), candidate)
            payload = make_request(document, candidate["label"])
            rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                                       enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
            actual = dict(probe_id=f"tech-{size}-p50-s901", document_sha256=baseline.sha(document),
                          payload_sha256=payload_hash(payload), rendered_sha256=baseline.sha(rendered),
                          prompt_tokens=len(tokenizer.encode(rendered, add_special_tokens=False).ids))
            if actual != spec:
                raise ValueError(f"Probe drift for {size}")
            (output / f"{actual['probe_id']}.json").write_text(json.dumps(payload, sort_keys=True))
            receipt.append(actual)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe_directory", type=Path, help="New directory for two unsent payloads")
    parser.add_argument("--baseline-documents", type=Path, help="Locally materialized frozen documents")
    args = parser.parse_args()
    planned = 0
    if args.baseline_documents:
        planned = sum(1 for _ in baseline_requests(args.baseline_documents))
    print(json.dumps({"baseline_payloads_verified": planned,
                      "endpoint": ENDPOINT, "model": MODEL, "frozen_settings": SETTINGS,
                      "probes_verified": build_probes(args.probe_directory),
                      "network_calls": 0}, indent=2))
