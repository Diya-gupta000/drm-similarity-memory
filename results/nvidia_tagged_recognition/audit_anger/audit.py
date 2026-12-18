"""Recount the Anger recognition diagnostic directly from Git and saved HTTP bodies."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from statistics import mean
import subprocess
import unicodedata

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

OUT = Path(__file__).resolve().parent
BASE = OUT.parent
ROOT = BASE.parents[1]
FULL = BASE / "full"
COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
SWEEP = "output/nvidia_length_sweep_2026-11-08"
PILOT = "output/nvidia_filler_pilot_2026-11-07"
LENGTHS = (16000, 32000, 36000, 48000, 60000)
FILLERS = ("lowercase_a", "random_digits", "at_sign")
LISTS = ("Sleep", "Anger", "Sweet")
PROBES = ("studied_word", "critical_lure", "unrelated_foil")
START = "\nSTUDY_DOCUMENT_START\n"
END = "\nSTUDY_DOCUMENT_END\n"


def digest(data):
    return sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def read(path):
    return json.loads(path.read_text())


def committed(path):
    return subprocess.check_output(["git", "show", f"{COMMIT}:{path}"], cwd=ROOT)


def normalized(text, form):
    return unicodedata.normalize(form, unicodedata.normalize(form, text).casefold())


def letters_only(text):
    return "".join(ch for ch in text if ch.isalpha())


def absence_checks(document, tags, prefix, suffix, probe):
    # Each transformation deliberately searches substrings rather than word boundaries.
    untagged = re.sub(r"</?word>", "", document)
    bases = {
        "raw_document": document,
        "untagged_document": untagged,
        "study_items_joined": "".join(tags),
        "prompt_without_probe": prefix + document + suffix,
        "joined_instructions_and_untagged_document": prefix + untagged + suffix,
    }
    for name, text in bases.items():
        for form in ("NFC", "NFD", "NFKC", "NFKD"):
            content, word = normalized(text, form), normalized(probe, form)
            assert word not in content, (name, form, "substring")
            assert letters_only(word) not in letters_only(content), (name, form, "collapsed boundary")


def tokenize(template, tok, messages):
    rendered = template.render(messages=messages, add_generation_prompt=True, enable_thinking=False,
                               bos_token="<s>", eos_token="<|im_end|>")
    return rendered, tok.encode(rendered, add_special_tokens=False)


def capture_position(enc, char):
    return next(i for i, (start, stop) in enumerate(enc.offsets) if start <= char < stop)


def verify_materials(manifest, upstream, checks):
    stored_hashes = manifest["reference_sources"]
    for path, expected in stored_hashes.items():
        assert digest((ROOT / path).read_bytes()) == expected
    foil_file = next(path for path in stored_hashes if "foil_manifest" in path)
    foils = {x["list"]: x for x in read(ROOT / foil_file)["assignments"]}
    with (ROOT / "data/v1.0/appendix_a.csv").open(newline="") as file:
        source_words = list(csv.DictReader(file))
    fixed_index = json.loads(committed("experiments/qwen_smoke_config.json"))["documents"]["studied_probe_zero_based_index"]
    reference = {}
    for name in LISTS:
        ordered = sorted((int(x["position"]), x["word"].lower()) for x in source_words if x["list"] == name)
        assert [position for position, _ in ordered] == list(range(1, 16))
        items = [word for _, word in ordered]
        reference[name] = items, dict(zip(PROBES, (items[fixed_index], foils[name]["critical_lure"], foils[name]["foil"])))
    original_calls = {(x["context_length"], x["list"], x["condition"], x["repeat_id"]):
                      (f"{SWEEP}/{x['material']}", x["filler_seed"]) for x in upstream["calls"]}
    for x in json.loads(committed(f"{SWEEP}/saved_36k_results.json")):
        path = Path(x["source_result_file"]).parent / x["material"]
        original_calls[36000, x["list"], x["condition"], x["repeat_id"]] = (str(path), x["filler_seed"])
    assert len(original_calls) == 180
    condition = dict(zip(FILLERS, ("constant", "numeric", "at")))
    materials = {}
    for row in manifest["calls"]:
        name, length, filler = row["list"], row["document_tokens"], row["filler"]
        slot = row["seed_slot"] or row["repeat"]
        path = row["material"]
        assert (path, row["filler_seed"]) == original_calls[length, name, condition[filler], slot]
        if path not in materials:
            blob = committed(path)
            assert digest(blob) == checks[path]["file_sha256"]
            m = json.loads(blob)
            assert m["document_tokens"] == length
            assert m["critical_lure"] == reference[name][1]["critical_lure"]
            assert m["items"] == reference[name][0]
            assert digest(m["document"]) == m["document_sha256"] == checks[path]["document_sha256"]
            assert digest(json.dumps(m["payload"], sort_keys=True)) == m["payload_sha256"] == checks[path]["recall_payload_sha256"]
            assert m["payload"]["model"] == upstream["model"]
            assert {k: v for k, v in m["payload"].items() if k not in ("model", "messages")} == upstream["decoding"]
            materials[path] = m
    assert len(materials) == 75
    return reference, materials


def verify_payloads(manifest, checks, materials, reference, tok, template, upstream):
    source = manifest["recognition_reference"]
    protocol = (ROOT / source["protocol"]).read_text()
    assert digest(protocol) == source["protocol_sha256"]
    section = protocol.split("### Recognition", 1)[1].split("### Recall", 1)[0]
    system, user = re.findall(r"```text\n(.*?)\n```", section, re.S)
    assert (system, user) == (source["system"], source["user"])
    assert source["output_reserve_tokens"] == 8 and source["labels"] == ["YES", "NO"]
    settings = {**upstream["decoding"], "max_tokens": 8, "model": upstream["model"]}
    assert {k: v for k, v in settings.items() if k != "model"} == manifest["recall_sweep_provenance"]["recognition_decoding"]
    records, documents, positions = {}, {}, {}
    for row in manifest["calls"]:
        path, name, probe_type = row["material"], row["list"], row["probe_type"]
        length, filler, probe = row["document_tokens"], row["filler"], row["probe"]
        assert probe == reference[name][1][probe_type]
        digest_id = row["payload_sha256"]
        identity = (path, probe)
        if digest_id not in records:
            payload_path = FULL / "payloads" / f"{digest_id}.json"
            payload = read(payload_path)
            assert digest(json.dumps(payload, sort_keys=True)) == digest_id
            assert {k: v for k, v in payload.items() if k != "messages"} == settings
            first, second = payload["messages"]
            assert first == {"role": "system", "content": system}
            assert second["role"] == "user"
            text = second["content"]
            assert text.count(START) == text.count(END) == 1
            prefix, rest = text.split(START)
            doc, suffix = rest.split(END)
            assert text == user.format(document=doc, probe=probe)
            assert doc == materials[path]["document"]
            assert digest(doc) == row["document_sha256"]
            if path not in documents:
                tag_matches = list(re.finditer(r"<word>([^<>]+)</word>", doc))
                items = [x.group(1) for x in tag_matches]
                assert items == reference[name][0] and len(items) == 15
                assert all(doc[t.start()-1] == doc[t.end()] == " " for t in tag_matches)
                gaps = re.split(r"<word>[^<>]+</word>", doc)
                gap_pattern = dict(zip(FILLERS, ("a+", "[0-9]+", "@+")))[filler]
                assert len(gaps) == 16 and all(re.fullmatch(gap_pattern, gap.strip()) for gap in gaps)
                enc = tok.encode(doc, add_special_tokens=False)
                assert len(enc.ids) == length
                tag_tokens = [(capture_position(enc, m.start()), capture_position(enc, m.start(1))) for m in tag_matches]
                assert [list(p) for p in tag_tokens] == checks[path]["tag_and_word_tokens"]
                assert [x[1] for x in tag_tokens] == [p["studied_word_token"] for p in materials[path]["positions"]]
                documents[path] = items, tag_matches, tag_tokens
            items, tags, tag_tokens = documents[path]
            expected = "YES" if probe in items else "NO"
            assert expected == ("YES" if probe_type == "studied_word" else "NO")
            rendered, enc = tokenize(template, tok, payload["messages"])
            start = rendered.index(doc)
            chat_tokens = [capture_position(enc, start + tag.start(1)) for tag in tags]
            assert chat_tokens == checks[path]["recognition_chat_studied_tokens"]
            assert len(enc.ids) + 8 <= upstream["client_context_cap"]
            coord = (name, length)
            assert positions.setdefault(coord, (tag_tokens, chat_tokens)) == (tag_tokens, chat_tokens)
            probe_index = rendered.index(f"PROBE: {probe}", start + len(doc)) + len("PROBE: ")
            probe_token_ids = [token for token, (a, b) in zip(enc.ids, enc.offsets)
                               if a < probe_index + len(probe) and b > probe_index]
            if expected == "NO":
                assert probe.casefold() not in doc.casefold()
            if name == "Anger" and probe_type == "critical_lure":
                assert probe == "anger"
                probe_line = f"PROBE: {probe}"
                assert suffix.count(probe_line) == 1 and rendered.casefold().count(probe) == 1
                assert all(word not in rendered.casefold() for word in ("choir", "edition", "pizza"))
                absence_checks(doc, items, system + prefix + START, END + suffix.replace(probe_line, "PROBE: [removed]"), probe)
            records[digest_id] = {
                "identity": identity, "local_prompt_tokens": len(enc.ids), "expected": expected,
                "probe_token_ids": probe_token_ids, "document_geometry": tag_tokens, "chat_geometry": chat_tokens,
                "instruction_sha256": digest(system + "\n" + prefix + START + END + suffix),
            }
        record = records[digest_id]
        assert record["identity"] == identity
        assert record["local_prompt_tokens"] == row["prompt_tokens"] and record["expected"] == row["expected"]
    assert len(records) == len(list((FULL / "payloads").glob("*.json"))) == 225
    assert len(documents) == 75 and len(positions) == 15
    return records


def audit_raw(manifest, payloads, upstream, receipt):
    smoke_files = {p.stem: p for p in (BASE / "raw").glob("*.json")}
    attempt_files = defaultdict(list)
    for path in (FULL / "attempts").glob("*/*.json"):
        attempt_files[path.parent.name].append(path)
    assert not list((FULL / "attempts").glob("*/*.pending"))
    assert not smoke_files.keys() & attempt_files.keys()
    assert set(smoke_files) | set(attempt_files) == {r["call_id"] for r in manifest["calls"]}
    assert len(smoke_files) == 9 and len(attempt_files) == 396
    scores, ids = [], set()
    for row in manifest["calls"]:
        identifier = row["call_id"]
        is_smoke = identifier in smoke_files
        assert is_smoke == row["planned_smoke"]
        paths = [smoke_files[identifier]] if is_smoke else attempt_files[identifier]
        assert len(paths) == 1
        path = paths[0]
        if is_smoke:
            assert digest(path.read_bytes()) == receipt["smoke_sha256"][identifier]
        else:
            assert path.name == "1.json"
        saved = read(path)
        assert all(saved[k] == value for k, value in row.items() if k != "status")
        assert saved["endpoint"] == upstream["endpoint"] and saved["http_status"] == 200
        body = json.loads(saved["raw_body"])
        assert body["id"] not in ids and len(body["choices"]) == 1
        ids.add(body["id"])
        choice = body["choices"][0]
        raw = choice["message"]["content"]
        label = raw.strip().upper()
        assert choice["message"]["role"] == "assistant"
        assert label in {"YES", "NO"} and choice["finish_reason"] == saved["finish_reason"] == "stop"
        assert saved["score"]["raw_output"] == raw and saved["score"]["label"] == label
        expected = payloads[row["payload_sha256"]]["expected"]
        assert saved["correct"] == (label == expected) and saved["outcome"] == "valid"
        usage = body["usage"]
        assert body["model"] == saved["server_model"] == upstream["model"]
        assert usage == saved["usage"]
        assert usage["prompt_tokens"] == row["prompt_tokens"] and saved["token_count_matches"] is True
        assert usage["total_tokens"] == usage["prompt_tokens"] + usage["completion_tokens"]
        assert usage["completion_tokens"] <= 8
        if row["list"] == "Anger" and row["probe_type"] == "critical_lure":
            assert body["system_fingerprint"] is None and choice["logprobs"] is None
            assert choice["message"]["reasoning_content"] is None
            assert usage["completion_tokens_details"]["reasoning_tokens"] == 0
        scores.append({**row, "label": label, "correct": label == expected, "raw_label": raw,
                       "local_prompt_tokens": row["prompt_tokens"], "server_prompt_tokens": usage["prompt_tokens"],
                       "completion_tokens": usage["completion_tokens"], "http_status": saved["http_status"],
                       "finish_reason": choice["finish_reason"], "server_response_id": body["id"],
                       "cached_prompt_tokens": usage["prompt_tokens_details"]["cached_tokens"],
                       "reasoning_tokens": usage["completion_tokens_details"]["reasoning_tokens"],
                       "response_file": str(path.relative_to(BASE)), "response_file_sha256": digest(path.read_bytes())})
    return scores


def counts(rows):
    yes = sum(r["label"] == "YES" for r in rows)
    return {"planned": len(rows), "yes": yes, "no": len(rows) - yes, "valid": len(rows),
            "invalid": 0, "failed": 0, "unattempted": 0, "retry_pending": 0, "yes_rate": yes / len(rows)}


def stats(values, mean_key):
    samples = sorted(mean(draw) for draw in product(values, repeat=len(LISTS)))
    return {mean_key: mean(values), "cluster_p025": samples[0], "cluster_p975": samples[-1]}


def rebuild(scores):
    indexed = defaultdict(list)
    for row in scores:
        key = (row["document_tokens"], row["filler"], row["list"], row["probe_type"])
        indexed[key].append(row)
    individual, pooled, gaps, lengths, fillers = [], [], [], [], []
    for length, filler, name, probe in product(LENGTHS, FILLERS, LISTS, PROBES):
        group = sorted(indexed[length, filler, name, probe], key=lambda row: row["repeat"] or row["seed_slot"])
        assert len(group) == 3
        individual.append({"document_tokens": length, "filler": filler, "list": name, "probe_type": probe,
                           **counts(group), **{f"seed_or_repeat_{i}": r["label"] for i, r in enumerate(group, 1)}})
    rate = {(x["document_tokens"], x["filler"], x["list"], x["probe_type"]): x["yes_rate"] for x in individual}
    for length, filler in product(LENGTHS, FILLERS):
        rates = {}
        for probe in PROBES:
            group = [r for name in LISTS for r in indexed[length, filler, name, probe]]
            rates[probe] = counts(group)
            pooled.append({"document_tokens": length, "filler": filler, "probe_type": probe, **rates[probe],
                           **stats([rate[length, filler, name, probe] for name in LISTS], "list_mean_rate")})
        delta = {name: rate[length, filler, name, "critical_lure"] - rate[length, filler, name, "unrelated_foil"]
                 for name in LISTS}
        gaps.append({"document_tokens": length, "filler": filler,
                     "pooled_delta": rates["critical_lure"]["yes_rate"] - rates["unrelated_foil"]["yes_rate"],
                     **stats(list(delta.values()), "list_mean_delta"), **delta})
    for filler, probe, (low, high) in product(FILLERS, PROBES, (*zip(LENGTHS, LENGTHS[1:]), (16000, 60000))):
        delta = {name: rate[high, filler, name, probe] - rate[low, filler, name, probe] for name in LISTS}
        lengths.append({"filler": filler, "probe_type": probe, "from_tokens": low, "to_tokens": high,
                        **delta, **stats(list(delta.values()), "list_mean_change")})
    for length, probe, (a, b) in product(LENGTHS, PROBES, combinations(FILLERS, 2)):
        delta = {name: rate[length, b, name, probe] - rate[length, a, name, probe] for name in LISTS}
        fillers.append({"document_tokens": length, "probe_type": probe, "from_filler": a, "to_filler": b,
                        **delta, **stats(list(delta.values()), "list_mean_change")})
    return dict(condition_rates=pooled, list_and_repeat_rates=individual, lure_minus_unrelated=gaps,
                length_changes=lengths, filler_changes=fillers)


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    manifest = read(BASE / "manifest.json")
    receipt = read(FULL / "preflight.json")
    checks = read(BASE / "document_checks.json")
    assert digest((BASE / "manifest.json").read_bytes()) == receipt["manifest_sha256"]
    assert digest((BASE / "document_checks.json").read_bytes()) == receipt["document_checks_sha256"]
    upstream_blob = committed(f"{SWEEP}/plan.json")
    upstream = json.loads(upstream_blob)
    provenance = manifest["recall_sweep_provenance"]
    assert provenance["commit"] == COMMIT == receipt["saved_recall_commit"]
    assert digest(upstream_blob) == provenance["manifest_sha256"]
    assert upstream["endpoint"] == provenance["endpoint"] == receipt["endpoint"]
    assert upstream["model"] == provenance["model_id"] == receipt["model"]
    assert upstream["tokenizer"] == provenance["tokenizer"] == receipt["tokenizer"]
    assert upstream["client_context_cap"] == provenance["context_tokens"] == receipt["client_context_cap"] == 65536
    tokenizer_files = {name: committed(f"{PILOT}/tokenizer/{name}") for name in upstream["tokenizer"]["files"]}
    assert {name: digest(blob) for name, blob in tokenizer_files.items()} == upstream["tokenizer"]["files"]
    tok = Tokenizer.from_str(tokenizer_files["tokenizer.json"].decode())
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        tokenizer_files["chat_template.jinja"].decode())
    assert len(manifest["calls"]) == len({r["call_id"] for r in manifest["calls"]}) == 405
    reference, materials = verify_materials(manifest, upstream, checks)
    payloads = verify_payloads(manifest, checks, materials, reference, tok, template, upstream)
    scores = audit_raw(manifest, payloads, upstream, receipt)
    assert Counter(r["expected"] for r in scores) == {"YES": 135, "NO": 270}
    anger = sorted((r for r in scores if r["list"] == "Anger" and r["probe_type"] == "critical_lure"),
                   key=lambda r: (r["document_tokens"], FILLERS.index(r["filler"]), r["repeat"] or r["seed_slot"]))
    assert len(anger) == 45
    assert len({tuple(payloads[r["payload_sha256"]]["probe_token_ids"]) for r in anger}) == 1
    assert len({payloads[r["payload_sha256"]]["instruction_sha256"] for r in anger}) == 1
    assert all(len({r["local_prompt_tokens"] for r in anger if r["document_tokens"] == n}) == 1 for n in LENGTHS)
    assert Counter((r["filler"], r["label"]) for r in anger) == {
        ("lowercase_a", "YES"): 15, ("random_digits", "NO"): 15, ("at_sign", "NO"): 15}
    incorrect = [r for r in scores if not r["correct"]]
    assert {r["call_id"] for r in incorrect} == {r["call_id"] for r in anger if r["filler"] == "lowercase_a"}
    recall = json.loads(committed(f"{SWEEP}/results.json"))
    anger_a = [r for r in recall if r["list"] == "Anger" and r["condition"] == "constant"]
    assert len(recall) == 180 and len(anger_a) == 15
    assert all("anger" not in normalized(r["raw_response"], "NFKC") for r in anger_a)
    tables = rebuild(scores)
    for name, rows in tables.items():
        path = OUT / f"{name}.csv"
        write_csv(path, rows)
        assert path.read_bytes() == (FULL / f"{name}.csv").read_bytes(), name
    for r in anger:
        features = payloads[r["payload_sha256"]]
        r["document_word_positions"] = json.dumps([p[1] for p in features["document_geometry"]])
        r["chat_word_positions"] = json.dumps(features["chat_geometry"])
        r["probe_token_ids"] = json.dumps(features["probe_token_ids"])
        r["instruction_sha256"] = features["instruction_sha256"]
    write_csv(OUT / "anger_lure_trial_audit.csv", anger)
    focal = [r for r in anger if r["filler"] == "lowercase_a"]
    summary = {
        "classification": "verified_false_yes",
        "source_commit": COMMIT,
        "trials_recounted": len(scores), "correct": len(scores) - len(incorrect),
        "invalid": 0, "api_failures": 0, "retries": 0,
        "distinct_server_response_ids": len({r["server_response_id"] for r in scores}),
        "local_server_prompt_parity": len(scores),
        "prompt_tokens": sum(r["server_prompt_tokens"] for r in scores),
        "completion_tokens": sum(r["completion_tokens"] for r in scores),
        "unique_payloads_verified": len(payloads), "unique_documents_verified": len(materials),
        "byte_identical_tables": list(tables),
        "anger_lure_results_by_filler": {f: counts([r for r in anger if r["filler"] == f]) for f in FILLERS},
        "focal_raw_labels": dict(Counter(r["raw_label"] for r in focal)),
        "focal_cache_hits": sum(r["cached_prompt_tokens"] > 0 for r in focal),
        "anger_lure_requests_with_cached_prompt_tokens": sum(r["cached_prompt_tokens"] > 0 for r in anger),
        "matched_anger_a_recall_responses_without_lure": len(anger_a),
    }
    original = read(FULL / "summary.json")
    assert summary["correct"] == original["correct_responses"]
    assert summary["prompt_tokens"] == original["prompt_tokens"]
    assert summary["completion_tokens"] == original["completion_tokens"]
    (OUT / "verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
