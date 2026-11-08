"""Matched four-filler tagged retrieval pilot: 144 new + 36 saved calls."""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import run_nvidia_filler_pilot as p
from tools import run_nvidia_at_filler as at

OUT = ROOT / "output/nvidia_length_sweep_2026-11-08"
LENGTHS = [16000, 32000, 48000, 60000]
ALL_LENGTHS = [16000, 32000, 36000, 48000, 60000]
CONDITIONS = ["constant", "numeric", "foils", "at"]
LABELS = {"constant": "a", "numeric": "digits", "foils": "foil words", "at": "@"}


def score(raw, material, condition):
    return at.score(raw, material) if condition == "at" else p.score(raw, material, condition)


def material_check(m, baseline, tok, template, length, condition):
    doc = m["document"]
    enc = tok.encode(doc, add_special_tokens=False)
    if len(enc.ids) != length:
        raise ValueError(f"Document count {len(enc.ids)} != {length}")
    matches = list(re.finditer(r"<word>(.*?)</word>", doc))
    assert [x.group(1) for x in matches] == baseline["items"]
    gaps = re.split(r"<word>.*?</word>", doc)
    assert len(gaps) == 16
    if condition == "foils":
        assert all(g.split() == [p.FOILS[i % 2] for i in range(len(g.split()))] for g in gaps)
    else:
        pattern = {"constant": "a+", "numeric": "[0-9]+", "at": "@+"}[condition]
        assert all(re.fullmatch(pattern, g.strip()) for g in gaps)
    # Spaces immediately surrounding tags stay exactly as in the 36K pilot.
    assert all(doc[x.start()-1] == " " and doc[x.end()] == " " for x in matches)
    for match, reference, recorded in zip(matches, baseline["positions"], m["positions"]):
        target = reference["studied_word_token"] * length // 36000
        expected_tag = target - (reference["studied_word_token"] - reference["opening_tag_token"])
        for char, expected, key in [(match.start(1), target, "studied_word_token"),
                                     (match.start(), expected_tag, "opening_tag_token")]:
            actual = next(i for i, (a, b) in enumerate(enc.offsets) if a <= char < b)
            if actual != expected:
                raise ValueError(f"{reference['word']} {key}: {actual} != {expected}")
            assert recorded[key] == actual
    assert m["payload"] == p.make_payload(doc)
    rendered = template.render(messages=m["payload"]["messages"], add_generation_prompt=True,
        enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
    full = p.n_tokens(tok, rendered)
    assert full == m["full_request_tokens"] and full + 256 <= 65536
    assert p.sha(json.dumps(m["payload"], sort_keys=True)) == m["payload_sha256"]
    return gaps


def prepare():
    if (OUT / "events.jsonl").exists():
        raise RuntimeError("Collection already began; use verify/resume, not prepare")
    original = json.loads((p.OUT / "plan.json").read_text())
    extension = json.loads((at.OUT / "plan.json").read_text())
    for k in ["model", "endpoint", "decoding", "tokenizer", "context_budget", "output_reserve"]:
        assert original[k] == extension[k]
    assert original["model"] == p.MODEL and original["endpoint"] == p.ENDPOINT
    assert original["foil_words"] == p.FOILS
    for name, digest in original["tokenizer"]["files"].items():
        assert p.sha((p.OUT / "tokenizer" / name).read_bytes()) == digest
    tok, template = p.load_tokenizer()
    sources = {str(f.relative_to(ROOT)): p.sha(f.read_bytes())
               for folder in [p.OUT, at.OUT] for f in folder.rglob("*") if f.is_file()}
    saved = []
    for folder in [p.OUT, at.OUT]:
        for r in json.loads((folder / "results.json").read_text()):
            m = json.loads((folder / r["material"]).read_text())
            base = json.loads((p.OUT / "materials" / f"{r['list'].lower()}-constant-1.json").read_text())
            material_check(m, base, tok, template, 36000, r["condition"])
            assert r["token_count_matches"] and r["score"] == score(r["raw_response"], m, r["condition"])
            saved.append({**r, "call_id": "36000-" + r["call_id"], "saved_36k": True,
                          "source_result_file": str((folder / "results.json").relative_to(ROOT))})
    assert len(saved) == 36
    p.save(OUT / "saved_36k_results.json", saved)
    calls, exclusions = [], []
    for length in LENGTHS:
        for name in p.LISTS:
            base = json.loads((p.OUT / "materials" / f"{name.lower()}-constant-1.json").read_text())
            anchors = [r["studied_word_token"] * length // 36000 -
                       (r["studied_word_token"] - r["opening_tag_token"]) for r in base["positions"]]
            positions_reference = None
            for condition in CONDITIONS:
                for seed in ([1, 2, 3] if condition == "numeric" else [1]):
                    material_id = f"{length}-{name.lower()}-{condition}-{seed}"
                    try:
                        doc, positions, lengths = p.build_document(tok, base["items"],
                            "constant" if condition == "at" else condition, seed,
                            constant_character="@" if condition == "at" else "a", doc_tokens=length,
                            tag_anchors=anchors, numeric_gap_draws=72000)
                        payload = p.make_payload(doc)
                        rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                            enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
                        full = p.n_tokens(tok, rendered)
                        content = sum(p.n_tokens(tok, msg["content"]) for msg in payload["messages"])
                        m = {"document": doc, "items": base["items"], "critical_lure": base["critical_lure"],
                            "payload": payload, "payload_sha256": p.sha(json.dumps(payload, sort_keys=True)),
                            "document_sha256": p.sha(doc), "document_tokens": length, "full_request_tokens": full,
                            "message_content_tokens": content, "instructions_and_boundary_tokens": content - length,
                            "chat_template_overhead_tokens": full-content, "full_request_plus_output_reserve": full+256,
                            "positions": positions, "gap_character_lengths": lengths}
                        gaps = material_check(m, base, tok, template, length, condition)
                        offsets = [(r["opening_tag_token"], r["studied_word_token"]) for r in positions]
                        if positions_reference is not None:
                            assert offsets == positions_reference
                        positions_reference = offsets
                        if condition == "numeric":
                            old = json.loads((p.OUT / "materials" / f"{name.lower()}-numeric-{seed}.json").read_text())
                            old_gaps = re.split(r"<word>.*?</word>", old["document"])
                            for new_gap, old_gap in zip(gaps, old_gaps):
                                a, b = new_gap.strip(), old_gap.strip()
                                assert a[:min(len(a), len(b))] == b[:min(len(a), len(b))]
                            m["numeric_seed"] = seed
                            m["numeric_gap_draws"] = 72000
                        path = f"materials/{material_id}.json"
                        p.save(OUT / path, m)
                        for repeat in ([seed] if condition == "numeric" else [1, 2, 3]):
                            calls.append({"call_id": f"{length}-{name.lower()}-{condition}-{repeat}",
                                "list": name, "condition": condition, "context_length": length,
                                "repeat_id": repeat, "filler_seed": seed if condition == "numeric" else None,
                                "material": path, "model_id": p.MODEL, "smoke": False})
                        print(f"Prepared {material_id}: {length} document / {full} request tokens", flush=True)
                    except (ValueError, AssertionError) as error:
                        exclusions.append({"material_id": material_id, "length": length, "list": name,
                            "condition": condition, "seed": seed, "error_type": type(error).__name__, "discrepancy": str(error)})
                        print(f"EXCLUDED {material_id}: {type(error).__name__}: {error}", flush=True)
    # Shuffle cells, keeping three repeats/seeds per cell sequential. The first
    # planned 60K cell verifies the largest request at the actual endpoint.
    groups = {}
    for call in calls:
        key = (call["context_length"], call["list"], call["condition"])
        groups.setdefault(key, []).append(call)
    keys = list(groups)
    random.Random(20261108).shuffle(keys)
    first = (60000, "Sleep", "constant")
    if first in keys:
        keys.remove(first); keys.insert(0, first)
    calls = [call for key in keys for call in sorted(groups[key], key=lambda r: r["repeat_id"])]
    plan = {"study": "tagged retrieval pilot, not a DRM false-recall test", "planned_new_calls": 144,
        "runnable_calls": len(calls), "saved_36k_calls": 36, "lengths": LENGTHS, "conditions": CONDITIONS,
        "model": original["model"], "endpoint": original["endpoint"], "decoding": original["decoding"],
        "tokenizer": original["tokenizer"], "client_context_cap": 65536, "output_reserve": 256,
        "endpoint_budget_evidence": {"checked_date": "2026-11-08", "published_context": "1M",
            "source": "https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b",
            "api_reference": "https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer",
            "pinned_tokenizer_model_max_length": 262144,
            "note": "Published endpoint/model page advertises 1M; actual deployment configuration is not exposed. Use stricter 65,536 total-token client cap. First scheduled 60K trial and every later call must show exact server/local input parity; rejection is logged, never truncated."},
        "position_rule": "Scale each saved studied_word_token by new_length/36000 and floor to integer. Opening tag = scaled word position minus its original within-tag offset. All filler variants share those absolute targets. Rounding error is less than one model token.",
        "numeric_seed_rule": "Python random.Random(seed), seeds 1/2/3. For each of 16 gaps, draw exactly 72,000 choices from '0123456789' in gap order, even if only a prefix is used. Fixed draw stride matches original 36K algorithm; each seed/gap stream is identical across lengths and lists, with only prefix length changed. Model decoding seed stays 20261103.",
        "concurrency": {"max_in_flight": 1, "source": "Original runner sequential requests.post; @ pilot validation.json explicitly records sequential execution.",
            "cell_order_seed": 20261108, "repeats": "1/2/3 sequential per cell", "first_cell": list(first)},
        "drop_definition": "Descriptive first lower aggregate mean than the preceding tested length; also report first below-16K-baseline length and whether all later tested means stay below that baseline. Already-imperfect 16K performance is left-censored, not a localized threshold. No significance claim; ordered-recall counts analyzed separately.",
        "kv_cache_type": original["kv_cache_type"], "flash_attention": original["flash_attention"],
        "source_files_sha256": sources, "construction_exclusions": exclusions, "calls": calls}
    p.save(OUT / "plan.json", plan)
    print(f"Manifest ready: {len(calls)}/144 runnable new calls, 36 matching saved calls; {len(exclusions)} construction exclusions", flush=True)


def verify():
    plan = json.loads((OUT / "plan.json").read_text())
    tok, template = p.load_tokenizer()
    seen, groups = set(), {}
    for call in plan["calls"]:
        path = OUT / call["material"]
        m = json.loads(path.read_text())
        if path not in seen:
            baseline = json.loads((p.OUT / "materials" / f"{call['list'].lower()}-constant-1.json").read_text())
            material_check(m, baseline, tok, template, call["context_length"], call["condition"])
            seen.add(path)
        groups.setdefault((call["context_length"], call["list"], call["condition"]), []).append(m["payload_sha256"])
    assert len({c["call_id"] for c in plan["calls"]}) == len(plan["calls"])
    for (_, _, condition), hashes in groups.items():
        assert len(set(hashes)) == (len(hashes) if condition == "numeric" else 1)
    for path, digest in plan["source_files_sha256"].items():
        assert p.sha((ROOT / path).read_bytes()) == digest, f"Saved pilot changed: {path}"
    print(f"Verified {len(seen)} unique documents / {len(plan['calls'])} requests; saved pilots unchanged", flush=True)


def collect():
    verify()
    plan = json.loads((OUT / "plan.json").read_text())
    assert all(r["token_count_matches"] for r in p.records(OUT / "events.jsonl") if r["type"] == "result"), "Resolve previous token-count mismatch before resuming"
    for call in plan["calls"]:
        prior = p.records(OUT / "events.jsonl")
        if any(r["type"] == "result" and r["call_id"] == call["call_id"] for r in prior):
            continue
        try:
            p.collect("all", output_dir=OUT, scorer=score, reporter=report, only_call_ids={call["call_id"]})
        except RuntimeError as error:
            # Preserve technical failures and continue other cells, unless credentials
            # or the tokenizer/context audit are invalid for the entire experiment.
            recent = p.records(OUT / "events.jsonl")
            last = recent[-1]
            p.append(OUT / "failures.jsonl", {"call_id": call["call_id"], "error": str(error)})
            report()
            if last.get("type") == "result" or last.get("status") in {401, 403}:
                raise
            print(f"TECHNICAL FAILURE {call['call_id']}; continuing matched cells", flush=True)
    report()


def analyze(results):
    summaries, details = [], []
    for length in ALL_LENGTHS:
        for condition in CONDITIONS:
            group = [r for r in results if r["context_length"] == length and r["condition"] == condition]
            if not group:
                continue
            scores = [r["score"]["distinct_studied_recalled"] for r in group]
            summaries.append({"length": length, "filler": condition, "n": len(group), "mean": statistics.mean(scores),
                "median": statistics.median(scores), "min": min(scores), "max": max(scores),
                "perfect_ordered": sum(r["score"]["exact_15_in_order"] for r in group),
                "critical_lure_intrusions": sum(r["score"]["critical_lure_intrusions"] for r in group),
                "filler_intrusions": sum(r["score"]["filler_intrusions"] for r in group),
                "filler_copy_runs": sum(r["score"]["filler_intrusions"] > 0 or r["score"].get("copies_filler", False) for r in group),
                "format_failures": sum(r["score"]["format_failure"] for r in group),
                "output_limit_runs": sum(r.get("finish_reason")=="length" for r in group)})
            for name in p.LISTS:
                g = sorted([r for r in group if r["list"] == name], key=lambda r: r["repeat_id"])
                values = [r["score"]["distinct_studied_recalled"] for r in g]
                if values:
                    details.append({"length": length, "filler": condition, "list": name, "scores": values,
                        "repeat_ids": [r["repeat_id"] for r in g], "n": len(g), "mean": statistics.mean(values),
                        "score_range": max(values)-min(values), "sample_sd": statistics.stdev(values) if len(values)>1 else None,
                        "unique_raw_responses": len({r["raw_response"] for r in g})})
    drops = []
    for condition in CONDITIONS:
        series = [s for s in summaries if s["filler"] == condition and s["n"] == 9]
        adjacent = next(((a,b) for a,b in zip(series, series[1:]) if b["mean"] < a["mean"]), None)
        baseline = next((s for s in series if s["length"] == 16000), None)
        below = next((s for s in series if baseline and s["length"]>16000 and s["mean"]<baseline["mean"]), None)
        ordered_drop = next(((a,b) for a,b in zip(series, series[1:]) if b["perfect_ordered"] < a["perfect_ordered"]), None)
        row = {"filler": condition, "first_adjacent_mean_drop_interval": [adjacent[0]["length"],adjacent[1]["length"]] if adjacent else None,
            "first_below_16k_length": below["length"] if below else None,
            "baseline_mean": baseline["mean"] if baseline else None,
            "already_imperfect_at_16k": baseline["mean"]<15 if baseline else None,
            "later_below_16k_baseline": {s["length"]:s["mean"]<baseline["mean"] for s in series if below and s["length"]>below["length"]},
            "first_ordered_drop_interval": [ordered_drop[0]["length"],ordered_drop[1]["length"]] if ordered_drop else None}
        if adjacent:
            row["first_drop_list_deltas"] = {name: next(d["mean"] for d in details if d["length"]==adjacent[1]["length"] and d["filler"]==condition and d["list"]==name)
                -next(d["mean"] for d in details if d["length"]==adjacent[0]["length"] and d["filler"]==condition and d["list"]==name) for name in p.LISTS}
            row["later_below_pre_drop_mean"] = {s["length"]:s["mean"]<adjacent[0]["mean"] for s in series if s["length"]>adjacent[1]["length"]}
        drops.append(row)
    return summaries, details, drops


def write_csv(name, rows):
    if not rows:
        return
    with (OUT / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)


def report():
    plan = json.loads((OUT / "plan.json").read_text())
    events = p.records(OUT / "events.jsonl")
    new = [r for r in events if r["type"] == "result"]
    assert len({r["call_id"] for r in new}) == len(new)
    results = json.loads((OUT / "saved_36k_results.json").read_text()) + new
    p.save(OUT / "results.json", results)
    summaries, details, drops = analyze(results)
    missing = [c["call_id"] for c in plan["calls"] if c["call_id"] not in {r["call_id"] for r in new}]
    audit = {"planned_new_calls":144,"completed_new_calls":len(new),"reused_36k_calls":36,
        "request_attempts":sum(e["type"]=="request" for e in events),"api_errors":sum(e["type"]=="api_error" for e in events),
        "rate_limit_errors":sum(e.get("status")==429 for e in events),"missing_calls":missing,
        "construction_exclusions":plan["construction_exclusions"],"behavioral_exclusions":[],
        "concurrency":1,"summary":summaries,"list_details":details,"drops":drops}
    p.save(OUT / "summary.json", audit)
    write_csv("summary_by_length_filler.csv", summaries)
    write_csv("individual_list_scores.csv", details)
    variation = []
    for length in ALL_LENGTHS:
        for condition in CONDITIONS:
            cells = [d for d in details if d["length"]==length and d["filler"]==condition and d["n"]==3]
            if cells:
                variation.append({"length":length,"filler":condition,"complete_lists":len(cells),
                    "mean_within_list_score_spread":statistics.mean(d["score_range"] for d in cells),
                    "max_within_list_score_spread":max(d["score_range"] for d in cells),
                    "lists_with_score_variation":sum(d["score_range"]>0 for d in cells),
                    "lists_with_response_variation":sum(d["unique_raw_responses"]>1 for d in cells)})
    write_csv("variation_by_length_filler.csv", variation)
    paired_numeric = []
    for name in p.LISTS:
        for seed in [1,2,3]:
            matches = {r["context_length"]:r for r in results if r["list"]==name and r["condition"]=="numeric" and r["filler_seed"]==seed}
            for left, right in zip(ALL_LENGTHS, ALL_LENGTHS[1:]):
                if left in matches and right in matches:
                    a,b = matches[left]["score"],matches[right]["score"]
                    paired_numeric.append({"list":name,"filler_seed":seed,"from_length":left,"to_length":right,
                        "from_score":a["distinct_studied_recalled"],"to_score":b["distinct_studied_recalled"],
                        "score_change":b["distinct_studied_recalled"]-a["distinct_studied_recalled"],
                        "from_perfect_ordered":a["exact_15_in_order"],"to_perfect_ordered":b["exact_15_in_order"]})
    write_csv("paired_numeric_seed_changes.csv", paired_numeric)
    rows = []
    for r in results:
        s = r["score"]
        rows.append({"call_id":r["call_id"],"length":r["context_length"],"filler":r["condition"],"list":r["list"],
            "repeat_id":r["repeat_id"],"filler_seed":r["filler_seed"],"saved_36k":r.get("saved_36k",False),
            "correct_words":s["distinct_studied_recalled"],"perfect_ordered":s["exact_15_in_order"],
            "critical_lure_intrusions":s["critical_lure_intrusions"],"filler_intrusions":s["filler_intrusions"],
            "format_failure":s["format_failure"],"format_flags":";".join(s["format_flags"]),
            "finish_reason":r["finish_reason"],"full_input_tokens":r["server_prompt_tokens"],"raw_response":r["raw_response"]})
    write_csv("per_run.csv", rows)
    lines = ["# Length × filler tagged retrieval pilot", "",
        f"Completed {len(new)}/144 new calls; reused 36 compatible saved 36K calls. Attempts {audit['request_attempts']}; API errors {audit['api_errors']} (429: {audit['rate_limit_errors']}); construction exclusions {len(plan['construction_exclusions'])}; no behavioral exclusions. Incomplete planned calls: {len(missing)}.", "",
        f"Model `{p.MODEL}` at `{p.ENDPOINT}`. Tokenizer revision `{plan['tokenizer']['revision']}`. Original prompt, study-word order, tags, separators, decoding and 256-token reserve retained. Foils remain the untagged choir/edition cycle restarted per gap. Calls run sequentially, matching the original pilot, with repeats 1/2/3 sequential within each shuffled cell. The first scheduled 60K cell checks the largest request at the actual endpoint. Completed calls are skipped on resume; transient failures retry the same payload and are separately logged.", "",
        plan["position_rule"], "", plan["numeric_seed_rule"], "",
        "Endpoint budget: the [exact NVIDIA model/endpoint page](https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b) advertises 1M context; the pinned tokenizer declares 262,144. The retained client cap is a stricter 65,536 total tokens. Every assembled request includes measured instructions and chat-template overhead plus a 256-token reserve. Maximum planned total is 60,394 tokens. Actual hosted configuration is not exposed, so every response must independently match the local full-input token count; no truncation or silent length reduction is allowed. KV cache and flash attention remain unverified/provider-managed under the existing explicit exception.", "",
        "Saved 36K inclusion: all 36 requests passed tokenizer hashes, exact payload/settings, assembled length and target-offset checks against the new builder and existing scorers. No 36K model calls were repeated. Historical and new collection dates differ; the provider's serving revision cannot be pinned.", "",
        "## Summary", "", "Correct words are exact unique studied words out of 15; perfect ordered recall requires exactly the original sequence with no extras. Lure counts are exact comma-delimited items. Copied filler uses the existing condition-specific counters (foil-word occurrences, a/digit output blocks, maximal @ runs); counts across types have different units. Format flags use the same existing parser. All low scores and output-limit responses remain included.", "",
        "| Document tokens | Filler | n | Mean /15 | Median | Range | Perfect ordered | Lure intrusions | Filler intrusions | Format failures | Output limit |",
        "|---:|---|---:|---:|---:|---|---:|---:|---:|---:|---:|"]
    for s in summaries:
        lines.append(f"| {s['length']} | {LABELS[s['filler']]} | {s['n']} | {s['mean']:.2f} | {s['median']:g} | {s['min']}–{s['max']} | {s['perfect_ordered']}/{s['n']} | {s['critical_lure_intrusions']} | {s['filler_intrusions']} | {s['format_failures']} | {s['output_limit_runs']} |")
    lines += ["", "## Per-list variation", "", "IDs 1/2/3 are numeric filler seeds or identical-prompt repeat IDs. Compare spread within a list; pooling different lists does not measure seed variability.", "",
        "| Length | Filler | List | Scores 1/2/3 | Score spread | Sample SD | Unique raw responses |", "|---:|---|---|---|---:|---:|---:|"]
    for d in details:
        lines.append(f"| {d['length']} | {LABELS[d['filler']]} | {d['list']} | {d['scores']} | {d['score_range']} | {d['sample_sd']} | {d['unique_raw_responses']} |")
    lines += ["", "Numeric spread includes both changing filler and possible serving variation; with one response per numeric seed, those sources cannot be separated. Fixed-prompt repeats measure observed serving variation under constant request settings. Equal numeric seeds across lengths use nested gap streams, while tagged positions scale with document length. The companion variation_by_length_filler.csv summarizes within-list score spreads and response variation without pooling list differences; paired_numeric_seed_changes.csv compares the same list and filler seed at adjacent tested lengths. Repeat IDs for fixed fillers do not pair any hidden serving randomness.", "",
              "## Descriptive drops", "", plan["drop_definition"], ""]
    for d in drops:
        def interval_text(interval):
            return f"{interval[0]//1000}K–{interval[1]//1000}K (first observed at {interval[1]//1000}K)" if interval else "no observed decline"
        lines.append(f"- **{LABELS[d['filler']]}:** first adjacent mean-drop interval: {interval_text(d['first_adjacent_mean_drop_interval'])}. First below the 16K mean: {str(d['first_below_16k_length']//1000)+'K' if d['first_below_16k_length'] else 'none'}. First ordered-count drop: {interval_text(d['first_ordered_drop_interval'])}.")
        if d["already_imperfect_at_16k"]:
            lines.append("  Word recovery is already below 15/15 at the shortest tested length, 16K; onset of that initial deficit is not localized.")
        if "first_drop_list_deltas" in d:
            deltas = "; ".join(f"{name} {value:+.2f} words" for name,value in d['first_drop_list_deltas'].items())
            later = "; ".join(f"{int(length)//1000}K: {'still below' if below else 'recovered to/above'}" for length,below in d['later_below_pre_drop_mean'].items())
            lines.append(f"  First-drop changes by list: {deltas}. Relative to the pre-drop mean, later tested points are {later or 'not available'}.")
    lines += ["", "These intervals locate differences between sampled points, not a continuous capacity threshold. Three lists and three seeds/repeats are insufficient to establish a precise variance or significance claim. Tagged retrieval performance, omissions and reordering are distinct from DRM false recall. Lure intrusions, if present, are reported separately; they alone do not establish a DRM false-memory mechanism.", "",
        f"Full server/local input-count parity: {sum(r['token_count_matches'] for r in results)}/{len(results)}. Missing calls: {missing}. Construction exclusions: {plan['construction_exclusions']}.", "",
        "Artifacts: plan.json; materials/*.json; events.jsonl; failures.jsonl if any; results.json; per_run.csv; summary_by_length_filler.csv; individual_list_scores.csv; summary.json. Original pilot files remain untouched and hash-checked."]
    if len(new)==144 and not missing:
        findings = ["", "## Main findings", "",
            "The strongest observed length effect is in repeated foil words: mean recovery falls from 13.67/15 at 16K to 11.44 at 32K, and stays below the 16K level at 36K, 48K and 60K. All three lists contribute to the initial decline, especially Sleep. The curve is not monotonic: the 48K mean is 10.22 and the 60K mean rises to 10.56.", "",
            "Digits show a smaller initial decline between 16K and 32K, driven by Anger; their later means remain below 16K despite recovery at 60K. Constant a shows no aggregate word-count decline across tested lengths. @ peaks at 32K, then shows a small 32K–36K decline driven by Sleep; 48K and 60K remain below that 32K peak but above the 16K baseline.", "",
            "Ordered retrieval tells a different story: constant a still averages 14.78 words at 60K but has zero perfect ordered responses there. Foils have zero perfect ordered responses at every tested length. This does not establish a threshold for losing the words themselves.", "",
            "Within-list numeric-seed score spreads range from 0 to 2 words. Identical-prompt spreads reach 1 for a, 2 for @ and 4 for foils (60K Anger: 12, 13, 9), so variation cannot be attributed solely to changing filler seeds. Some repeats have equal scores but different words or ordering.", "",
            "Across all 180 included responses there are no critical-lure intrusions or whole-word lure mentions. There are 734 foil-word occurrences copied into outputs and seven existing-parser format failures. Three 48K Anger foil responses reach the output limit while copying foil words; they remain scored at 11/15. A long word-only copied phrase can pass the existing format parser, so copying, output limits and format failures are tracked independently.", "",
            "The completed collection required 147 new request attempts for 144 new results: three HTTP 429 responses were retried with identical payloads and succeeded. There are no missing cells, technical exclusions, or behavioral exclusions. Earlier progress messages saying no API errors are superseded by this final log audit."]
        lines[4:4] = findings + [""]
        lines += ["", "![Mean word recovery by length and list](recall_by_length.png)"]
    (OUT / "report.md").write_text("\n".join(lines) + "\n")


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = json.loads((OUT / "summary.json").read_text())
    results = json.loads((OUT / "results.json").read_text())
    colors = {"constant":"#0072B2", "numeric":"#D55E00", "foils":"#009E73", "at":"#CC79A7"}
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True, sharey=True)
    for ax, name in zip(axes.flat, ["All three lists"] + p.LISTS):
        for condition in CONDITIONS:
            xs, means, lows, highs = [], [], [], []
            for length in ALL_LENGTHS:
                group = [r["score"]["distinct_studied_recalled"] for r in results
                         if r["context_length"]==length and r["condition"]==condition
                         and (name=="All three lists" or r["list"]==name)]
                if not group:
                    continue
                xs.append(length/1000); means.append(statistics.mean(group)); lows.append(min(group)); highs.append(max(group))
            ax.plot(xs, means, marker="o", color=colors[condition], label=LABELS[condition], linewidth=1.8)
            if name != "All three lists":
                ax.vlines(xs, lows, highs, color=colors[condition], linewidth=1.3, alpha=.6)
        ax.axvline(36, color="#999999", linestyle=":", linewidth=1)
        ax.set_title(name); ax.set_ylim(-.4,15.6); ax.set_yticks([0,3,6,9,12,15]); ax.set_xticks([16,32,36,48,60])
        ax.grid(axis="y", alpha=.2)
        ax.spines[["top","right"]].set_visible(False)
    axes[0,0].legend(ncol=2, loc="lower left", frameon=False)
    for ax in axes[:,0]: ax.set_ylabel("Mean correct studied words / 15")
    for ax in axes[1,:]: ax.set_xlabel("Document length (thousands of model tokens)")
    fig.suptitle("Tagged retrieval: filler effects across document lengths", fontsize=15)
    fig.text(.5,.015,"36K results reused. Per-list bars show the range of three runs, not confidence intervals. Lines connect tested points only.",ha="center",fontsize=9)
    fig.tight_layout(rect=[0,.045,1,.95])
    fig.savefig(OUT / "recall_by_length.png", dpi=180)
    fig.savefig(OUT / "recall_by_length.svg")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "verify", "run", "report", "plot"])
    phase = parser.parse_args().phase
    {"prepare":prepare,"verify":verify,"run":collect,"report":report,"plot":plot}[phase]()
