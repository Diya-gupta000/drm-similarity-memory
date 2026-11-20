#!/usr/bin/env python3
"""Build and verify synthetic long-context retrieval-control documents.

This module is deliberately local-only.  It loads the pinned tokenizer and chat
template already used by the NVIDIA tagged-retrieval pilots, but it contains no
HTTP client and cannot send inference requests.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import random
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "experiments/long_context_retrieval_controls.json"
DEFAULT_OUTPUT = ROOT / "output/long_context_retrieval_controls_2026-11-16"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def load_config(path: Path = DEFAULT_CONFIG) -> dict[str, Any]:
    config = json.loads(path.read_text(encoding="utf-8"))
    validate_config(config)
    return config


def validate_config(config: dict[str, Any]) -> None:
    documents = config["documents"]
    model = config["model"]
    present = documents["present_literal"]
    absent = documents["absent_literal"]
    targets = documents["target_positions"]
    total = documents["total_document_tokens"]
    if config["status"] != "synthetic_local_control_design_no_inference":
        raise ValueError("configuration must remain explicitly local-only")
    if not present or not absent or present == absent:
        raise ValueError("present and absent literals must be distinct nonempty strings")
    if len(present.encode("utf-8")) != len(absent.encode("utf-8")):
        raise ValueError("matched target literals must have equal UTF-8 byte length")
    if not targets or sorted(set(targets)) != targets or targets[0] < 0:
        raise ValueError("target positions must be sorted unique nonnegative integers")
    if any(type(value) is not int for value in targets + [total]):
        raise ValueError("document positions and length must be integers")
    if total >= model["context_window_tokens"]:
        raise ValueError("document must leave room for instructions and output")
    if total - targets[-1] < documents["minimum_tokens_after_target_span"]:
        raise ValueError("deepest target lacks the configured trailing margin")
    suffix = config["request"]["user_suffix"]
    if suffix.count(present) != 1 or absent in suffix:
        raise ValueError("the matched retrieval query must name only the present literal")


def verify_tokenizer_assets(config: dict[str, Any]) -> dict[str, str]:
    folder = ROOT / config["tokenizer"]["directory"]
    observed: dict[str, str] = {}
    for name, expected in config["tokenizer"]["files"].items():
        path = folder / name
        if not path.is_file():
            raise FileNotFoundError(f"missing pinned tokenizer asset: {path}")
        digest = sha256_bytes(path.read_bytes())
        if digest != expected:
            raise ValueError(f"tokenizer asset checksum mismatch: {name}")
        observed[name] = digest
    return observed


def load_tokenizer(config: dict[str, Any]):
    from tokenizers import Tokenizer
    from jinja2.sandbox import ImmutableSandboxedEnvironment

    verify_tokenizer_assets(config)
    folder = ROOT / config["tokenizer"]["directory"]
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (folder / "chat_template.jinja").read_text(encoding="utf-8")
    )
    return tokenizer, template


def deterministic_filler(length: int, seed: int, alphabet: str) -> str:
    """Return the repository-style seeded continuous filler stream."""
    if length < 1 or not alphabet:
        raise ValueError("filler length and alphabet must be positive")
    rng = random.Random(seed)
    return "".join(rng.choice(alphabet) for _ in range(length))


def token_indices_overlapping(offsets: list[tuple[int, int]], start: int, end: int) -> list[int]:
    indices = [index for index, (left, right) in enumerate(offsets)
               if right > start and left < end]
    if not indices:
        raise ValueError("target literal has no overlapping tokens")
    return indices


def target_metrics(document: str, literal: str, tokenizer) -> dict[str, Any]:
    if document.count(literal) != 1:
        raise ValueError("target literal must occur exactly once for offset measurement")
    encoding = tokenizer.encode(document, add_special_tokens=False)
    start = document.index(literal)
    indices = token_indices_overlapping(encoding.offsets, start, start + len(literal))
    first, last = indices[0], indices[-1]
    return {
        "document_tokens": len(encoding.ids),
        "target_character_offset": start,
        "target_first_token": first,
        "target_last_token": last,
        "target_span_tokens": last - first + 1,
        "tokens_before_target": first,
        "tokens_after_target_span": len(encoding.ids) - last - 1,
        "tokens_after_target_start": len(encoding.ids) - first - 1,
        "target_token_ids": encoding.ids[first:last + 1],
        "target_tokens": encoding.tokens[first:last + 1],
    }


def make_messages(document: str, config: dict[str, Any]) -> list[dict[str, str]]:
    request = config["request"]
    return [
        {"role": "system", "content": request["system_message"]},
        {"role": "user", "content": request["user_prefix"] + document + request["user_suffix"]},
    ]


def make_payload(document: str, config: dict[str, Any]) -> dict[str, Any]:
    request = config["request"]
    model = config["model"]
    return {
        "model": model["identifier"],
        "messages": make_messages(document, config),
        "temperature": request["temperature"],
        "top_p": request["top_p"],
        "seed": request["seed"],
        "max_tokens": model["output_reserve_tokens"],
        "stream": request["stream"],
        "chat_template_kwargs": {"enable_thinking": model["reasoning_enabled"]},
    }


def render_payload(payload: dict[str, Any], tokenizer, template) -> tuple[str, int, int]:
    rendered = template.render(
        messages=payload["messages"], add_generation_prompt=True,
        enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>",
    )
    full_tokens = len(tokenizer.encode(rendered, add_special_tokens=False).ids)
    content_tokens = sum(
        len(tokenizer.encode(message["content"], add_special_tokens=False).ids)
        for message in payload["messages"]
    )
    return rendered, full_tokens, content_tokens


def build_pair(position: int, filler: str, config: dict[str, Any], tokenizer, template) -> dict[str, Any]:
    documents = config["documents"]
    present_literal = documents["present_literal"]
    absent_literal = documents["absent_literal"]
    total = documents["total_document_tokens"]

    # With this pinned tokenizer each digit is one token.  The matched literal
    # occupies 15 tokens and its following separator occupies one.  Construct
    # from the complete shared filler, then prove all counts on full documents.
    positive = filler[:position] + " " + present_literal + " " + filler[position:]
    negative = filler[:position] + " " + absent_literal + " " + filler[position:]
    positive_metrics = target_metrics(positive, present_literal, tokenizer)
    negative_metrics = target_metrics(negative, absent_literal, tokenizer)

    for label, document, metrics in [
        ("present", positive, positive_metrics), ("absent", negative, negative_metrics)
    ]:
        if metrics["document_tokens"] != total:
            raise ValueError(f"{label} document has {metrics['document_tokens']} tokens, expected {total}")
        if metrics["target_first_token"] != position:
            raise ValueError(f"{label} target is at {metrics['target_first_token']}, expected {position}")
    if positive.count(present_literal) != 1 or negative.count(present_literal) != 0:
        raise ValueError("marker occurrence control failed")
    if positive.count(absent_literal) != 0 or negative.count(absent_literal) != 1:
        raise ValueError("matched absent-literal control failed")
    if positive[:positive.index(present_literal)] != negative[:negative.index(absent_literal)]:
        raise ValueError("prefix filler differs within control pair")
    if positive[positive.index(present_literal) + len(present_literal):] != negative[
        negative.index(absent_literal) + len(absent_literal):
    ]:
        raise ValueError("suffix filler differs within control pair")
    if len(positive.encode("utf-8")) != len(negative.encode("utf-8")):
        raise ValueError("matched control documents differ in byte length")
    if positive_metrics["target_span_tokens"] != negative_metrics["target_span_tokens"]:
        raise ValueError("matched target spans have different token lengths")

    pair: dict[str, Any] = {
        "position": position,
        "documents": {"present": positive, "absent": negative},
        "conditions": {},
        "pair_checks": {
            "literal_byte_lengths_equal": len(present_literal.encode("utf-8")) == len(absent_literal.encode("utf-8")),
            "document_byte_lengths_equal": len(positive.encode("utf-8")) == len(negative.encode("utf-8")),
            "filler_prefix_identical": True,
            "filler_suffix_identical": True,
            "target_span_token_counts_equal": True,
            "retrieval_query_identical": True,
        },
    }
    query = config["request"]["user_suffix"]
    for condition, document, literal, metrics in [
        ("present", positive, present_literal, positive_metrics),
        ("absent", negative, absent_literal, negative_metrics),
    ]:
        payload = make_payload(document, config)
        rendered, full_tokens, content_tokens = render_payload(payload, tokenizer, template)
        reserve = config["model"]["output_reserve_tokens"]
        context = config["model"]["context_window_tokens"]
        pair["conditions"][condition] = {
            "document": document,
            "payload": payload,
            "literal": literal,
            "metrics": metrics,
            "document_sha256": sha256_text(document),
            "payload_sha256": sha256_text(canonical_json(payload)),
            "rendered_prompt_sha256": sha256_text(rendered),
            "document_utf8_bytes": len(document.encode("utf-8")),
            "request_json_utf8_bytes": len(canonical_json(payload).encode("utf-8")),
            "message_content_tokens": content_tokens,
            "instructions_query_and_boundaries_tokens": content_tokens - total,
            "chat_template_overhead_tokens": full_tokens - content_tokens,
            "full_request_input_tokens_local": full_tokens,
            "provider_reported_input_tokens": None,
            "reserved_output_tokens": reserve,
            "context_headroom_tokens": context - full_tokens - reserve,
            "local_context_fit": full_tokens + reserve <= context,
            "marker_occurrences_in_document": document.count(present_literal),
            "matched_absent_literal_occurrences_in_document": document.count(absent_literal),
            "retrieval_query_sha256": sha256_text(query),
        }
    return pair


def metadata_for_pair(pair: dict[str, Any]) -> dict[str, Any]:
    result = {key: value for key, value in pair.items() if key != "documents"}
    result["conditions"] = {}
    for condition, record in pair["conditions"].items():
        result["conditions"][condition] = {
            key: value for key, value in record.items() if key not in {"document", "payload"}
        }
    return result


def build_all(config: dict[str, Any], tokenizer, template) -> tuple[str, list[dict[str, Any]]]:
    documents = config["documents"]
    # Full documents contain the filler plus 15 target tokens and one trailing
    # separator token under the pinned tokenizer.  The full-token checks below
    # make this construction assumption fail closed if assets ever change.
    filler_length = documents["total_document_tokens"] - 16
    filler = deterministic_filler(filler_length, documents["seed"], documents["filler_alphabet"])
    if not re.fullmatch("[0-9]+", filler):
        raise ValueError("filler must be one continuous digit stream")
    pairs = [build_pair(position, filler, config, tokenizer, template)
             for position in documents["target_positions"]]
    return filler, pairs


def write_report(path: Path, manifest: dict[str, Any]) -> None:
    rows = []
    hash_rows = []
    for pair in manifest["pairs"]:
        present = pair["conditions"]["present"]
        absent = pair["conditions"]["absent"]
        metrics = present["metrics"]
        status = "LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING" if present["local_context_fit"] and absent["local_context_fit"] else "FAIL"
        rows.append(
            f"| {pair['position']:,} | {present['metrics']['document_tokens']:,} | "
            f"{metrics['tokens_before_target']:,} | {metrics['target_span_tokens']} | "
            f"{metrics['tokens_after_target_span']:,} | {present['marker_occurrences_in_document']}/{absent['marker_occurrences_in_document']} | "
            f"{present['full_request_input_tokens_local']:,}/{absent['full_request_input_tokens_local']:,} | "
            f"{present['reserved_output_tokens']} | {present['context_headroom_tokens']:,}/{absent['context_headroom_tokens']:,} | {status} |"
        )
        hash_rows.append(
            f"| {pair['position']:,} | `{present['document_sha256']}` | `{absent['document_sha256']}` |"
        )
    request_count = len(manifest["pairs"]) * 2
    pricing = manifest["pricing_estimate"]
    text = "\n".join([
        "# Long-context retrieval-control validation", "",
        f"Checked {manifest['checked_date']} with no inference request. Offsets use decimal K, so the four targets are 128,000, 256,000, 512,000 and 768,000. They are zero-based document-relative indices of the first complete-document token overlapping the target literal's first character.", "",
        "## Validation", "",
        "| Target | Document tokens | Before | Target span | After span | Marker count +/− | Local request tokens +/− | Output reserve | Headroom +/− | Status |",
        "|---:|---:|---:|---:|---:|:---:|:---:|---:|:---:|---|",
        *rows, "",
        "The present document contains `ZXQMARKER314159ZXQ` exactly once; the absent document contains it zero times and substitutes the equal-byte-length, equal-token-length literal `ZXQABSENT314159ZXQ`. Within every pair the digit filler before and after the target is byte-identical, the document byte length is equal, and the retrieval query is identical. The same seeded filler stream is reused at all four positions. `After span` excludes the target span itself.", "",
        "## Document hashes", "",
        "| Target | Present SHA-256 | Absent SHA-256 |", "|---:|---|---|", *hash_rows, "",
        "## Compatibility evidence", "",
        f"The authoritative repository protocol names `Qwen/Qwen2.5-0.5B-Instruct`, leaves the experimental model/tokenizer revision unresolved, and specifies no API endpoint. Its technical smoke test pins tokenizer revision `7ae557604adf67be50417f59c2c2f167def9a775`, but that is explicitly not a frozen experimental choice. The [official Qwen model card]({manifest['compatibility_evidence']['protocol_qwen_model_card']}) documents a 32,768-token full context and 8,192-token generation limit. Consequently all four requested positions are **incompatible with the protocol model**, and API compatibility and pricing for the actual experiment remain pending a new approved long-context target.", "",
        f"For local construction only, this package assumes the repository's implemented retrieval stack: `{manifest['model']['identifier']}` at `{manifest['model']['endpoint']}` with the pinned tokenizer `{manifest['tokenizer']['identifier']}@{manifest['tokenizer']['revision']}`. The [official NVIDIA model page]({manifest['compatibility_evidence']['model_page']}) and [model card]({manifest['compatibility_evidence']['model_card']}) advertise up to 1M context. The [official endpoint reference]({manifest['compatibility_evidence']['api_reference']}) documents the exact chat-completions endpoint and a 1–32,768 `max_tokens` range. The local 256-token reserve is inside that output limit.", "",
        "The pinned NVIDIA tokenizer configuration itself records `model_max_length=262144`, while the current model page advertises 1M. Raw local tokenization succeeds beyond that metadata value, but only a live endpoint request can establish hosted acceptance and provider/local count parity. NVIDIA does not publish a numeric JSON request-body limit for this endpoint in the cited reference. Therefore every row is `LOCAL PASS / ASSUMED NVIDIA HOSTED PENDING`, not a claim that the protocol selected NVIDIA or that a 900K request was accepted.", "",
        "## Cost", "",
        f"These dollar figures are conditional on the assumed NVIDIA target, not the unresolved protocol target. The [NVIDIA NIM FAQ]({manifest['compatibility_evidence']['pricing_faq']}) says Developer Program members have free hosted endpoint access for prototyping; the [trial terms]({manifest['compatibility_evidence']['trial_terms']}) make that access limited and non-production. At that hosted prototype rate, direct uncached token charges are **${pricing['per_request_usd']:.2f} per request**, **${pricing['per_pair_usd']:.2f} per control pair**, and **${pricing['all_pairs_usd']:.2f} for {request_count} requests**. This assumes at most 256 output tokens per request; provider-reported usage is unavailable because no request was sent.", "",
        "No prompt-cache feature or cached-token rate is documented for this endpoint, so there is no supported cached-price scenario. NVIDIA's production NIM pricing is GPU/license based rather than a published per-token rate; a production per-request estimate needs deployment hardware, throughput and utilization and remains pending.", "",
        "## Reproduce", "",
        "```bash",
        ".venv/bin/python tools/prepare_long_context_retrieval_controls.py prepare",
        ".venv/bin/python tools/prepare_long_context_retrieval_controls.py verify",
        "```", "",
        "`prepare` regenerates every document twice in memory and requires identical bytes and hashes before writing artifacts. `verify` reconstructs every document and payload from the pinned configuration, seed and tokenizer, then compares all saved bytes and metadata. Neither command has an inference or network path.", "",
    ])
    path.write_text(text, encoding="utf-8")


def prepare(config_path: Path, output: Path) -> None:
    if output.exists():
        verify(config_path, output)
        print(f"Existing output is already a byte-identical verified build: {output}")
        return
    config = load_config(config_path)
    tokenizer, template = load_tokenizer(config)
    filler, pairs = build_all(config, tokenizer, template)
    # Independent same-process regeneration proves deterministic bytes before
    # artifacts are emitted.  verify() later repeats this in a fresh process.
    repeat_filler, repeat_pairs = build_all(config, tokenizer, template)
    if filler != repeat_filler:
        raise ValueError("filler regeneration is not byte-identical")
    for first, second in zip(pairs, repeat_pairs):
        for condition in ["present", "absent"]:
            if first["documents"][condition] != second["documents"][condition]:
                raise ValueError("document regeneration is not byte-identical")
            if first["conditions"][condition]["document_sha256"] != second["conditions"][condition]["document_sha256"]:
                raise ValueError("document regeneration hash mismatch")

    with tempfile.TemporaryDirectory(prefix="long-context-controls-", dir=output.parent) as temporary:
        stage = Path(temporary)
        (stage / "documents").mkdir(parents=True)
        (stage / "requests").mkdir()
        for pair in pairs:
            for condition in ["present", "absent"]:
                stem = f"{pair['position']}-{condition}"
                (stage / "documents" / f"{stem}.txt").write_text(
                    pair["documents"][condition], encoding="utf-8"
                )
                (stage / "requests" / f"{stem}.json").write_text(
                    json.dumps(pair["conditions"][condition]["payload"], indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
        manifest = {
            "status": "LOCAL VALIDATION ONLY; NO INFERENCE REQUEST SENT",
            "checked_date": config["compatibility_evidence"]["checked_date"],
            "config_path": str(config_path.relative_to(ROOT)),
            "config_sha256": sha256_bytes(config_path.read_bytes()),
            "generator_path": str(Path(__file__).resolve().relative_to(ROOT)),
            "generator_sha256": sha256_bytes(Path(__file__).read_bytes()),
            "python_version": platform.python_version(),
            "dependency_versions": {
                name: importlib.metadata.version(name) for name in ["tokenizers", "jinja2"]
            },
            "model": config["model"],
            "selection_basis": config["selection_basis"],
            "protocol_target_audit": config["protocol_target_audit"],
            "tokenizer": config["tokenizer"],
            "tokenizer_asset_sha256": verify_tokenizer_assets(config),
            "documents": config["documents"],
            "filler_sha256": sha256_text(filler),
            "filler_utf8_bytes": len(filler.encode("utf-8")),
            "same_process_regeneration_byte_identical": True,
            "compatibility_evidence": config["compatibility_evidence"],
            "pricing": config["pricing"],
            "pricing_estimate": {
                "request_count": len(pairs) * 2,
                "assumed_max_output_tokens_per_request": config["model"]["output_reserve_tokens"],
                "per_request_usd": 0.0,
                "per_pair_usd": 0.0,
                "all_pairs_usd": 0.0,
                "cached_scenario": None,
                "cached_scenario_reason": "No documented hosted prompt-cache support or cached-token rate.",
            },
            "pairs": [metadata_for_pair(pair) for pair in pairs],
        }
        (stage / "manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        write_report(stage / "report.md", manifest)
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(stage), str(output))
    print(f"Prepared and locally validated {len(pairs) * 2} documents in {output}")


def verify(config_path: Path, output: Path) -> None:
    config = load_config(config_path)
    tokenizer, template = load_tokenizer(config)
    saved = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    filler, pairs = build_all(config, tokenizer, template)
    if saved["config_sha256"] != sha256_bytes(config_path.read_bytes()):
        raise ValueError("saved configuration hash differs")
    if saved["filler_sha256"] != sha256_text(filler):
        raise ValueError("saved filler hash differs")
    rebuilt = [metadata_for_pair(pair) for pair in pairs]
    if rebuilt != saved["pairs"]:
        raise ValueError("saved validation metadata differs from reconstruction")
    for pair in pairs:
        for condition in ["present", "absent"]:
            stem = f"{pair['position']}-{condition}"
            document = (output / "documents" / f"{stem}.txt").read_text(encoding="utf-8")
            request = json.loads((output / "requests" / f"{stem}.json").read_text(encoding="utf-8"))
            if document != pair["documents"][condition]:
                raise ValueError(f"saved document differs: {stem}")
            if request != pair["conditions"][condition]["payload"]:
                raise ValueError(f"saved request differs: {stem}")
    print(f"Verified byte-identical reconstruction of {len(pairs) * 2} documents; no inference sent")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "verify"])
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    config_path = args.config.resolve()
    output = args.output.resolve()
    if args.command == "prepare":
        prepare(config_path, output)
    else:
        verify(config_path, output)


if __name__ == "__main__":
    main()
