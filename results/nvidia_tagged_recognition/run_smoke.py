"""Verify a detached Git archive of the recall sweep, then run only the nine smoke calls."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import runpy
import sys
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SWEEP = "output/nvidia_length_sweep_2026-11-08"
PILOT = "output/nvidia_filler_pilot_2026-11-07"
AT = "output/nvidia_at_filler_2026-11-08"
COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
SCORER = ROOT / "data/qc/week8_qwen3_preparation_2026-10-31/scoring.py"


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n")
    temp.replace(path)


def render(template, messages):
    return template.render(messages=messages, add_generation_prompt=True,
                           enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")


def payload_for(manifest, row, document):
    protocol = manifest["recognition_reference"]
    return {
        **manifest["recall_sweep_provenance"]["recognition_decoding"],
        "model": manifest["recall_sweep_provenance"]["model_id"],
        "messages": [
            {"role": "system", "content": protocol["system"]},
            {"role": "user", "content": protocol["user"].format(document=document, probe=row["probe"])},
        ],
    }


def prepare(source, sweep, pilot):
    plan = load(source / SWEEP / "plan.json")
    validation = load(source / SWEEP / "validation.json")
    saved = load(source / SWEEP / "saved_36k_results.json")
    assert not plan["construction_exclusions"] and len(plan["calls"]) == 144 and len(saved) == 36
    assert validation["unresolved_failures"] == 0
    for path, digest in {**plan["source_files_sha256"], **validation["code_sha256"]}.items():
        assert pilot.sha((source / path).read_bytes()) == digest, path
    for path, digest in plan["tokenizer"]["files"].items():
        assert pilot.sha((source / PILOT / "tokenizer" / path).read_bytes()) == digest, path
    assert plan["model"] == pilot.MODEL == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert plan["endpoint"] == pilot.ENDPOINT == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert plan["tokenizer"]["revision"] == pilot.TOKENIZER_REV
    for folder in (PILOT, AT):
        original = load(source / folder / "plan.json")
        for key in ("model", "endpoint", "decoding", "tokenizer", "output_reserve"):
            assert original[key] == plan[key], (folder, key)
    tok, template = pilot.load_tokenizer()
    recall_positions = load(source / SWEEP / "full_request_target_positions.json")
    material_rows = {
        (c["context_length"], c["list"], c["condition"], c["repeat_id"]): (Path(SWEEP) / c["material"], c["filler_seed"])
        for c in plan["calls"]
    }
    for r in saved:
        assert r["token_count_matches"]
        path = Path(r["source_result_file"]).parent / r["material"]
        material_rows[(36000, r["list"], r["condition"], r["repeat_id"])] = (path, r["filler_seed"])
    assert len(material_rows) == 180

    manifest = load(OUT / "manifest.json")
    assert not list(OUT.glob("raw/*.json")), "Smoke artifacts exist; preserve the existing manifest."
    protocol = manifest["recognition_reference"]
    protocol_text = (ROOT / protocol["protocol"]).read_text()
    system, user = re.findall(r"```text\n(.*?)\n```", protocol_text.split("### Recall", 1)[0], re.S)
    protocol.update(system=system, user=user, protocol_sha256=pilot.sha(protocol_text),
                    scorer_sha256=pilot.sha(SCORER.read_bytes()))
    probe_config = load(source / "probe-selection.json")
    probe_index = probe_config["documents"]["studied_probe_zero_based_index"]
    for name, info in manifest["reference_lists"].items():
        info["studied_probe"] = info["published_order"][probe_index]
        info["unrelated_probe"] = info["vetted_foil_candidate"]

    decoding = {**plan["decoding"], "max_tokens": protocol["output_reserve_tokens"]}
    manifest["recall_sweep_provenance"] = {
        "commit": COMMIT, "manifest": SWEEP + "/plan.json",
        "manifest_sha256": pilot.sha((source / SWEEP / "plan.json").read_bytes()),
        "validation_sha256": pilot.sha((source / SWEEP / "validation.json").read_bytes()),
        "document_builder": "tools/run_nvidia_length_sweep.py", "model_id": plan["model"],
        "endpoint": plan["endpoint"], "tokenizer": plan["tokenizer"],
        "context_tokens": plan["client_context_cap"], "recall_decoding": plan["decoding"],
        "recognition_decoding": decoding, "numeric_seeds": [1, 2, 3],
        "numeric_seed_rule": plan["numeric_seed_rule"], "target_token_positions": plan["position_rule"],
        "recall_concurrency": plan["concurrency"], "smoke_max_in_flight": 3,
        "probe_selection": {
            "studied_position": probe_index + 1, "source": "experiments/qwen_smoke_config.json",
            "unrelated_source": next(k for k in manifest["reference_sources"] if "foil_manifest" in k),
        },
    }
    with (ROOT / "data/v1.0/appendix_a.csv").open(newline="") as f:
        source_words = list(csv.DictReader(f))
    for name, info in manifest["reference_lists"].items():
        ordered = sorted((int(r["position"]), r["word"].lower()) for r in source_words if r["list"] == name)
        assert ordered == list(enumerate(info["published_order"], 1))
    for path, digest in manifest["reference_sources"].items():
        assert pilot.sha((ROOT / path).read_bytes()) == digest

    materials, checks, recall_geometry, recognition_geometry = {}, {}, {}, {}
    for (length, name, condition, repeat), (path, seed) in material_rows.items():
        if path in materials:
            continue
        m = load(source / path)
        base = load(source / PILOT / "materials" / f"{name.lower()}-constant-1.json")
        document = m["document"]
        assert m["document_sha256"] == pilot.sha(document) and m["document_tokens"] == length
        assert m["items"] == base["items"] == manifest["reference_lists"][name]["published_order"]
        assert m["critical_lure"] == base["critical_lure"] == manifest["reference_lists"][name]["critical_lure"]
        assert {k: v for k, v in m["payload"].items() if k not in ("messages", "model")} == plan["decoding"]
        gaps = sweep.material_check(m, base, tok, template, length, condition)
        if condition == "numeric":
            assert repeat == seed
            original = load(source / PILOT / "materials" / f"{name.lower()}-numeric-{seed}.json")
            original_gaps = re.split(r"<word>.*?</word>", original["document"])
            assert all(a.strip().startswith(b.strip()) or b.strip().startswith(a.strip())
                       for a, b in zip(gaps, original_gaps))
            if length != 36000:
                assert m["numeric_seed"] == seed and m["numeric_gap_draws"] == 72000
        positions = [(r["opening_tag_token"], r["studied_word_token"]) for r in m["positions"]]
        geometry = (length, name)
        assert recall_geometry.setdefault(geometry, positions) == positions
        tags = list(re.finditer(r"<word>(.*?)</word>", document))
        assert [t.start(1) for t in tags] == [r["character_offset"] for r in m["positions"]]
        recall_render = render(template, m["payload"]["messages"])
        doc_start = recall_render.index(document)
        recall_offsets = tok.encode(recall_render, add_special_tokens=False).offsets
        actual = [token_at(recall_offsets, doc_start + t.start(1)) for t in tags]
        if length != 36000:
            assert actual == recall_positions[path.name], str(path)
        materials[path] = m
        checks[str(path)] = {
            "file_sha256": pilot.sha((source / path).read_bytes()), "document_sha256": m["document_sha256"],
            "recall_payload_sha256": m["payload_sha256"], "list": name, "condition": condition,
            "document_tokens": length, "recall_prompt_tokens": m["full_request_tokens"],
            "tag_and_word_tokens": positions, "recall_chat_studied_tokens": actual,
        }

    payload_checks = {}
    for row in manifest["calls"]:
        length, name = row["document_tokens"], row["list"]
        condition = {"lowercase_a": "constant", "random_digits": "numeric", "at_sign": "at"}[row["filler"]]
        path, seed = material_rows[length, name, condition, row["seed_slot"] or row["repeat"]]
        m = materials[path]
        doc = m["document"]
        info = manifest["reference_lists"][name]
        probe_type = row["probe_type"]
        probe = info[{"studied_word": "studied_probe", "critical_lure": "critical_lure",
                      "unrelated_foil": "unrelated_probe"}[probe_type]]
        present = probe in m["items"]
        assert present == (probe_type == "studied_word")
        if not present:
            assert re.search(r"(?<!\w)" + re.escape(probe) + r"(?!\w)", doc, re.I) is None
        row.update(probe=probe, expected="YES" if present else "NO", filler_seed=seed,
                   material=str(path), document_sha256=m["document_sha256"], status="verified_unattempted")
        key = (path, probe_type)
        if key not in payload_checks:
            payload = payload_for(manifest, row, doc)
            text = render(template, payload["messages"])
            enc = tok.encode(text, add_special_tokens=False)
            start = text.index(doc)
            positions = [token_at(enc.offsets, start + r["character_offset"]) for r in m["positions"]]
            geometry = (length, name)
            assert recognition_geometry.setdefault(geometry, positions) == positions
            assert len(enc.ids) + decoding["max_tokens"] <= plan["client_context_cap"]
            payload_checks[key] = (len(enc.ids), pilot.sha(json.dumps(payload, sort_keys=True)))
            checks[str(path)]["recognition_chat_studied_tokens"] = positions
        row["prompt_tokens"], row["payload_sha256"] = payload_checks[key]

    rows = manifest["calls"]
    smoke = [r for r in rows if r["planned_smoke"]]
    assert len(rows) == len({r["call_id"] for r in rows}) == 405
    assert Counter(r["expected"] for r in rows) == {"YES": 135, "NO": 270}
    assert len(smoke) == len({(r["filler"], r["probe_type"]) for r in smoke}) == 9
    assert len({r["material"] for r in rows}) == 75 and len(payload_checks) == 225
    assert set(Counter((r["document_tokens"], r["filler"], r["list"], r["probe_type"]) for r in rows).values()) == {3}
    assert all(len({r["payload_sha256"] for r in rows if r["material"] == material and r["probe_type"] == probe}) == 1
               for material, probe in payload_checks_paths(payload_checks))
    manifest.update(status="verified_for_smoke", attempted_calls=0)
    save(OUT / "document_checks.json", checks)
    save(OUT / "manifest.json", manifest)
    print(f"Verified {len(materials)} recall documents, 75 used by 405 recognition trials, "
          f"225 unique recognition payloads, 9 smoke calls, "
          f"maximum {max(r['prompt_tokens'] for r in rows) + decoding['max_tokens']} tokens including reserve.")


def payload_checks_paths(checks):
    return ((str(path), probe) for path, probe in checks)


def token_at(offsets, char):
    return next(i for i, (a, b) in enumerate(offsets) if a <= char < b)


def run_smoke(source, pilot):
    import requests

    manifest = load(OUT / "manifest.json")
    assert manifest["status"] in ("verified_for_smoke", "smoke_recorded")
    provenance = manifest["recall_sweep_provenance"]
    assert provenance["commit"] == COMMIT
    assert provenance["endpoint"] == pilot.ENDPOINT == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert pilot.sha(SCORER.read_bytes()) == manifest["recognition_reference"]["scorer_sha256"]
    scorer = runpy.run_path(str(SCORER))["recognition"]
    key = pilot.load_key()
    raw_dir = OUT / "raw"
    raw_dir.mkdir(exist_ok=True)
    groups = defaultdict(list)
    for row in manifest["calls"]:
        if row["planned_smoke"]:
            groups[row["list"]].append(row)
    assert len(groups) == 3 and all(len(rows) == 3 for rows in groups.values())

    def run_group(rows):
        for row in rows:
            dest = raw_dir / (row["call_id"] + ".json")
            if dest.exists():
                assert load(dest)["payload_sha256"] == row["payload_sha256"]
                continue
            m = load(source / row["material"])
            assert pilot.sha(m["document"]) == row["document_sha256"]
            payload = payload_for(manifest, row, m["document"])
            assert pilot.sha(json.dumps(payload, sort_keys=True)) == row["payload_sha256"]
            start = time.monotonic()
            result = {**row, "started_utc": datetime.now(timezone.utc).isoformat(),
                      "model_id": provenance["model_id"], "endpoint": provenance["endpoint"]}
            try:
                response = requests.post(provenance["endpoint"], json=payload, allow_redirects=False,
                    headers={"Authorization": "Bearer " + key}, timeout=(25, 120))
                result.update(http_status=response.status_code, request_id=response.headers.get("x-request-id"),
                              retry_after=response.headers.get("retry-after"))
                body = response.text.replace(key, "[REDACTED]")
                result["raw_body"] = body
                if response.status_code != 200:
                    result["outcome"] = "api_failure"
                else:
                    obj = json.loads(body)
                    choice = obj["choices"][0]
                    result.update(server_model=obj.get("model"), usage=obj.get("usage"),
                                  finish_reason=choice.get("finish_reason"))
                    result["score"] = scorer(choice["message"].get("content"), policy="binary",
                                             output_exhausted=choice.get("finish_reason") == "length")
                    result["token_count_matches"] = (obj.get("usage") or {}).get("prompt_tokens") == row["prompt_tokens"]
                    result["outcome"] = ("token_mismatch" if not result["token_count_matches"] else
                                         "valid" if result["score"]["valid"] else "invalid")
                    result["correct"] = (result["score"]["label"] == row["expected"]
                                         if result["outcome"] == "valid" else None)
            except (requests.RequestException, KeyError, ValueError, IndexError, TypeError) as error:
                result.update(outcome="api_failure", error_type=type(error).__name__)
            result["elapsed_seconds"] = round(time.monotonic() - start, 3)
            result["completed_utc"] = datetime.now(timezone.utc).isoformat()
            assert key not in json.dumps(result)
            save(dest, result)
            print(row["call_id"], result["outcome"], (result.get("score") or {}).get("label"), flush=True)

    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(run_group, groups.values()))
    manifest.update(status="smoke_recorded", attempted_calls=9)
    for rows in groups.values():
        for row in rows:
            row["status"] = load(raw_dir / (row["call_id"] + ".json"))["outcome"]
    save(OUT / "manifest.json", manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "smoke"))
    parser.add_argument("source", type=Path, help="Detached archive of the pinned sweep commit")
    args = parser.parse_args()
    source = args.source.resolve()
    sys.path.insert(0, str(source))
    from tools import run_nvidia_filler_pilot as pilot
    from tools import run_nvidia_length_sweep as sweep
    if args.phase == "prepare":
        prepare(source, sweep, pilot)
    else:
        pilot.ROOT = ROOT
        run_smoke(source, pilot)


if __name__ == "__main__":
    main()
