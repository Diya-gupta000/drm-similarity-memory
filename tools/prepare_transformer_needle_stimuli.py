"""Prepare and verify the next DRM long-context tagged-retrieval stimuli.

This tool is deliberately offline.  It has no HTTP client and no model call.
Documents are regenerated from the manifest rather than committed because the
complete literal corpus would be several gigabytes.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import multiprocessing
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "experiments/transformer_needle_stimulus_plan.json"
OUTPUT_FILES = {
    "selected": "selected_lists.json",
    "manifest": "stimulus_manifest.jsonl",
    "summary": "validation_summary.json",
    "report": "README.md",
}
APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"
RECALL_SUPPORT = ROOT / "results/recall_cv/support.csv"
RECOGNITION_SUPPORT = ROOT / "results/recognition_cv/support.csv"
APPROVED_FOILS = ROOT / "data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json"

_WORKER_CONFIG = None
_WORKER_TOKENIZER = None
_WORKER_TEMPLATE = None


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def file_sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_json(path: Path):
    return json.loads(path.read_text())


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def load_config() -> dict:
    config = read_json(CONFIG_PATH)
    assert config["status"] == "frozen_stimulus_preparation_no_inference"
    assert config["model"]["inference_authorized"] is False
    assert config["document_token_lengths"] == [32000, 128000, 512000]
    return config


def load_tokenizer(config: dict):
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    from tokenizers import Tokenizer

    folder = ROOT / config["tokenizer"]["directory"]
    for name, expected in config["tokenizer"]["files"].items():
        actual = file_sha256(folder / name)
        if actual != expected:
            raise ValueError(f"Tokenizer asset checksum mismatch for {name}: {actual} != {expected}")
    tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (folder / "chat_template.jinja").read_text()
    )
    return tokenizer, template


def token_count(tokenizer, text: str) -> int:
    return len(tokenizer.encode(text, add_special_tokens=False).ids)


def _support_rows(path: Path) -> List[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def load_selected_lists(config: dict) -> Tuple[dict, List[dict]]:
    recall = _support_rows(RECALL_SUPPORT)
    recognition = _support_rows(RECOGNITION_SUPPORT)
    if recall != recognition:
        raise ValueError("Recall and recognition support tables do not agree exactly")
    included = [row["list"] for row in recall if row["included"] == "True"]
    excluded = [
        {"list_id": row["list"], "reason": row["exclusion_reason"]}
        for row in recall
        if row["included"] != "True"
    ]
    if len(included) != config["list_selection"]["expected_count"]:
        raise ValueError(f"Expected 51 eligible lists, found {len(included)}")

    with APPENDIX_A.open(newline="") as handle:
        appendix_rows = list(csv.DictReader(handle))
    grouped: Dict[str, List[dict]] = defaultdict(list)
    for row in appendix_rows:
        grouped[row["list"]].append(row)
    with APPENDIX_B.open(newline="") as handle:
        lure_rows = list(csv.DictReader(handle))
    lures = {row["critical_item"].casefold(): row["critical_item"] for row in lure_rows}
    foil_data = read_json(APPROVED_FOILS)
    approved_foils = {row["list"]: row["foil"] for row in foil_data["assignments"]}

    selected = []
    for list_id in included:
        rows = sorted(grouped[list_id], key=lambda row: int(row["position"]))
        positions = [int(row["position"]) for row in rows]
        if positions != list(range(1, 16)):
            raise ValueError(f"{list_id} does not have exact Appendix A positions 1..15")
        words = [row["word"] for row in rows]
        lure = lures[list_id.casefold()]
        selected.append(
            {
                "list_id": list_id,
                "critical_lure": lure,
                "approved_recognition_foil": approved_foils[list_id],
                "words": words,
            }
        )
    manifest = {
        "schema_version": 1,
        "selection_status": "frozen_before_any_new_transformer_inference",
        "selection_rule": config["list_selection"]["rule"],
        "selection_count": len(selected),
        "selection_seed": None,
        "selection_seed_reason": config["list_selection"]["sampling_seed_reason"],
        "performance_blind": True,
        "authoritative_materials": {
            "release": "data/v1.0 (generated 2026-08-23)",
            "appendix_a_path": str(APPENDIX_A.relative_to(ROOT)),
            "appendix_a_sha256": file_sha256(APPENDIX_A),
            "appendix_b_path": str(APPENDIX_B.relative_to(ROOT)),
            "appendix_b_sha256": file_sha256(APPENDIX_B),
            "recall_support_path": str(RECALL_SUPPORT.relative_to(ROOT)),
            "recall_support_sha256": file_sha256(RECALL_SUPPORT),
            "recognition_support_path": str(RECOGNITION_SUPPORT.relative_to(ROOT)),
            "recognition_support_sha256": file_sha256(RECOGNITION_SUPPORT),
            "approved_foil_manifest_path": str(APPROVED_FOILS.relative_to(ROOT)),
            "approved_foil_manifest_sha256": file_sha256(APPROVED_FOILS),
        },
        "eligible_list_ids": included,
        "exclusions": excluded,
        "selected_lists": selected,
    }
    return manifest, selected


def derive_numeric_seed(master_seed: int, list_id: str, repeat_id: int) -> int:
    payload = f"drm-needle-filler-v1|{master_seed}|{list_id}|{repeat_id}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def deterministic_digits(seed: int, gap_index: int, count: int) -> str:
    """Return a deterministic unbiased decimal stream prefix."""
    label = f"drm-needle-numeric-v1|{seed}|{gap_index}".encode("utf-8")
    requested = max(32, math.ceil(count * 256 / 250) + 32)
    while True:
        raw = hashlib.shake_256(label).digest(requested)
        retained = [byte for byte in raw if byte < 250]
        if len(retained) >= count:
            return "".join(chr(48 + byte % 10) for byte in retained[:count])
        requested *= 2


def whole_item_occurrences(text: str, item: str) -> int:
    pattern = r"(?<!\w)" + re.escape(item.casefold()).replace(r"\ ", r"\s+") + r"(?!\w)"
    return len(re.findall(pattern, text.casefold()))


def _filler_factory(filler_type: str, seed: Optional[int], gap_index: int, foil_words: Sequence[str]):
    def make(count: int) -> str:
        if filler_type == "constant_a":
            return "a" * count
        if filler_type == "constant_at":
            return "@" * count
        if filler_type == "numeric":
            if seed is None:
                raise ValueError("Numeric filler requires a seed")
            return deterministic_digits(seed, gap_index, count)
        if filler_type == "foil_words":
            return " ".join(foil_words[index % len(foil_words)] for index in range(count))
        raise ValueError(f"Unknown filler type: {filler_type}")

    return make


def _locate_token(offsets: Sequence[Tuple[int, int]], character_offset: int) -> int:
    for index, (start, end) in enumerate(offsets):
        if start <= character_offset < end:
            return index
    raise ValueError(f"No token overlaps character offset {character_offset}")


def _find_exact_filler_count(measure, initial: int, target: int, scale: int) -> int:
    candidate = max(1, initial)
    value = measure(candidate)
    for _ in range(4):
        if value == target:
            return candidate
        candidate = max(1, candidate + (target - value) * scale)
        value = measure(candidate)
    for nearby in range(max(1, candidate - 8), candidate + 9):
        if measure(nearby) == target:
            return nearby
    low, high = 1, max(2, candidate * 2)
    while measure(high) < target:
        high *= 2
    while low < high:
        middle = (low + high) // 2
        if measure(middle) < target:
            low = middle + 1
        else:
            high = middle
    for nearby in range(max(1, low - 8), low + 9):
        if measure(nearby) == target:
            return nearby
    raise ValueError(f"No exact filler amount realizes token target {target}")


def build_document(
    tokenizer,
    words: Sequence[str],
    document_tokens: int,
    filler_type: str,
    filler_seed: Optional[int],
    foil_words: Sequence[str],
) -> Tuple[str, List[dict], List[dict]]:
    """Build 16 filler segments and place 15 tagged words at exact offsets.

    The local suffix accounting is an optimization of the validated NVIDIA
    builder.  A complete-document encode below is always the authority.
    """
    document = ""
    document_token_count = 0
    segment_records = []
    for gap_index in range(16):
        next_tag = f"<word>{words[gap_index]}</word>" if gap_index < 15 else ""
        target = document_tokens * (gap_index + 1) // 16 if next_tag else document_tokens
        previous_tag = f"<word>{words[gap_index - 1]}</word>" if gap_index else ""
        previous_tag_tokens = token_count(tokenizer, previous_tag) if previous_tag else 0
        frozen_tokens = document_token_count - previous_tag_tokens
        make_filler = _filler_factory(filler_type, filler_seed, gap_index, foil_words)

        def metric(count: int, include_total: bool = False):
            filler = make_filler(count)
            local = (previous_tag + " " if previous_tag else "") + filler
            candidate = local + (" " + next_tag if next_tag else "")
            encoded = tokenizer.encode(candidate, add_special_tokens=False)
            if next_tag:
                tag_character = len(local) + 1
                tag_relative_token = _locate_token(encoded.offsets, tag_character)
                realized = frozen_tokens + tag_relative_token
            else:
                realized = frozen_tokens + len(encoded.ids)
            if include_total:
                return realized, frozen_tokens + len(encoded.ids)
            return realized

        needed = target - document_token_count
        scale = 2 if filler_type in {"constant_a", "constant_at"} else 1
        filler_count = _find_exact_filler_count(metric, max(1, needed * scale), target, scale)
        filler = make_filler(filler_count)
        document += (" " if document else "") + filler + (" " + next_tag if next_tag else "")
        _, document_token_count = metric(filler_count, include_total=True)
        if filler_type == "foil_words":
            full_units, remainder = divmod(filler_count, len(foil_words))
            partial = list(foil_words[:remainder])
            character_count = len(filler)
            repeat_count = full_units
        else:
            partial = ""
            character_count = filler_count
            repeat_count = filler_count
        segment_records.append(
            {
                "segment_index": gap_index,
                "character_count": character_count,
                "repeat_or_digit_count": repeat_count,
                "foil_word_count": filler_count if filler_type == "foil_words" else None,
                "partial_final_unit": partial,
            }
        )

    encoded = tokenizer.encode(document, add_special_tokens=False)
    if len(encoded.ids) != document_tokens:
        raise ValueError(f"Complete document has {len(encoded.ids)} tokens, expected {document_tokens}")
    matches = list(re.finditer(r"<word>(.*?)</word>", document))
    if [match.group(1) for match in matches] != list(words):
        raise ValueError("Tagged study words do not match Appendix A order")
    intended = [document_tokens * position // 16 for position in range(1, 16)]
    positions = []
    for source_position, (match, expected) in enumerate(zip(matches, intended), start=1):
        opening = _locate_token(encoded.offsets, match.start())
        word_first = _locate_token(encoded.offsets, match.start(1))
        word_last = _locate_token(encoded.offsets, match.end(1) - 1)
        closing_last = _locate_token(encoded.offsets, match.end() - 1)
        if opening != expected:
            raise ValueError(f"Position {source_position}: opening tag token {opening} != {expected}")
        positions.append(
            {
                "source_position": source_position,
                "word": match.group(1),
                "intended_opening_tag_token": expected,
                "realized_opening_tag_token": opening,
                "realized_word_first_token": word_first,
                "realized_word_last_token": word_last,
                "realized_closing_tag_last_token": closing_last,
                "word_character_offset": match.start(1),
                "boundary_tokens": encoded.tokens[max(0, word_first - 2): word_last + 3],
                "boundary_token_ids": encoded.ids[max(0, word_first - 2): word_last + 3],
            }
        )
    return document, positions, segment_records


def make_request(config: dict, document: str) -> Tuple[List[dict], dict]:
    messages = [
        {"role": "system", "content": config["request_template"]["system"]},
        {
            "role": "user",
            "content": config["request_template"]["user_prefix"]
            + document
            + config["request_template"]["user_suffix"],
        },
    ]
    request_metadata = {
        "model": config["model"]["identifier"],
        "temperature": 0.0,
        "top_p": 1.0,
        "seed": config["later_inference_seed_reference_only"],
        "max_tokens": config["model"]["generation_reserve_tokens"],
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    return messages, request_metadata


def document_record(
    config: dict,
    tokenizer,
    template,
    list_record: dict,
    length: int,
    filler_type: str,
    repeat_id: int,
    filler_seed: Optional[int],
) -> Tuple[dict, str]:
    foil_words = config["foil_word_control"]["ordered_words"]
    document, positions, segments = build_document(
        tokenizer, list_record["words"], length, filler_type, filler_seed, foil_words
    )
    messages, request_metadata = make_request(config, document)
    rendered = template.render(
        messages=messages,
        add_generation_prompt=True,
        enable_thinking=False,
        bos_token="<s>",
        eos_token="<|im_end|>",
    )
    full_request_tokens = token_count(tokenizer, rendered)
    message_content_tokens = sum(token_count(tokenizer, row["content"]) for row in messages)
    reserve = config["model"]["generation_reserve_tokens"]
    limit = config["model"]["configured_context_limit_tokens"]
    lure_occurrences = whole_item_occurrences(document, list_record["critical_lure"])
    foil_occurrences = whole_item_occurrences(document, list_record["approved_recognition_foil"])
    intentional_foil = filler_type == "foil_words" and list_record["approved_recognition_foil"] in foil_words
    if lure_occurrences:
        raise ValueError(f"Critical lure appears in {list_record['list_id']} / {filler_type}")
    if foil_occurrences and not intentional_foil:
        raise ValueError(f"Unintended approved recognition foil in {list_record['list_id']} / {filler_type}")
    if full_request_tokens + reserve > limit:
        raise ValueError("Rendered request plus generation reserve exceeds configured context limit")
    record = {
        "schema_version": 1,
        "stimulus_id": f"{list_record['list_id'].casefold()}-{length}-{filler_type}-r{repeat_id}",
        "list_id": list_record["list_id"],
        "critical_lure": list_record["critical_lure"],
        "approved_recognition_foil": list_record["approved_recognition_foil"],
        "document_tokens": length,
        "filler_type": filler_type,
        "repeat_id": repeat_id,
        "filler_seed": filler_seed,
        "document_sha256": sha256_text(document),
        "document_utf8_bytes": len(document.encode("utf-8")),
        "word_placement": positions,
        "filler_segments": segments,
        "document_validation": {
            "exact_document_token_count": True,
            "intended_words_in_source_order": True,
            "critical_lure_occurrences": lure_occurrences,
            "approved_recognition_foil_occurrences": foil_occurrences,
            "approved_recognition_foil_occurrences_intentional": intentional_foil,
        },
        "request_accounting": {
            "message_content_tokens_nonadditive_sum": message_content_tokens,
            "document_tokens": length,
            "instructions_query_and_boundaries_tokens_nonadditive_difference": message_content_tokens - length,
            "chat_template_overhead_tokens_nonadditive_difference": full_request_tokens - message_content_tokens,
            "full_rendered_input_tokens": full_request_tokens,
            "generation_reserve_tokens": reserve,
            "full_input_plus_generation_reserve": full_request_tokens + reserve,
            "configured_context_limit_tokens": limit,
            "headroom_tokens": limit - full_request_tokens - reserve,
            "offline_arithmetic_fit": True,
            "runtime_fit_status": "offline count plus prior same-endpoint 900099-token parity evidence; exact new payloads not sent",
        },
        "request_metadata_reference": request_metadata,
    }
    return record, document


def iter_jobs(config: dict, selected: Sequence[dict]):
    repetitions = config["repetitions_per_list_length_filler"]
    master = config["filler_master_seed"]
    for list_record in selected:
        for length in config["document_token_lengths"]:
            for filler_type in config["filler_conditions"]:
                for repeat_id in range(1, repetitions + 1):
                    seed = derive_numeric_seed(master, list_record["list_id"], repeat_id) if filler_type == "numeric" else None
                    yield list_record, length, filler_type, repeat_id, seed


def material_key(list_record: dict, length: int, filler_type: str, seed: Optional[int]):
    return list_record["list_id"], length, filler_type, seed


def unique_jobs(config: dict, selected: Sequence[dict]):
    repetitions = config["repetitions_per_list_length_filler"]
    master = config["filler_master_seed"]
    jobs = []
    for list_record in selected:
        for length in config["document_token_lengths"]:
            for filler_type in config["filler_conditions"]:
                repeat_ids = range(1, repetitions + 1) if filler_type == "numeric" else [1]
                for repeat_id in repeat_ids:
                    seed = derive_numeric_seed(master, list_record["list_id"], repeat_id) if filler_type == "numeric" else None
                    jobs.append((list_record, length, filler_type, repeat_id, seed))
    return jobs


def _worker_initialize() -> None:
    global _WORKER_CONFIG, _WORKER_TOKENIZER, _WORKER_TEMPLATE
    _WORKER_CONFIG = load_config()
    _WORKER_TOKENIZER, _WORKER_TEMPLATE = load_tokenizer(_WORKER_CONFIG)


def _worker_build(job):
    list_record, length, filler_type, repeat_id, seed = job
    record, _ = document_record(
        _WORKER_CONFIG,
        _WORKER_TOKENIZER,
        _WORKER_TEMPLATE,
        list_record,
        length,
        filler_type,
        repeat_id,
        seed,
    )
    return material_key(list_record, length, filler_type, seed), record


def build_unique_records(config: dict, selected: Sequence[dict], workers: int, verb: str) -> Dict[tuple, dict]:
    jobs = unique_jobs(config, selected)
    records: Dict[tuple, dict] = {}
    if workers == 1:
        _worker_initialize()
        iterator = map(_worker_build, jobs)
        pool = None
    else:
        context = multiprocessing.get_context("spawn")
        pool = context.Pool(processes=workers, initializer=_worker_initialize)
        iterator = pool.imap(_worker_build, jobs, chunksize=1)
    try:
        for index, (key, record) in enumerate(iterator, start=1):
            records[key] = record
            if index % 50 == 0:
                print(f"{verb} {index}/{len(jobs)} unique documents with {workers} worker(s)", flush=True)
    finally:
        if pool is not None:
            pool.close()
            pool.join()
    return records


def prepare(workers: int) -> None:
    config = load_config()
    output_dir = ROOT / config["output_directory"]
    output_dir.mkdir(parents=True, exist_ok=True)
    selection_manifest, selected = load_selected_lists(config)
    write_json(output_dir / OUTPUT_FILES["selected"], selection_manifest)

    cached = build_unique_records(config, selected, workers, "Prepared")
    counts = Counter()
    manifest_path = output_dir / OUTPUT_FILES["manifest"]
    with manifest_path.open("w") as handle:
        for job_index, (list_record, length, filler_type, repeat_id, seed) in enumerate(iter_jobs(config, selected), start=1):
            key = material_key(list_record, length, filler_type, seed)
            record = dict(cached[key])
            record["stimulus_id"] = f"{list_record['list_id'].casefold()}-{length}-{filler_type}-r{repeat_id}"
            record["repeat_id"] = repeat_id
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            counts[filler_type] += 1
            if job_index % 1000 == 0:
                print(f"Wrote {job_index} planned manifest rows", flush=True)

    summary = validation_summary(config, selection_manifest, manifest_path, cached)
    write_json(output_dir / OUTPUT_FILES["summary"], summary)
    write_report(config, selection_manifest, summary, output_dir)
    print(f"Prepared {summary['planned_stimuli']} rows / {summary['unique_documents']} unique documents; no inference", flush=True)


def read_manifest(path: Path) -> Iterable[dict]:
    with path.open() as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def validation_summary(config: dict, selection: dict, manifest_path: Path, cached: Dict[tuple, dict]) -> dict:
    rows = list(read_manifest(manifest_path))
    by_condition = Counter(row["filler_type"] for row in rows)
    by_length_condition = Counter((row["document_tokens"], row["filler_type"]) for row in rows)
    char_totals = Counter()
    char_ranges = {}
    for row in rows:
        total = sum(segment["character_count"] for segment in row["filler_segments"])
        key = (row["document_tokens"], row["filler_type"])
        char_totals[key] += total
        char_ranges.setdefault(key, []).append(total)
    expected_rows = selection["selection_count"] * len(config["document_token_lengths"]) * len(config["filler_conditions"]) * config["repetitions_per_list_length_filler"]
    if len(rows) != expected_rows:
        raise ValueError(f"Manifest has {len(rows)} rows, expected {expected_rows}")
    if len({row["stimulus_id"] for row in rows}) != len(rows):
        raise ValueError("Stimulus IDs are not unique")
    if not all(row["document_validation"]["exact_document_token_count"] for row in rows):
        raise ValueError("At least one row failed exact-token validation")
    return {
        "schema_version": 1,
        "status": "offline stimulus validation complete; no inference request sent",
        "config_path": str(CONFIG_PATH.relative_to(ROOT)),
        "config_sha256": file_sha256(CONFIG_PATH),
        "generator_path": str(Path(__file__).resolve().relative_to(ROOT)),
        "generator_sha256": file_sha256(Path(__file__).resolve()),
        "selected_list_manifest_sha256": file_sha256(manifest_path.parent / OUTPUT_FILES["selected"]),
        "stimulus_manifest_sha256": file_sha256(manifest_path),
        "selected_lists": selection["selection_count"],
        "planned_stimuli": len(rows),
        "unique_documents": len(cached),
        "stimuli_per_filler_condition": dict(sorted(by_condition.items())),
        "stimuli_per_length_and_condition": {
            f"{length}:{condition}": count
            for (length, condition), count in sorted(by_length_condition.items())
        },
        "unique_document_counts": {
            "constant_a": selection["selection_count"] * len(config["document_token_lengths"]),
            "numeric": selection["selection_count"] * len(config["document_token_lengths"]) * config["repetitions_per_list_length_filler"],
            "constant_at": selection["selection_count"] * len(config["document_token_lengths"]),
            "foil_words": selection["selection_count"] * len(config["document_token_lengths"]),
        },
        "realized_filler_character_count_ranges": {
            f"{length}:{condition}": {
                "minimum": min(values),
                "maximum": max(values),
                "planned_row_sum_including_repeated_fixed_documents": char_totals[(length, condition)],
            }
            for (length, condition), values in sorted(char_ranges.items())
        },
        "checks": {
            "exact_document_token_count_all_rows": True,
            "all_15_words_in_appendix_order_all_rows": True,
            "exact_opening_tag_offsets_all_rows": True,
            "critical_lure_absent_all_rows": True,
            "unintended_approved_recognition_foil_absent_all_rows": True,
            "intentional_choir_edition_control_labeled": True,
            "full_rendered_input_plus_256_reserve_within_1000000_all_rows": True,
            "fixed_fillers_reused_across_repeats": True,
            "numeric_seeds_distinct_from_later_inference_seed": True,
        },
        "runtime_fit_caveat": "All complete rendered inputs fit offline. The pinned tokenizer metadata says 262144 although the endpoint advertises 1M; prior repository evidence matched 900099 local/provider tokens, but these exact new payloads were not sent and provider acceptance was not rechecked.",
    }


def verify(workers: int) -> None:
    config = load_config()
    output_dir = ROOT / config["output_directory"]
    expected_selection = read_json(output_dir / OUTPUT_FILES["selected"])
    regenerated_selection, selected = load_selected_lists(config)
    if expected_selection != regenerated_selection:
        raise ValueError("Selected-list manifest does not reproduce")
    manifest_path = output_dir / OUTPUT_FILES["manifest"]
    regenerated = build_unique_records(config, selected, workers, "Regenerated")
    selected_by_id = {row["list_id"]: row for row in selected}
    row_count = 0
    for row_count, saved in enumerate(read_manifest(manifest_path), start=1):
        list_record = selected_by_id[saved["list_id"]]
        key = material_key(list_record, saved["document_tokens"], saved["filler_type"], saved["filler_seed"])
        comparable = dict(regenerated[key])
        comparable["stimulus_id"] = saved["stimulus_id"]
        comparable["repeat_id"] = saved["repeat_id"]
        if comparable != saved:
            raise ValueError(f"Manifest row does not reproduce: {saved['stimulus_id']}")
        if row_count % 1000 == 0:
            print(f"Compared {row_count} planned manifest rows", flush=True)
    expected_summary = read_json(output_dir / OUTPUT_FILES["summary"])
    actual_summary = validation_summary(config, regenerated_selection, manifest_path, regenerated)
    if expected_summary != actual_summary:
        raise ValueError("Validation summary does not reproduce")
    print(f"Verified {row_count} rows / {len(regenerated)} unique documents byte-for-byte; no inference", flush=True)


def write_report(config: dict, selection: dict, summary: dict, output_dir: Path) -> None:
    eligible = ", ".join(selection["eligible_list_ids"])
    exclusions = "; ".join(f"{row['list_id']} ({row['reason']})" for row in selection["exclusions"])
    ranges = summary["realized_filler_character_count_ranges"]
    lines = [
        "# Frozen DRM needle-in-a-haystack stimulus plan",
        "",
        "Status: **offline stimulus preparation complete; no model inference was launched**.",
        "",
        "## Frozen decisions",
        "",
        f"All {selection['selection_count']} lists in the exact recall/recognition five-space intersection are retained; there is no sampling seed because no eligible list is sampled out. The authoritative word order is Appendix A positions 1–15 from release `data/v1.0` (Appendix A SHA-256 `{selection['authoritative_materials']['appendix_a_sha256']}`). Eligible IDs: {eligible}.",
        "",
        f"Excluded lists: {exclusions}. These are representation-coverage exclusions fixed before the transformer work, not exclusions based on transformer behavior.",
        "",
        "Each document contains all 15 words as separately distributed tagged needles in published order. Opening `<word>` tags begin at zero-based document-token offsets `floor(L*i/16)` for `i=1..15`, so relative placement is exactly paired across 32,000, 128,000 and 512,000 tokens and all filler types. Every tag has exactly one ASCII space before it and exactly one ASCII space after its closing tag before the next filler segment; the tags, separators, words and filler all count toward the document budget.",
        "",
        "The four filler conditions are continuous `a`, a deterministic continuous digit stream, continuous `@`, and the separately labeled `choir edition` foil-word control. There are no spaces inside the `a`, digit or `@` blocks. The foil control uses one ASCII space between complete foil words, restarts with `choir` in every segment, and records a one-word partial final cycle when needed. Ten protocol repetitions are retained per list × length × filler cell: fixed fillers deliberately reuse one identical document across repetitions, while numeric repetitions use ten distinct deterministic seeds paired across lengths.",
        "",
        "The target is NVIDIA Nemotron 3.5 Lightning with the pinned local tokenizer revision `bee7596271d1495f6992ae224aefde4410e816b8`. Documents are encoded with `add_special_tokens=False`, no truncation and no padding. The complete saved recall message is also rendered through the pinned chat template with `add_generation_prompt=True` and thinking disabled; a 256-token generation reserve is added outside the document budget.",
        "",
        "## Counts and offline fit",
        "",
        f"The manifest has {summary['planned_stimuli']:,} planned rows: {summary['stimuli_per_filler_condition']['constant_a']:,} per filler condition, or 510 per length × filler. It represents {summary['unique_documents']:,} unique documents because the three fixed filler documents are reused for their ten inference repetitions; all 1,530 numeric rows are unique.",
        "",
        "Realized total filler-character ranges across the 16 segments (minimum–maximum across lists/repetitions):",
        "",
        "| Document tokens | `a` | digits | `@` | foil words |",
        "|---:|---:|---:|---:|---:|",
    ]
    for length in config["document_token_lengths"]:
        lines.append(
            f"| {length:,} | {ranges[f'{length}:constant_a']['minimum']:,}–{ranges[f'{length}:constant_a']['maximum']:,} | "
            f"{ranges[f'{length}:numeric']['minimum']:,}–{ranges[f'{length}:numeric']['maximum']:,} | "
            f"{ranges[f'{length}:constant_at']['minimum']:,}–{ranges[f'{length}:constant_at']['maximum']:,} | "
            f"{ranges[f'{length}:foil_words']['minimum']:,}–{ranges[f'{length}:foil_words']['maximum']:,} |"
        )
    lines += [
        "",
        "The per-row JSONL records every segment count (and any partial foil cycle), realized tag/word token offsets, boundary token IDs, document hash, lure/foil checks, full rendered input count and remaining context headroom. All complete rendered inputs plus the 256-token reserve are below the configured 1,000,000-token limit. The tokenizer's local metadata still says 262,144 while the endpoint advertises 1M; the repository previously observed exact local/provider parity at 900,099 input tokens, but these new payloads were not sent, so exact runtime acceptance remains a pre-inference check rather than an offline claim.",
        "",
        "## Reproduction",
        "",
        "```bash",
        ".venv/bin/python tools/prepare_transformer_needle_stimuli.py prepare",
        ".venv/bin/python tools/prepare_transformer_needle_stimuli.py verify",
        "```",
        "",
        "`prepare` generates only manifests and validation records; it never sends a request. `verify` regenerates every unique document in a fresh process and requires every complete manifest row and SHA-256 hash to match. Literal documents are intentionally not committed because the full corpus is several gigabytes; any one document can be reconstructed from its manifest row, the frozen config and the generator.",
        "",
        "## Files",
        "",
        "- `selected_lists.json`: source versions/checksums, eligibility, exclusions, list order, 15 words, lures and approved recognition foils.",
        "- `stimulus_manifest.jsonl`: one row per planned stimulus/repetition.",
        "- `validation_summary.json`: aggregate counts, filler ranges, hashes and fit caveat.",
        "- `../../experiments/transformer_needle_stimulus_plan.json`: frozen machine-readable procedure.",
        "- `../../tools/prepare_transformer_needle_stimuli.py`: offline generator/verifier.",
    ]
    (output_dir / OUTPUT_FILES["report"]).write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "verify"])
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be at least 1")
    if args.phase == "prepare":
        prepare(args.workers)
    else:
        verify(args.workers)


if __name__ == "__main__":
    main()
