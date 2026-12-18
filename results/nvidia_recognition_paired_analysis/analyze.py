"""Independent, offline pairing of the two frozen NVIDIA recognition runs."""
from collections import Counter
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import re
from statistics import mean
import subprocess

OUT = Path(__file__).resolve().parent
LIGHT = OUT.parent / "nvidia_tagged_recognition"
NANO = OUT.parent / "nvidia_nano_omni_recognition"
LIGHT_RAW = LIGHT / "full"
MATCH_FIELDS = ("call_id", "material", "document_sha256", "filler", "document_tokens",
                "filler_seed", "seed_slot", "repeat", "list", "probe_type", "probe", "expected")
LISTS = ("Sleep", "Anger", "Sweet")
PROBES = ("studied_word", "critical_lure", "unrelated_foil")
MODELS = ("lightning", "nano")
FILLERS = ("lowercase_a", "random_digits", "at_sign")
LENGTHS = (16000, 32000, 36000, 48000, 60000)


def load(path):
    return json.loads(path.read_text())


def sha(value):
    return hashlib.sha256(value).hexdigest()


def csv_out(name, rows):
    with (OUT / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def index(rows):
    keyed = {tuple(row[k] for k in MATCH_FIELDS): row for row in rows}
    assert len(keyed) == len({row["call_id"] for row in rows}) == len(rows) == 405
    return keyed


def verify_payloads(light_row, nano_row, config, cache):
    lhash, nhash = light_row["payload_sha256"], nano_row["payload_sha256"]
    assert nano_row["lightning_payload_sha256"] == lhash
    if lhash in cache:
        assert cache[lhash] == nhash
        return
    ldata = load(LIGHT_RAW / "payloads" / f"{lhash}.json")
    ndata = load(NANO / "payloads" / f"{nhash}.json")
    assert ldata["model"] == config["lightning"]["model"]
    assert ndata == {**ldata, "model": config["nano"]["model"]}
    for payload, digest in ((ldata, lhash), (ndata, nhash)):
        assert sha(json.dumps(payload, sort_keys=True).encode()) == digest
        assert {k: v for k, v in payload.items() if k not in {"model", "messages"}} == config["lightning"]["decoding"]
    content = ldata["messages"][1]["content"]
    doc, suffix = content.split("\nSTUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END\n", 1)
    assert sha(doc.encode()) == light_row["document_sha256"]
    probe = light_row["probe"]
    assert f"\nPROBE: {probe}\n" in suffix
    words = re.findall(r"<word>(.*?)</word>", doc)
    assert len(words) == 15
    expected = "YES" if probe in words else "NO"
    assert expected == light_row["expected"] == ("YES" if light_row["probe_type"] == "studied_word" else "NO")
    if expected == "NO":
        assert probe.casefold() not in doc.casefold()
    cache[lhash] = nhash


def response(path, row, config):
    record = load(path)
    assert all(record[k] == row[k] for k in MATCH_FIELDS)
    assert record["payload_sha256"] == row["payload_sha256"]
    assert record["endpoint"] == config["endpoint"]
    if record.get("http_status") != 200:
        assert record["outcome"] == "failure" and "score" not in record and "raw_body" not in record
        assert record["error_reason"] == "ReadTimeout" and not record["retryable"]
        return record, None, {}
    body = json.loads(record["raw_body"])
    assert body["model"] == record["server_model"] == config["model"]
    choice = body["choices"][0]
    raw = choice["message"]["content"]
    label = raw.strip().upper()
    assert label in {"YES", "NO"} and choice["finish_reason"] == record["finish_reason"] == "stop"
    assert record["score"]["valid"] and record["score"]["label"] == label
    assert record["score"]["raw_output"] == raw and record["outcome"] == "valid"
    assert not record["score"]["output_exhausted"]
    usage = body["usage"]
    assert usage == record["usage"] and usage["prompt_tokens"] == row["prompt_tokens"]
    assert usage["completion_tokens"] <= config["decoding"]["max_tokens"]
    assert usage["completion_tokens_details"]["reasoning_tokens"] == 0
    assert not choice["message"].get("reasoning_content")
    return record, label, body


def match():
    lm, nm = [load(p / "manifest.json") for p in (LIGHT, NANO)]
    assert sha((LIGHT / "manifest.json").read_bytes()) == nm["lightning_manifest_sha256"]
    cfg = {"lightning": load(LIGHT_RAW / "preflight.json"), "nano": load(NANO / "configuration.json")}
    assert cfg["lightning"]["endpoint"] == cfg["nano"]["endpoint"]
    assert cfg["lightning"]["decoding"] == cfg["nano"]["decoding"]
    lrows, nrows = index(lm["calls"]), index(nm["calls"])
    assert lrows.keys() == nrows.keys()
    saved = {(r["call_id"], r["attempt"]): r for r in map(json.loads, (NANO / "raw_responses.jsonl").read_text().splitlines())}
    assert len(saved) == len(list(NANO.glob("attempts/*/*.json"))) == 417
    results, cache = [], {}
    ids = {model: set() for model in MODELS}
    for key, lr in lrows.items():
        nr = nrows[key]
        verify_payloads(lr, nr, cfg, cache)
        call = lr["call_id"]
        lpath = LIGHT / "raw" / f"{call}.json" if lr["planned_smoke"] else LIGHT_RAW / "attempts" / call / "1.json"
        paths = sorted((NANO / "attempts" / call).glob("*.json"))
        assert [p.name for p in paths] == [f"{i}.json" for i in range(1, len(paths)+1)]
        for i, path in enumerate(paths, 1):
            attempt = load(path)
            assert saved[call, i] == attempt
            assert attempt["call_id"] == call and attempt["payload_sha256"] == nr["payload_sha256"]
            if i < len(paths):
                assert attempt["http_status"] == 429 and attempt["retryable"]
        row = dict(zip(MATCH_FIELDS, key))
        for model, path, manifest_row in (("lightning", lpath, lr), ("nano", paths[-1], nr)):
            record, label, body = response(path, manifest_row, cfg[model])
            if body:
                assert body["id"] not in ids[model]
                ids[model].add(body["id"])
            row.update({f"{model}_{name}": value for name, value in {
                "label": label, "raw_label": record.get("score", {}).get("raw_output"),
                "stop": record.get("finish_reason"), "server_id": body.get("id"),
                "prompt_tokens": body.get("usage", {}).get("prompt_tokens"),
                "completion_tokens": body.get("usage", {}).get("completion_tokens"),
                "cached_prompt_tokens": (body.get("usage", {}).get("prompt_tokens_details") or {}).get("cached_tokens"),
                "fingerprint": body.get("system_fingerprint"), "model_revision": body.get("model_revision") or body.get("model_version"),
                "response_file": str(path.relative_to(OUT.parent)), "response_file_sha256": sha(path.read_bytes()),
                "payload_sha256": manifest_row["payload_sha256"], "status": record.get("http_status"),
                "error": record.get("error_reason"), "correct": label == row["expected"] if label else None,
            }.items()})
        row["nano_attempts"] = len(paths)
        row["paired"] = row["nano_label"] is not None
        if row["paired"]:
            assert row["nano_prompt_tokens"] == row["lightning_prompt_tokens"]
        results.append(row)
    assert len(cache) == len(set(cache.values())) == 225
    assert len({r["document_sha256"] for r in results}) == 75
    assert {model: len(values) for model, values in ids.items()} == {"lightning": 405, "nano": 404}
    return results, cfg, nm["source_commit"]


def rates(group):
    result = {"paired_n": len(group)}
    for model in MODELS:
        for name, rows in (("all", group), *( (p, [r for r in group if r["probe_type"] == p]) for p in PROBES)):
            yes = sum(r[f"{model}_label"] == "YES" for r in rows)
            result.update({f"{model}_{name}_n": len(rows), f"{model}_{name}_yes": yes,
                           f"{model}_{name}_yes_rate": yes / len(rows) if rows else None})
        correct = sum(r[f"{model}_correct"] for r in group)
        result[f"{model}_correct"] = correct
        result[f"{model}_accuracy"] = correct / len(group) if group else None
    for left, right in product(("YES", "NO"), repeat=2):
        result[f"lightning_{left}_nano_{right}"] = sum(
            (r["lightning_label"], r["nano_label"]) == (left, right) for r in group)
    return result


def strata(paired, missing):
    groups = [
        ("overall", {}, paired),
        *((field, {field: value}, [r for r in paired if r[field] == value])
          for field, levels in (("filler", FILLERS), ("document_tokens", LENGTHS), ("list", LISTS))
          for value in levels),
        *(("filler_length", {"filler": filler, "document_tokens": n},
           [r for r in paired if (r["filler"], r["document_tokens"]) == (filler, n)])
          for filler, n in product(FILLERS, LENGTHS)),
        *(("list_filler_length", {"list": name, "filler": filler, "document_tokens": n},
           [r for r in paired if (r["list"], r["filler"], r["document_tokens"]) == (name, filler, n)])
          for name, filler, n in product(LISTS, FILLERS, LENGTHS)),
    ]
    return [{"group": label, **{k: fields.get(k) for k in ("list", "filler", "document_tokens")},
             "missing_n": sum(all(r[k] == v for k, v in fields.items()) for r in missing), **rates(group)}
            for label, fields, group in groups]


def cluster_ranges(rows):
    result = []
    for name in ("all_yes", "accuracy", *PROBES):
        differences = {}
        for drm in LISTS:
            group = [r for r in rows if r["list"] == drm and (name in ("all_yes", "accuracy") or r["probe_type"] == name)]
            if name == "accuracy":
                differences[drm] = mean(int(r["nano_correct"]) - int(r["lightning_correct"]) for r in group)
            else:
                differences[drm] = mean(int(r["nano_label"] == "YES") - int(r["lightning_label"] == "YES") for r in group)
        values = list(differences.values())
        draws = sorted(mean(draw) for draw in product(values, repeat=3))
        result.append({"metric": name, **differences, "list_balanced_delta": mean(values),
                       "cluster_p025": draws[0], "cluster_p975": draws[-1],
                       **{f"omit_{drm}": mean(v for k, v in differences.items() if k != drm) for drm in LISTS}})
    return result


def recall_context(errors, commit):
    path = "output/nvidia_length_sweep_2026-11-08/results.json"
    recalled = json.loads(subprocess.check_output(["git", "show", f"{commit}:{path}"]))
    keyed = {(r["list"], r["context_length"], r["condition"], r["repeat_id"]): r for r in recalled}
    assert len(keyed) == len(recalled) == 180
    conditions = dict(zip(FILLERS, ("constant", "numeric", "at")))
    evidence = []
    for row in errors:
        slot = row["filler_seed"] or row["repeat"]
        r = keyed[row["list"], row["document_tokens"], conditions[row["filler"]], slot]
        source = (r["source_result_file"].rsplit("/", 1)[0] if r.get("saved_36k") else path.rsplit("/", 1)[0])
        material = f"{source}/{r['material']}"
        assert material == row["material"]
        m = json.loads(subprocess.check_output(["git", "show", f"{commit}:{material}"]))
        assert m["document_sha256"] == row["document_sha256"]
        tokens = [item.strip().casefold() for item in r["raw_response"].split(",")]
        position = next((p["studied_word_token"] for p in m["positions"] if p["word"] == row["probe"]), None)
        evidence.append({**row, "error_type": "nano_studied_miss" if row["expected"] == "YES" else "lightning_lure_false_yes",
                         "studied_probe_doc_token_position": position, "diya_recall_call_id": r["call_id"],
                         "diya_recall_exact_probe_returned": row["probe"].casefold() in tokens,
                         "diya_recall_raw_response": r["raw_response"]})
    return evidence


def main():
    rows, cfg, commit = match()
    paired = [r for r in rows if r["paired"]]
    missing = [r for r in rows if not r["paired"]]
    assert len(paired) == 404 and len(missing) == 1
    assert missing[0]["nano_error"] == "ReadTimeout"
    discordant = [r for r in paired if r["nano_label"] != r["lightning_label"]]
    evidence = recall_context(discordant, commit)
    matrices = []
    for model, probe in product(MODELS, PROBES):
        group = [r for r in paired if r["probe_type"] == probe]
        yes = sum(r[f"{model}_label"] == "YES" for r in group)
        matrices.append({"model": model, "probe_type": probe, "expected": group[0]["expected"],
                         "yes": yes, "no": len(group) - yes, "n": len(group)})
    csv_out("paired_trials.csv", rows)
    csv_out("disagreements.csv", evidence)
    csv_out("confusion_matrices.csv", matrices)
    csv_out("stratified_rates.csv", strata(paired, missing))
    clusters = cluster_ranges(paired)
    csv_out("list_cluster_uncertainty.csv", clusters)
    metadata = {}
    for model in MODELS:
        responded = [r for r in rows if r[f"{model}_label"] is not None]
        metadata[model] = {
            "model": cfg[model]["model"], "decoding": cfg[model]["decoding"],
            "client_context_cap": cfg[model]["client_context_cap"],
            "stop_reasons": dict(Counter(r[f"{model}_stop"] for r in responded)),
            "completion_tokens": dict(Counter(r[f"{model}_completion_tokens"] for r in responded)),
            "raw_labels": dict(Counter(r[f"{model}_raw_label"] for r in responded)),
            "fingerprints": sorted({str(r[f"{model}_fingerprint"]) for r in responded}),
            "model_revisions": sorted({str(r[f"{model}_model_revision"]) for r in responded}),
        }
    result = {"paired": len(paired), "excluded": {r["call_id"]: r["nano_error"] for r in missing},
              "all_pairs": rates(paired), "confusion": matrices, "cluster_ranges": clusters,
              "metadata": metadata, "matched_source_commit": commit,
              "studied_misses_by_list_and_length": [
                  {"list": name, "document_tokens": n, "misses": sum(r["error_type"] == "nano_studied_miss" and
                   (r["list"],r["document_tokens"]) == (name,n) for r in evidence)} for name,n in product(LISTS,(48000,60000))],
              "studied_misses_recalled_by_diya": sum(r["diya_recall_exact_probe_returned"] and r["error_type"] == "nano_studied_miss" for r in evidence)}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Matched", len(rows), "stimulus IDs and", len(paired), "valid pairs.",
          len(discordant), "paired disagreements. Timeout scored separately.")


if __name__ == "__main__":
    main()
