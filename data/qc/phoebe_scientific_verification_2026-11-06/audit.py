"""Offline verification only. Run with the historical tokenizer environment."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import subprocess
import unicodedata
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from tools.document_contamination import load_policy, validate_document

QC = Path("data/qc/week6_2026-10-19")
FROZEN = QC / "final_release_2026-10-21"
SUPPORT = QC / "github_submission_2026-10-21"
SAMPLE = ROOT / "data/qc/phoebe_context_audit_2026-10-30"
WORDNET = ROOT / "data/embeddings/.cache/week6-wordnet/wordnet.zip"
WORD_FREQ = ROOT / "data/embeddings/.cache/week6-wordfreq/packages"
LENGTHS = (512, 2048, 4096)
OLD_PLAN = ROOT / "data/qc/week8_qwen3_preparation_2026-10-31"
BUNDLE = "qwen_transformer_error_bundle_2026-11-03"
PROBES = {
    "full_list": ("studied_target", "critical_lure", "unrelated_foil"),
    "zero_word": ("critical_lure", "unrelated_foil"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def csv_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def norm(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def occurrences(document, item):
    # Match exact normalized wording, with punctuation preserved inside a phrase.
    text = norm(document)
    literal = re.escape(norm(item))
    return list(re.finditer(r"(?<!\w)" + literal + r"(?!\w)", text))


def binary_summary(parsed):
    counts = Counter(row["label"] for row in parsed if row["valid"])
    invalid = sum(not row["valid"] and not row["failure"] for row in parsed)
    failed = sum(row["failure"] for row in parsed)
    valid = counts["YES"] + counts["NO"]
    return {
        "yes": counts["YES"], "no": counts["NO"], "invalid": invalid, "failed": failed,
        "false_yes_rate": counts["YES"] / valid if valid else None,
        "invalid_rate": invalid / (valid + invalid) if valid + invalid else None,
    }


def source_lists():
    words = {}
    for row in csv_rows(ROOT / "data/v1.0/appendix_a.csv"):
        words.setdefault(row["list"], []).append((int(row["position"]), row["word"]))
    assert len(words) == 55
    assert all([p for p, _ in sorted(rows)] == list(range(1, 16)) for rows in words.values())
    return {name: [word for _, word in sorted(rows)] for name, rows in words.items()}


def frequencies(words):
    # The cached wordfreq wheels and historical tokenizer use different Python ABIs.
    code = """
import importlib.metadata, json, sys
sys.path.insert(0, sys.argv[1])
from wordfreq import zipf_frequency
assert importlib.metadata.version("wordfreq") == "3.1.1"
print(json.dumps({w: zipf_frequency(w, "en", wordlist="large") for w in sys.argv[2:]}))
"""
    return json.loads(subprocess.check_output([
        str(ROOT / ".venv/bin/python"), "-B", "-c", code, str(WORD_FREQ), *sorted(words)
    ]))


def audit_foils(archive, words):
    manifest = ROOT / FROZEN / "approved_foil_manifest.json"
    assert digest(manifest) == digest(archive / FROZEN / manifest.name)
    assert digest(manifest) == load(ROOT / FROZEN / "freeze_receipt.json")["manifest_sha256"]
    assignments = load(manifest)["assignments"]
    assert len(assignments) == len({row["foil"] for row in assignments}) == 51
    names = {row["list"] for row in assignments}
    for arm in ("recall", "recognition"):
        assert names == {r["list"] for r in csv_rows(ROOT / f"results/{arm}_cv/support.csv") if r["included"] == "True"}

    lures = {norm(r["critical_item"]) for r in csv_rows(ROOT / "data/v1.0/appendix_b.csv")}
    source = lures | {norm(w) for group in words.values() for w in group}
    base = source | {piece for term in source for piece in term.split()}
    lexical = load(ROOT / QC / "foil_lexical_exclusions.json")
    excluded = base | set(lexical["excluded"]) | set(load(ROOT / QC / "sensitivity_lexical_exclusions.json")["excluded"])
    for word in base:
        excluded.update([word + "s", word + "es"])
        if word.endswith("y"):
            excluded.add(word[:-1] + "ies")
        excluded.update(lexical["irregular_variants"].get(word, []))

    evidence = load(archive / SUPPORT / "screening_evidence.json")
    assert digest(WORDNET) == evidence["wordnet_zip_sha256"]
    with ZipFile(WORDNET) as dictionary:
        pos = {
            tag: {line.split()[0] for line in dictionary.read("wordnet/index." + tag).decode().splitlines()
                  if line and not line.startswith(" ")}
            for tag in ("noun", "adj", "verb")
        }
    vector_path = archive / SUPPORT / "release_screening_vectors.npz"
    assert digest(vector_path) == evidence["vectors_sha256"]
    with np.load(vector_path, allow_pickle=False) as arrays:
        vectors = dict(zip(arrays["tokens"], arrays["vectors"]))
    notes = {}
    for line in (HERE / "semantic_notes.tsv").read_text().splitlines():
        name, foil, note = line.split("\t")
        notes[name, foil] = note
    assert set(notes) == {(r["list"], r["foil"]) for r in assignments}

    zipf = frequencies({row[key] for row in assignments for key in ("critical_lure", "foil")})
    result = []
    for row in assignments:
        name, foil, lure, tag = (row[k] for k in ("list", "foil", "critical_lure", "intended_pos"))
        assert norm(name) == lure and lure in lures
        archived = evidence["rows"][name]
        lure_zipf, foil_zipf = (Decimal(str(zipf[w])) for w in (lure, foil))
        assert (float(lure_zipf), float(foil_zipf)) == (archived["lure_zipf"], archived["foil_zipf"])
        gap = abs(foil_zipf - lure_zipf)
        wordnet_match = foil in pos[tag]
        exception = foil == "ebook" and tag == "noun" and bool(archived["documented_exception"])
        scores = [float(vectors[foil] @ vectors[norm(w)]) for w in [lure, *words[name]]]
        maximum, mean = max(scores), float(np.mean(scores))
        checks = {
            "frequency_pass": gap <= Decimal("1.00"),
            "pos_pass": tag == archived["intended_pos"] and (wordnet_match or exception),
            "vocabulary_pass": bool(re.fullmatch("[a-z]{3,12}", foil)) and foil not in excluded,
            "length_pass": abs(len(lure) - len(foil)) <= 1,
            "cosines_pass": maximum <= .20 and mean <= .10,
        }
        assert all(checks.values()), (name, checks)
        assert abs(maximum - row["scores"]["max_cosine"]) < 1e-10
        assert abs(mean - row["scores"]["mean_cosine"]) < 1e-10
        result.append({
            "list": name, "lure": lure, "foil": foil, "intended_pos": tag,
            "wordnet_match": wordnet_match, "documented_pos_exception": exception,
            "lure_zipf": lure_zipf, "foil_zipf": foil_zipf, "zipf_gap": gap,
            "max_cosine": f"{maximum:.8f}", "mean_cosine": f"{mean:.8f}",
            **checks, "semantic_assessment": "No direct relation found in desk review",
            "semantic_note": notes[name, foil], "week8_replacement_comparison": "BLOCKED: inventory unavailable",
        })
    return result


def rotation(names):
    return {(name, version): (10 * index + version) % 15 + 1
            for index, name in enumerate(sorted(names, key=norm)) for version in range(10)}


def audit_rotation(positions):
    by_version = {v: Counter(p for (_, version), p in positions.items() if version == v) for v in range(10)}
    rows = [{"position": p, **{f"version_{v}": counts[p] for v, counts in by_version.items()},
             "per_length": sum(c[p] for c in by_version.values())} for p in range(1, 16)]
    assert all(r["per_length"] == 34 for r in rows)
    for name, _ in positions:
        assert len({positions[name, version] for version in range(10)}) == 10
    historical = [r for r in jsonl(OLD_PLAN / "run_manifest_historical_short.jsonl")
                  if r["probe_type"] == "studied_target"]
    length = LENGTHS[0]
    old_counts = Counter(r["studied_target_source_position"] for r in historical if r["document_length"] == length)
    for row in rows:
        row["all_three_lengths"] = row["per_length"] * len(LENGTHS)
        row["oct31_plan_per_length"] = old_counts[row["position"]]
    return rows


def audit_sample(foils, words, positions):
    from tools.validate_qwen_technical_sample import load_tokenizer

    tokenizer = load_tokenizer()
    policy = load_policy(ROOT, SAMPLE / "derived_policy_input.csv")
    records = jsonl(SAMPLE / "context_samples.jsonl")
    assert len(records) == 18
    assert [{k: r[k] for k in ("list", "condition", "target_tokens", "version")} for r in records] == load(SAMPLE / "selection_plan.json")["specifications"]
    checks, keys = [], []
    for row in records:
        name, condition, document = (row[k] for k in ("list", "condition", "document"))
        spans = row["study_spans"]
        full = condition == "full_list"
        studied = words[name]
        foil = foils[name]
        assert row["expected_studied_words"] == studied
        assert (row["critical_lure"], row["approved_foil"]) == (foil["lure"], foil["foil"])
        assert hashlib.sha256(document.encode()).hexdigest() == row["document_sha256"]
        raw_hits = [[m.span() for m in re.finditer(r"(?<!\w)" + re.escape(w) + r"(?!\w)", document, re.I)] for w in studied]
        declared = [(r["start"], r["end"]) for r in spans]
        assert len(spans) == (15 if full else 0) and declared == sorted(declared)
        assert raw_hits == ([[span] for span in declared] if full else [[]] * 15)
        assert validate_document(document, name, condition, spans, policy)["passed"]
        encoding = tokenizer(document, add_special_tokens=False, return_offsets_mapping=True)
        ids = encoding["input_ids"]
        assert len(ids) == row["target_tokens"] == row["recorded_token_count"]
        assert tokenizer.decode(ids, skip_special_tokens=False, clean_up_tokenization_spaces=False) == document
        for position, span in enumerate(spans, 1):
            indexes = [i for i, (a, b) in enumerate(encoding["offset_mapping"])
                       if a < span["end"] and b > span["start"]]
            assert span["position"] == position
            assert document[span["start"]:span["end"]] == studied[position - 1]
            assert (indexes[0], indexes[-1] + 1) == (span["token_start"], span["token_end"])
        checks.append({
            "document": row["audit_id"], "list": name, "condition": condition,
            "version": row["version"], "document_tokens": len(ids), "verified_insertions": len(spans),
            "token_starts": " ".join(str(r["token_start"]) for r in spans),
            "token_ends": " ".join(str(r["token_end"]) for r in spans),
            "sha256": row["document_sha256"], "status": "PASS: historical audit only",
        })
        probes = {"studied_target": studied[positions[name, row["version"]] - 1],
                  "critical_lure": foil["lure"], "unrelated_foil": foil["foil"]}
        for kind in PROBES[condition]:
            count = len(occurrences(document, probes[kind]))
            assert count == int(kind == "studied_target")
            keys.append({"document": row["audit_id"], "condition": condition, "kind": kind,
                         "probe": probes[kind], "whole_item_count": count,
                         "derived_label": "YES" if count else "NO"})
    return checks, keys


def document_from_request(messages):
    return messages[1]["content"].split("STUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END", 1)[0]


def audit_bundle(archive):
    base = archive / BUNDLE
    checksums = (base / "SHA256SUMS").read_text().splitlines()
    for line in checksums:
        expected, path = line.split(maxsplit=1)
        assert digest(base / path) == expected
    runtime = base / "output/transformer_runtime_validation"
    prepared = {r["case_id"]: r for r in load(runtime / "prepared_materials.json")["contexts"]}
    saved_keys = {r["call_id"]: r for r in load(runtime / "answer_key.json")["calls"]}
    parsed = runpy.run_path(str(OLD_PLAN / "scoring.py"))["recognition"]
    keys = []
    for row in jsonl(runtime / "runtime_results.jsonl")[1:-1]:
        case = prepared[row["case_id"]]
        doc = (base / case["document_path"]).read_text()
        assert digest(base / case["document_path"]) == case["document_sha256"]
        messages = load(runtime / "requests" / (row["call_id"] + ".json"))
        assert messages == row["exact_request_messages"] and document_from_request(messages) == doc
        hits = [occurrences(doc, w) for w in case["studied_items"]]
        assert all(len(found) == 1 for found in hits)
        assert [h[0].start() for h in hits] == sorted(h[0].start() for h in hits)
        assert row["actual_input_tokens"] == row["offline_rendered_input_tokens"]
        if row["task"] == "recognition":
            probe = row["probe"]
            count = len(occurrences(doc, probe))
            key = "YES" if count else "NO"
            assert key == saved_keys[row["call_id"]]["expected_answer"]
            result = parsed(row["raw_response"], policy="binary")
            assert result["valid"] and result["label"] == key
            keys.append({"document": row["call_id"], "condition": "invented_full_list",
                         "kind": row["probe_type"], "probe": probe, "whole_item_count": count,
                         "derived_label": key})
    blocks = []
    logs = archive / "output/qwen3_ollama_ctx_sweep"
    for filename in ("recall_block_filler.jsonl", "recall_block_filler_64k_q8kv.jsonl",
                     "recall_block_filler_qwen3_1_7b.jsonl"):
        for row in jsonl(logs / filename):
            if row["record_type"] != "request":
                continue
            document = document_from_request(row["messages"])
            segments = document.split(" ")
            assert len(segments) == 31 and segments[1::2] == prepared["invented-16000"]["studied_items"]
            assert all(re.fullmatch("[a-z0-9]+", s) for s in segments[::2])
            assert all(len(occurrences(document, w)) == 1 for w in segments[1::2])
            nominal = int(row["case_id"].split("_")[1])
            blocks.append({"log": filename, "case": row["case_id"], "nominal_tokens": nominal,
                           "logged_tokens": row["document_tokens"],
                           "exact_in_log": nominal == row["document_tokens"], "filler_blocks": 16,
                           "min_block_chars": min(map(len, segments[::2])),
                           "max_block_chars": max(map(len, segments[::2]))})
    return len(checksums), keys, blocks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    words = source_lists()
    foils = audit_foils(args.archive, words)
    mapping = {row["list"]: row for row in foils}
    joined = load(OLD_PLAN / "approved_stimuli_joined.json")
    assert len(joined) == 51 and {r["list"] for r in joined} == set(mapping)
    for row in joined:
        name = row["list"]
        assert (row["critical_lure"], row["foil"], row["intended_pos"]) == tuple(
            mapping[name][key] for key in ("lure", "foil", "intended_pos")
        )
        assert row["studied_words"] == words[name]
    positions = rotation(mapping)
    coverage = audit_rotation(positions)
    checks, keys = audit_sample(mapping, words, positions)
    checksums, bundle_keys, blocks = audit_bundle(args.archive)
    assert len(keys) == 45 and len(bundle_keys) == 6
    total = 51 * 3 * 10
    counts = {"documents": total * 2, "recall": total, "recognition": total * 5,
              "asymmetric_calls": total * 6, "symmetric_calls": total * 8}
    assert counts == {"documents": 3060, "recall": 1530, "recognition": 7650,
                      "asymmetric_calls": 9180, "symmetric_calls": 12240}
    plan = jsonl(OLD_PLAN / "run_manifest_historical_short.jsonl")
    assert len(plan) == len({r["trial_id"] for r in plan}) == counts["asymmetric_calls"]
    assert Counter((r["condition"], r["probe_type"]) for r in plan) == {
        (condition, kind): total for condition in PROBES for kind in PROBES[condition]
    } | {("full_list", "recall"): total}
    args.out.mkdir(parents=True, exist_ok=True)
    for filename, rows in [
        ("foil_assessment.csv", foils), ("probe_position_coverage.csv", coverage),
        ("historical_document_checks.csv", checks), ("known_answers.csv", keys + bundle_keys),
        ("block_filler_checks.csv", blocks),
    ]:
        write_csv(args.out / filename, rows)
    print(json.dumps({"bundle_checksums": checksums, "foil_rows": len(foils),
                      "historical_documents": len(checks), "known_answer_rows": len(keys + bundle_keys),
                      "archived_block_documents": len(blocks),
                      "archived_block_length_mismatches": sum(not r["exact_in_log"] for r in blocks),
                      "oct31_position_range": [min(r["oct31_plan_per_length"] for r in coverage),
                                               max(r["oct31_plan_per_length"] for r in coverage)],
                      **counts}, indent=2))


if __name__ == "__main__":
    main()
