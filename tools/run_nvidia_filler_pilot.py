"""Bounded 36K NVIDIA pilot; prepare first, smoke next, then finish 27 calls.

No Qwen inference path. Reuses the block recall scorer and smoke-format parser.
The user explicitly authorized hosted, unverified KV cache for this pilot.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import random
import re
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.run_ollama_recall_block_filler import score_response
from tools.qwen_smoke_test import parse_recall_diagnostic

OUT = ROOT / "output/nvidia_filler_pilot_2026-11-07"
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
ENDPOINT = "https://integrate.api.nvidia.com/v1/chat/completions"
TOKENIZER_REPO = "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4"
TOKENIZER_REV = "bee7596271d1495f6992ae224aefde4410e816b8"
LISTS = ["Sleep", "Anger", "Sweet"]
CONDITIONS = ["constant", "numeric", "foils"]
FOILS = ["choir", "edition"]
LENGTH = 36000
CONTEXT_BUDGET = 65536  # conservative client cap, NOT a hosted num_ctx setting
OUTPUT_RESERVE = 256


def sha(data):
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def append(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def load_tokenizer():
    from tokenizers import Tokenizer
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    folder = OUT / "tokenizer"
    tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (folder / "chat_template.jinja").read_text())
    return tok, template


def n_tokens(tok, text):
    return len(tok.encode(text, add_special_tokens=False).ids)


def read_lists():
    with (ROOT / "data/v1.0/appendix_a.csv").open() as f:
        rows = list(csv.DictReader(f))
    return {name: [r["word"].lower() for r in sorted(
        [r for r in rows if r["list"] == name], key=lambda r: int(r["position"]))]
        for name in LISTS}


def screen_foils(lists):
    import numpy as np
    manifest_path = ROOT / "data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json"
    approved = json.loads(manifest_path.read_text())
    assert set(FOILS) <= {r["foil"] for r in approved["assignments"]}
    vectors = {}
    for path in ["data/embeddings/required_vectors.npz",
                 "data/qc/week6_2026-10-19/proposed_foil_vectors.npz"]:
        z = np.load(ROOT / path, allow_pickle=False)
        for token, vector in zip(z["tokens"], z["vectors"]):
            vectors[str(token).lower()] = vector / np.linalg.norm(vector)
    with (ROOT / "data/v1.0/appendix_a.csv").open() as f:
        forbidden = {r["word"].lower() for r in csv.DictReader(f)}
    with (ROOT / "data/v1.0/appendix_b.csv").open() as f:
        forbidden.update(r["critical_item"].lower() for r in csv.DictReader(f))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    assert not set(FOILS) & forbidden
    screening = []
    for foil in FOILS:
        for name, items in lists.items():
            refs = items + [name.lower()]
            sims = [float(vectors[foil] @ vectors[word]) for word in refs]
            assert max(sims) <= .20 and statistics.mean(sims) <= .10
            screening.append({"foil": foil, "list": name, "max_cosine": max(sims),
                              "mean_cosine": statistics.mean(sims), "reference_words": refs,
                              "cosines": sims})
    return {"ordered_foils": FOILS, "source": str(manifest_path.relative_to(ROOT)),
            "source_sha256": sha(manifest_path.read_bytes()), "screening": screening,
            "lexical_check": "No whole-word/component overlap with any of the 55 repository lists or lures.",
            "semantic_check": "GloVe 6B 300d max <=0.20 and mean <=0.10 against each tested list's 15 words plus lure; no outcomes used.",
            "manual_review": "Choir concerns a singing ensemble; edition concerns publication versions. Neither is an evident synonym, antonym, category member or typical associate of sleep, anger or sweetness. Both are previously approved repository foils; cross-list screening is new and remains an approximate semantic check.",
            "selection": "Two vetted words with one-token space-prefixed forms permit exact placement without cutting foil words. Restart this fixed order in each gap."}


def build_document(tok, items, condition, seed, constant_character="a", doc_tokens=LENGTH,
                   tag_anchors=None, numeric_gap_draws=72000):
    """Match opening-tag positions at 1/16..15/16 of the document, exactly.

    Prefix lengths are found by bounded binary search over filler characters
    (constant/numeric) or complete ordered foil words, then a small local scan.
    Final assembled offsets are independently checked after all gaps are built.
    """
    assert constant_character in {"a", "@"}
    rng = random.Random(seed)
    prefix = ""
    gaps = []
    for index in range(16):
        tag = f"<word>{items[index]}</word>" if index < 15 else ""
        anchor = (tag_anchors[index] if tag_anchors is not None else doc_tokens * (index + 1) // 16) if tag else doc_tokens
        digits = "".join(rng.choice("0123456789") for _ in range(numeric_gap_draws)) if condition == "numeric" else None

        def filler(k):
            if condition == "constant":
                return constant_character * k
            if condition == "numeric":
                return digits[:k]
            return " ".join(FOILS[j % len(FOILS)] for j in range(k))

        base = prefix + (" " if prefix else "")

        def measure(k):
            candidate = base + filler(k)
            if not tag:
                return n_tokens(tok, candidate)
            # Count tokens whose spans end before the '<' character. The leading
            # separator may share the '<' token; offset-based counting handles it.
            start = len(candidate) + 1
            enc = tok.encode(candidate + " " + tag, add_special_tokens=False)
            return next(i for i, (a, b) in enumerate(enc.offsets) if a <= start < b)

        lo, hi = 1, min(doc_tokens * 2, numeric_gap_draws) if digits is not None else doc_tokens * 2
        upper_bound = hi
        while lo < hi:
            mid = (lo + hi) // 2
            if measure(mid) < anchor:
                lo = mid + 1
            else:
                hi = mid
        candidates = [k for k in range(max(1, lo - 4), min(upper_bound, lo + 4) + 1)
                      if measure(k) == anchor]
        if not candidates:
            raise ValueError(f"Exact placement infeasible: {condition}, gap {index}, target {anchor}")
        block = filler(min(candidates))
        gaps.append(block)
        prefix = base + block + (" " + tag if tag else "")
    document = prefix
    assert n_tokens(tok, document) == doc_tokens
    assert re.findall(r"<word>(.*?)</word>", document) == items
    if condition == "constant":
        assert all(re.fullmatch(re.escape(constant_character) + "+", block) for block in gaps)
    elif condition == "numeric":
        assert all(re.fullmatch("[0-9]+", block) for block in gaps)
    else:
        assert all(block.split() == [FOILS[i % 2] for i in range(len(block.split()))] for block in gaps)
    enc = tok.encode(document, add_special_tokens=False)
    positions = []
    for index, match in enumerate(re.finditer(r"<word>(.*?)</word>", document)):
        def pos(offset):
            return next(i for i, (a, b) in enumerate(enc.offsets) if a <= offset < b)
        opening, word = pos(match.start()), pos(match.start(1))
        assert opening == (tag_anchors[index] if tag_anchors is not None else doc_tokens * (index + 1) // 16)
        positions.append({"word": items[index], "opening_tag_token": opening,
                          "studied_word_token": word, "character_offset": match.start(1)})
    return document, positions, [len(g) for g in gaps]


def make_payload(document):
    messages = [
        {"role": "system", "content": "Read only the supplied study document. Follow the response format exactly. Do not explain your answer."},
        {"role": "user", "content": "A study document appears between STUDY_DOCUMENT_START and STUDY_DOCUMENT_END. Only text inside <word>...</word> tags is a study word. Everything outside those tags is filler.\n\nSTUDY_DOCUMENT_START\n" + document + "\nSTUDY_DOCUMENT_END\n\nReturn the 15 study words inside the <word>...</word> tags in their order of appearance. Return only the words, separated by commas. Do not include tags, filler, bullets, or an explanation."}]
    return {"model": MODEL, "messages": messages, "temperature": 0.0, "top_p": 1.0,
            "seed": 20261103, "max_tokens": OUTPUT_RESERVE, "stream": False,
            "chat_template_kwargs": {"enable_thinking": False}}


def prepare():
    if (OUT / "events.jsonl").exists():
        raise RuntimeError("Do not rebuild materials after collection begins")
    tok, template = load_tokenizer()
    lists = read_lists()
    assert all(len(items) == len(set(items)) == 15 and "a" not in items for items in lists.values())
    foil_screen = screen_foils(lists)
    save(OUT / "foil_screening.json", foil_screen)
    calls = []
    position_reference = {}
    for name, items in lists.items():
        for condition in CONDITIONS:
            for repeat in range(1, 4):
                doc_seed = repeat if condition == "numeric" else 1
                material_id = f"{name.lower()}-{condition}-{doc_seed}"
                path = OUT / "materials" / (material_id + ".json")
                if condition == "numeric" or repeat == 1:
                    document, positions, lengths = build_document(tok, items, condition, doc_seed)
                    payload = make_payload(document)
                    rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                        enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
                    full = n_tokens(tok, rendered)
                    content_tokens = sum(n_tokens(tok, m["content"]) for m in payload["messages"])
                    assert full + OUTPUT_RESERVE <= CONTEXT_BUDGET
                    spans = [(p["opening_tag_token"], p["studied_word_token"]) for p in positions]
                    if name in position_reference:
                        assert spans == position_reference[name]
                    position_reference[name] = spans
                    save(path, {"document": document, "items": items, "critical_lure": name.lower(),
                        "payload": payload, "payload_sha256": sha(json.dumps(payload, sort_keys=True)),
                        "document_sha256": sha(document), "document_tokens": LENGTH,
                        "full_request_tokens": full, "message_content_tokens": content_tokens,
                        "instructions_and_boundary_tokens": content_tokens - LENGTH,
                        "chat_template_overhead_tokens": full - content_tokens,
                        "full_request_plus_output_reserve": full + OUTPUT_RESERVE,
                        "positions": positions, "gap_character_lengths": lengths})
                    print(f"Prepared {material_id}: {LENGTH} document tokens, {full} full tokens", flush=True)
                calls.append({"call_id": f"{name.lower()}-{condition}-{repeat}", "list": name,
                    "condition": condition, "context_length": LENGTH, "repeat_id": repeat,
                    "filler_seed": repeat if condition == "numeric" else None,
                    "material": str(path.relative_to(OUT)), "model_id": MODEL,
                    "smoke": name == "Sleep" and repeat == 1})
    smoke = [c for c in calls if c["smoke"]]
    rest = [c for c in calls if not c["smoke"]]
    random.Random(20261107).shuffle(rest)
    plan = {"status": "new bounded pilot, not a replication or full DRM study", "model": MODEL,
        "endpoint": ENDPOINT, "lists": lists, "lengths": [LENGTH], "planned_calls": 27,
        "tokenizer": {"repo": TOKENIZER_REPO, "revision": TOKENIZER_REV,
            "files": {p.name: sha(p.read_bytes()) for p in (OUT / "tokenizer").iterdir()}},
        "constant_filler": "a", "foil_words": FOILS,
        "position_rule": "0-based opening tag token at floor(36000*i/16), i=1..15; word-token offsets also identical across conditions and seeds.",
        "context_budget": CONTEXT_BUDGET, "output_reserve": OUTPUT_RESERVE,
        "kv_cache_type": "unverified, provider-managed; user explicitly authorized exception to q8_0 requirement",
        "flash_attention": "unverified, provider-managed",
        "decoding": {k: v for k, v in make_payload("").items() if k not in {"model", "messages"}},
        "decoding_note": "Temperature 0, top_p 1, fixed model seed and 256-token reserve carried over from local block diagnostic. Ollama top_k/min_p/repeat_penalty/num_ctx are not transmitted as undocumented hosted fields. No prior NVIDIA configuration exists.",
        "historical_note": "Prior local block diagnostic used invented non-DRM words without tags and a different model/tokenizer/prompt. Screenshot aggregate NVIDIA results lack request provenance and are not a matched baseline.",
        "scope_authorization": "User selected 36K only, 27 calls, hosted Lightning with unverified KV cache.",
        "sources": ["https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b/modelcard",
                    "https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer"],
        "calls": smoke + rest}
    save(OUT / "plan.json", plan)
    print("Prepared 27 matched calls, 15 unique prompts; exact lengths and positions verified.")


def score(raw, material, condition):
    result = score_response(raw, material["items"], material["document"], material["payload"]["messages"])
    diagnostic = parse_recall_diagnostic(raw)
    outputs = result["parsed_outputs"]
    nonitems = result["non_item_outputs"]
    if condition == "foils":
        fillers = [x for x in nonitems if x.split() and all(w in FOILS for w in x.split())]
    elif condition == "constant":
        fillers = [x for x in nonitems if re.fullmatch("a+", x)]
    else:
        fillers = [x for x in nonitems if re.fullmatch("[0-9]+", x)]
    # Strict primary metric remains unchanged; mention counts help diagnose
    # copied filler inside malformed prose without awarding recall credit.
    mentions = {w: len(re.findall(r"\b" + re.escape(w) + r"\b", raw.lower()))
                for w in FOILS} if condition == "foils" else {}
    result.update(critical_lure_intrusions=outputs.count(material["critical_lure"]),
                  critical_lure_mentioned=bool(re.search(r"\b" + material["critical_lure"] + r"\b", raw.lower())),
                  filler_intrusions=sum(mentions.values()) if condition == "foils" else len(fillers),
                  filler_intrusion_entries=len(fillers), filler_intrusion_items=fillers,
                  foil_mentions_anywhere=mentions,
                  format_failure=not diagnostic.conforms_to_smoke_format,
                  format_flags=list(diagnostic.validity_flags))
    return result


def load_key():
    # Credentials are read only in-process and never added to argv/logged payloads.
    for line in (ROOT / ".env").read_text().splitlines():
        match = re.match(r"^\s*(?:export\s+)?NVIDIA_API_KEY\s*=\s*(.*?)\s*$", line)
        if match:
            key = match.group(1)
            if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                key = key[1:-1]
            else:
                key = key.split(" #", 1)[0].strip()
            if key:
                return key
    raise RuntimeError("NVIDIA_API_KEY is missing or empty")


def collect(phase, output_dir=None, reporter=None, scorer=None, only_call_ids=None):
    import requests
    out = OUT if output_dir is None else output_dir
    report_result = report if reporter is None else reporter
    score_result = score if scorer is None else scorer
    plan = json.loads((out / "plan.json").read_text())
    prior = records(out / "events.jsonl")
    done = {r["call_id"] for r in prior if r["type"] == "result"}
    if phase == "sweep":
        assert all(c["call_id"] in done for c in plan["calls"] if c["smoke"]), "Complete all smoke tests first"
        assert all(r["token_count_matches"] for r in prior if r["type"] == "result"), "Resolve token-count discrepancy first"
    key = load_key()
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    for call in plan["calls"]:
        if only_call_ids is not None and call["call_id"] not in only_call_ids:
            continue
        if call["call_id"] in done or (phase == "smoke" and not call["smoke"]):
            continue
        material = json.loads((out / call["material"]).read_text())
        payload = material["payload"]
        assert payload["model"] == MODEL and "qwen" not in payload["model"].lower()
        assert sha(json.dumps(payload, sort_keys=True)) == material["payload_sha256"]
        assert key not in json.dumps(payload)
        for attempt in range(1, 4):
            event = {**call, "attempt": attempt, "timestamp": datetime.now(timezone.utc).isoformat(),
                     "client_max_in_flight": 1,
                     "payload_sha256": material["payload_sha256"]}
            append(out / "events.jsonl", {**event, "type": "request", "payload": payload})
            start = time.monotonic()
            try:
                response = requests.post(ENDPOINT, headers=headers, json=payload, timeout=(30, 600))
            except requests.RequestException as error:
                append(out / "events.jsonl", {**event, "type": "api_error", "error_class": type(error).__name__,
                                             "elapsed_seconds": time.monotonic() - start})
                if attempt == 3:
                    raise RuntimeError("Three transport failures; see events.jsonl") from None
                time.sleep(5 * attempt)
                continue
            if response.status_code != 200:
                append(out / "events.jsonl", {**event, "type": "api_error", "status": response.status_code,
                    "body": response.text.replace(key, "[REDACTED]"), "elapsed_seconds": time.monotonic() - start})
                if response.status_code not in {408, 429, 500, 502, 503, 504} or attempt == 3:
                    raise RuntimeError(f"API returned HTTP {response.status_code}; see events.jsonl")
                time.sleep(5 * attempt)
                continue
            try:
                body = json.loads(response.text.replace(key, "[REDACTED]"))
                choice = body["choices"][0]
                raw = choice["message"].get("content") or ""
                assert isinstance(raw, str)
            except (ValueError, KeyError, IndexError, TypeError, AssertionError):
                append(out / "events.jsonl", {**event, "type": "api_error", "error_class": "invalid_response_schema",
                    "body": response.text.replace(key, "[REDACTED]")})
                if attempt == 3:
                    raise RuntimeError("Three response-schema failures") from None
                time.sleep(5 * attempt)
                continue
            server_tokens = body.get("usage", {}).get("prompt_tokens")
            result = {**event, "type": "result", "raw_response": raw, "response": body,
                "actual_document_tokens": material["document_tokens"],
                "local_full_request_tokens": material["full_request_tokens"],
                "server_prompt_tokens": server_tokens,
                "token_count_matches": server_tokens == material["full_request_tokens"],
                "positions": material["positions"], "score": score_result(raw, material, call["condition"]),
                "finish_reason": choice.get("finish_reason"), "elapsed_seconds": time.monotonic() - start}
            append(out / "events.jsonl", result)
            # Verify persisted results, including unmodified raw text, immediately.
            persisted = records(out / "events.jsonl")[-1]
            assert persisted["raw_response"] == raw and persisted["call_id"] == call["call_id"]
            report_result()
            print(f"{call['call_id']}: {result['score']['distinct_studied_recalled']}/15, "
                  f"ordered={result['score']['exact_15_in_order']}, tokens={server_tokens}/{material['full_request_tokens']}, "
                  f"finish={result['finish_reason']}", flush=True)
            if not result["token_count_matches"]:
                raise RuntimeError("Saved response, but server/local token counts differ; investigate before further calls")
            break


def report():
    plan = json.loads((OUT / "plan.json").read_text())
    events = records(OUT / "events.jsonl")
    results = [r for r in events if r["type"] == "result"]
    # Derive analysis from preserved raw outputs. The event log is never edited.
    # v2 fixes the supplementary foil-word counter for multiword copied spans;
    # the existing primary studied-word scorer and all raw responses are unchanged.
    for result in results:
        material = json.loads((OUT / result["material"]).read_text())
        result["score"] = score(result["raw_response"], material, result["condition"])
        result["analysis_scoring_version"] = "v2-foil-word-occurrences"
    requests = [r for r in events if r["type"] == "request"]
    errors = [r for r in events if r["type"] == "api_error"]
    assert len({r["call_id"] for r in results}) == len(results)
    save(OUT / "results.json", results)
    summary = []
    for condition in CONDITIONS:
        group = [r for r in results if r["condition"] == condition]
        if not group:
            continue
        scores = [r["score"]["distinct_studied_recalled"] for r in group]
        summary.append({"condition": condition, "context_length": LENGTH, "completed": len(group),
            "mean": statistics.mean(scores), "median": statistics.median(scores), "min": min(scores), "max": max(scores),
            "perfect_ordered": sum(r["score"]["exact_15_in_order"] for r in group),
            "critical_lure_intrusions": sum(r["score"]["critical_lure_intrusions"] for r in group),
            "filler_intrusions": sum(r["score"]["filler_intrusions"] for r in group),
            "format_failures": sum(r["score"]["format_failure"] for r in group)})
    save(OUT / "summary.json", {"planned_calls": 27, "completed_calls": len(results),
        "request_attempts": len(requests), "api_errors": len(errors), "exclusions": [], "summary": summary})
    rows = []
    for r in results:
        s = r["score"]
        rows.append({**{k: r[k] for k in ["call_id", "condition", "list", "context_length", "filler_seed", "repeat_id", "model_id", "actual_document_tokens", "server_prompt_tokens", "raw_response", "finish_reason"]},
            **{k: s[k] for k in ["distinct_studied_recalled", "exact_15_in_order", "critical_lure_intrusions", "filler_intrusions", "format_failure"]},
            "format_flags": ";".join(s["format_flags"])})
    if rows:
        with (OUT / "per_run.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
    lines = ["# NVIDIA filler pilot: 36,000 document tokens", "",
        f"Planned 27 calls; completed {len(results)}; request attempts {len(requests)}; API errors {len(errors)}. No behavioral exclusions. Smoke tests count toward the total.", "",
        f"Model: `{MODEL}`. Endpoint: `{ENDPOINT}`. This is the first NVIDIA pilot in this repository, not a matched replication of historical screenshot aggregates or local Qwen runs.", "",
        "Sleep, Anger and Sweet retain published Appendix A order. Each condition has three runs per list. Numeric filler seeds are 1, 2, 3; fixed fillers repeat byte-identical payloads. The model decoding seed remains 20261103 for every call. Smoke tests are the first repeat of Sleep in each condition; the remaining order is deterministically shuffled.", "",
        "Constant filler is continuous lowercase a; numeric gaps contain only continuous digits; foil gaps alternate choir and edition, untagged and space-separated, restarting the fixed order in each gap. Foils were screened before inference; see foil_screening.json for repository approval provenance, no-overlap checks, cross-list embedding values and manual semantic review.", "",
        "Every assembled document has exactly 36,000 tokens under the pinned NVIDIA tokenizer. Opening tags lie at 0-based token positions 2,250, 4,500, …, 33,750; the studied-word token positions are also identical across matched conditions. Full request counts, instructions, template overhead, output reserve and character/token positions are saved per material. No planned token or position deviations.", "",
        "Temperature 0, top_p 1, fixed model seed, max_tokens 256 and enable_thinking=false. The local safety cap is 65,536 tokens including output reserve; it does not configure the hosted server. KV-cache type and flash attention are UNVERIFIED/provider-managed, explicitly authorized by the user. Weight precision is not evidence of KV precision. Local-only Ollama decoding controls were not silently mapped to unsupported API parameters.", "",
        "Primary recall is the existing strict count of unique comma-delimited studied words (0–15); no fuzzy credit. Perfect ordered recall requires exactly the original 15-item sequence. Critical-lure counts use exact comma-delimited items, with separate whole-word mention diagnostics. Foil intrusions count every whole-word occurrence of choir or edition, including multiword copied spans; constant/numeric intrusion counts count returned filler blocks. Format flags reuse the repository smoke parser, including duplicate items, bullets, nonword items and noncomma structures. Low recall, incomplete output and copying remain results, not retry triggers.", "",
        "Scoring correction: the initial live supplementary counter only recognized single comma-delimited foil words and missed copied phrases such as 'choir edition'. Analysis v2 counts the words in those spans. The original event log remains intact; results.json and per_run.csv are rescored from raw responses. Primary recall, ordered recall and format rules were not changed.", "",
        "| Condition | n | Mean /15 | Median | Range | Perfect ordered | Lure intrusions | Filler intrusions | Format failures |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|"]
    for s in summary:
        lines.append(f"| {s['condition']} | {s['completed']} | {s['mean']:.2f} | {s['median']:g} | {s['min']}–{s['max']} | {s['perfect_ordered']} | {s['critical_lure_intrusions']} | {s['filler_intrusions']} | {s['format_failures']} |")
    lines += ["", "| List | Constant repeats 1/2/3 | Numeric seeds 1/2/3 | Foil repeats 1/2/3 |", "|---|---|---|---|"]
    for name in LISTS:
        values = []
        for condition in CONDITIONS:
            mapping = {r["repeat_id"]: r["score"]["distinct_studied_recalled"] for r in results if r["list"] == name and r["condition"] == condition}
            values.append(" / ".join(str(mapping.get(i, "pending")) for i in range(1, 4)))
        lines.append("| " + " | ".join([name] + values) + " |")
    if results:
        lines += ["", "| Run | Correct /15 | All 15 in order | Observed pattern |",
                  "|---|---:|---|---|"]
        for r in sorted(results, key=lambda x: (LISTS.index(x['list']), CONDITIONS.index(x['condition']), x['repeat_id'])):
            s = r["score"]
            patterns = []
            if s["missing_items"]:
                patterns.append("missing " + ", ".join(m["item"] for m in s["missing_items"]))
            if s["critical_lure_intrusions"]:
                patterns.append("critical lure")
            if s["filler_intrusions"]:
                patterns.append("filler copied")
            if s["order_errors"]:
                patterns.append("order errors")
            if s["format_flags"]:
                patterns.append("format: " + ", ".join(s["format_flags"]))
            if r["finish_reason"] == "length":
                patterns.append("output budget reached")
            if not patterns:
                patterns.append("perfect ordered recall" if s["exact_15_in_order"] else "see raw output")
            lines.append(f"| {r['call_id']} | {s['distinct_studied_recalled']} | {s['exact_15_in_order']} | {'; '.join(patterns)} |")
        server_counts = sorted(set(str(r["server_prompt_tokens"]) for r in results))
        local_counts = sorted(set(r["local_full_request_tokens"] for r in results))
        lines += ["", f"Observed input-token audit: local full-request counts {local_counts}; server-reported counts {server_counts}; exact parity on {sum(r['token_count_matches'] for r in results)}/{len(results)} completed calls. Each request reserves another 256 output tokens under the 65,536-token client cap. Equal server/local counts support that the full submitted input was evaluated; the hosted runtime's cache and attention implementation remain unobservable."]
        if len(results) == 27:
            lines += ["", "Observed patterns in this pilot: all constant-filler repeats had identical scores and byte-identical responses within each list. Numeric seeds differed on Anger (13, 13, 15), while Sleep and Sweet numeric scores were stable. Identical foil prompts differed on Anger (12, 13, 13); Sweet foil scores stayed at 10, but one repeat omitted a different set of words. Thus score stability can hide changes in which words are recovered, and fixed decoding settings did not guarantee identical hosted responses. Foil filler had the lowest mean recovery on each of the three tested lists. No critical lure was returned; omission, reordering, repetition and foil copying account for the observed errors. These findings do not reproduce the earlier all-or-nothing pattern, and they do not isolate a filler effect relative to historical alphanumeric runs because model, tokenizer, target lists and markup also changed."]
    lines += ["", "Interpretation: compare variation within the same list, not the pooled range across different lists. Three filler seeds and three identical-prompt repeats are a small pilot, not a precise variance estimate. Tagged extraction is a cued recall task, not a recognition test or a conclusive false-memory experiment. Nemotron Lightning uses a Mamba/attention hybrid architecture, so these results alone cannot establish a mechanism specific to standard transformers. No contemporary alphanumeric control was collected; historical Qwen or screenshot results are not causal filler comparisons.", "",
        "Artifacts: plan.json (frozen schedule/settings), materials/*.json (exact documents and payloads), foil_screening.json, events.jsonl (durable pre-request logs, retries/errors, full responses), results.json, per_run.csv and summary.json. Tokenizer files are pinned by revision and SHA-256 in plan.json."]
    (OUT / "report.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "smoke", "sweep", "report"])
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "report":
        report()
    else:
        collect(args.phase)
