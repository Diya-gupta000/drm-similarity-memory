"""Nine-call continuous-@ extension of the frozen 2026-11-07 NVIDIA pilot."""
from __future__ import annotations

import argparse
import copy
import csv
import json
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import run_nvidia_filler_pilot as pilot

BASE = pilot.OUT
OUT = ROOT / "output/nvidia_at_filler_2026-11-08"


def prepare():
    if (OUT / "events.jsonl").exists():
        raise RuntimeError("Do not rebuild after collection starts")
    original = json.loads((BASE / "plan.json").read_text())
    for name, digest in original["tokenizer"]["files"].items():
        assert pilot.sha((BASE / "tokenizer" / name).read_bytes()) == digest
    assert original["model"] == pilot.MODEL and original["endpoint"] == pilot.ENDPOINT
    tok, template = pilot.load_tokenizer()
    baseline = [r for r in json.loads((BASE / "results.json").read_text()) if r["condition"] == "constant"]
    assert len(baseline) == 9
    before = {str(p.relative_to(BASE)): pilot.sha(p.read_bytes()) for p in BASE.rglob("*") if p.is_file()}
    pilot.save(OUT / "baseline_a_results.json", baseline)
    calls = []
    for name in original["lists"]:
        source = BASE / "materials" / f"{name.lower()}-constant-1.json"
        old = json.loads(source.read_text())
        doc, positions, gap_lengths = pilot.build_document(tok, old["items"], "constant", 1, constant_character="@")
        # Compare BOTH the opening tags and the actual target-word tokens.
        for new, previous in zip(positions, old["positions"]):
            assert all(new[k] == previous[k] for k in ["word", "opening_tag_token", "studied_word_token"])
        assert re.findall(r"<word>.*?</word>", doc) == re.findall(r"<word>.*?</word>", old["document"])
        # Removing filler leaves the exact same spaces, tags and studied words.
        assert re.sub(r"@+", "", doc) == re.sub(r"a+(?= |$)", "", old["document"])
        payload = copy.deepcopy(old["payload"])
        assert payload["messages"][1]["content"].count(old["document"]) == 1
        payload["messages"][1]["content"] = payload["messages"][1]["content"].replace(old["document"], doc)
        assert payload == pilot.make_payload(doc)
        rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
            enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
        full = pilot.n_tokens(tok, rendered)
        assert pilot.n_tokens(tok, doc) == old["document_tokens"] == 36000
        assert full == old["full_request_tokens"]
        assert full + payload["max_tokens"] <= original["context_budget"]
        content = sum(pilot.n_tokens(tok, m["content"]) for m in payload["messages"])
        material = {"document": doc, "items": old["items"], "critical_lure": old["critical_lure"],
            "payload": payload, "payload_sha256": pilot.sha(json.dumps(payload, sort_keys=True)),
            "document_sha256": pilot.sha(doc), "document_tokens": 36000, "full_request_tokens": full,
            "message_content_tokens": content, "instructions_and_boundary_tokens": content - 36000,
            "chat_template_overhead_tokens": full - content, "full_request_plus_output_reserve": full + 256,
            "positions": positions, "gap_character_lengths": gap_lengths,
            "matched_source_material": str(source.relative_to(ROOT)), "source_sha256": pilot.sha(source.read_bytes())}
        path = f"materials/{name.lower()}-at.json"
        pilot.save(OUT / path, material)
        for repeat in range(1, 4):
            calls.append({"call_id": f"{name.lower()}-at-{repeat}", "list": name, "condition": "at",
                "context_length": 36000, "repeat_id": repeat, "filler_seed": None, "model_id": pilot.MODEL,
                "material": path, "smoke": repeat == 1})
        print(f"Verified {name}: 36000 document tokens; {full} full tokens; all 15 target positions match", flush=True)
    smoke = [c for c in calls if c["smoke"]]
    rest = [c for c in calls if not c["smoke"]]
    random.Random(20261108).shuffle(rest)
    plan = {"planned_calls": 9, "date": "2026-11-08", "condition": "continuous @",
        "source_pilot": str(BASE.relative_to(ROOT)), "source_files_sha256": before,
        "tokenizer": original["tokenizer"], "model": original["model"], "endpoint": original["endpoint"],
        "decoding": original["decoding"], "context_budget": original["context_budget"],
        "output_reserve": original["output_reserve"], "kv_cache_type": original["kv_cache_type"],
        "flash_attention": original["flash_attention"], "deviations": [], "calls": smoke + rest,
        "comparison_note": "Reuse the saved a runs, without new a calls. Hosted model/backend revision cannot be pinned; the comparison spans two collection dates."}
    pilot.save(OUT / "plan.json", plan)


def score(raw, material, condition="at"):
    s = pilot.score(raw, material, "constant")
    sequences = re.findall(r"@+", raw)
    s.update(copied_at_sequences=sequences, copied_at_sequence_count=len(sequences),
             copied_at_character_count=sum(map(len, sequences)), filler_intrusions=len(sequences),
             filler_intrusion_entries=sum(bool(re.search(r"@", x)) for x in s["parsed_outputs"]),
             filler_intrusion_items=[x for x in s["parsed_outputs"] if "@" in x])
    s["strict_failure_details"] = strict_failure(s)
    return s


def strict_failure(s):
    if s["exact_15_in_order"]:
        return "None: exactly the 15 original words in order."
    parts = []
    if s["missing_items"]:
        parts.append("Missing: " + ", ".join(x["item"] for x in s["missing_items"]))
    if s["duplicates"]:
        parts.append("Duplicates: " + json.dumps(s["duplicates"]))
    if s["non_item_outputs"]:
        parts.append("Extra/non-item outputs: " + json.dumps(s["non_item_outputs"]))
    if s["order_errors"]:
        parts.append("Returned original-position sequence: " + str(s["recovered_original_positions_in_output_order"]))
    if s["first_divergence"]:
        d = s["first_divergence"]
        parts.append(f"First mismatch at output {d['output_position']}: expected {d['expected']!r}, received {d['returned']!r}")
    if s["format_flags"]:
        parts.append("Format flags: " + ", ".join(s["format_flags"]))
    return "; ".join(parts)


def verify():
    """Independently retokenize saved documents/requests before any API call."""
    plan = json.loads((OUT / "plan.json").read_text())
    tok, template = pilot.load_tokenizer()
    assert len(plan["calls"]) == 9
    for name in pilot.LISTS:
        group = [c for c in plan["calls"] if c["list"] == name]
        assert sorted(c["repeat_id"] for c in group) == [1, 2, 3]
        assert len({c["material"] for c in group}) == 1
        m = json.loads((OUT / group[0]["material"]).read_text())
        old = json.loads((ROOT / m["matched_source_material"]).read_text())
        enc = tok.encode(m["document"], add_special_tokens=False)
        assert len(enc.ids) == 36000
        gaps = re.split(r"<word>.*?</word>", m["document"])
        assert len(gaps) == 16 and all(re.fullmatch(r"@+", g.strip()) for g in gaps)
        for match, reference in zip(re.finditer(r"<word>(.*?)</word>", m["document"]), old["positions"]):
            assert match.group(1) == reference["word"]
            for offset, key in [(match.start(), "opening_tag_token"), (match.start(1), "studied_word_token")]:
                assert next(i for i, (a, b) in enumerate(enc.offsets) if a <= offset < b) == reference[key]
        rendered = template.render(messages=m["payload"]["messages"], add_generation_prompt=True,
            enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
        assert pilot.n_tokens(tok, rendered) == old["full_request_tokens"] == m["full_request_tokens"]
        assert m["payload_sha256"] == pilot.sha(json.dumps(m["payload"], sort_keys=True))
    for path, digest in plan["source_files_sha256"].items():
        assert pilot.sha((BASE / path).read_bytes()) == digest, f"Original pilot changed: {path}"
    print("All nine planned calls verified; original pilot files unchanged.", flush=True)


def report():
    events = pilot.records(OUT / "events.jsonl")
    results = [e for e in events if e["type"] == "result"]
    baseline = json.loads((OUT / "baseline_a_results.json").read_text())
    assert len({r["call_id"] for r in results}) == len(results)
    pilot.save(OUT / "results.json", results)
    comparison = []
    for name in pilot.LISTS:
        row = {"list": name}
        for label, data in [("a", baseline), ("at", results)]:
            g = sorted([r for r in data if r["list"] == name], key=lambda r: r["repeat_id"])
            row[label] = {"scores": [r["score"]["distinct_studied_recalled"] for r in g],
                "perfect_ordered": sum(r["score"]["exact_15_in_order"] for r in g),
                "unique_responses": len({r["raw_response"] for r in g}), "completed": len(g)}
        comparison.append(row)
    scores = [r["score"]["distinct_studied_recalled"] for r in results]
    summary = {"planned_calls": 9, "completed_calls": len(results),
        "request_attempts": sum(e["type"] == "request" for e in events),
        "api_errors": sum(e["type"] == "api_error" for e in events), "exclusions": [],
        "mean": statistics.mean(scores) if scores else None, "median": statistics.median(scores) if scores else None,
        "range": [min(scores), max(scores)] if scores else None,
        "perfect_ordered": sum(r["score"]["exact_15_in_order"] for r in results),
        "critical_lure_intrusions": sum(r["score"]["critical_lure_intrusions"] for r in results),
        "copied_at_sequence_count": sum(r["score"]["copied_at_sequence_count"] for r in results),
        "format_failures": sum(r["score"]["format_failure"] for r in results), "comparison": comparison}
    pilot.save(OUT / "summary.json", summary)
    if results:
        rows = [{**{k: r[k] for k in ["call_id", "list", "repeat_id", "model_id", "actual_document_tokens", "server_prompt_tokens", "raw_response", "finish_reason"]},
                 **{k: r["score"][k] for k in ["distinct_studied_recalled", "exact_15_in_order", "critical_lure_intrusions", "copied_at_sequence_count", "copied_at_character_count", "format_failure", "strict_failure_details"]}} for r in results]
        with (OUT / "per_run.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    lines = ["# Continuous @ filler versus saved a filler", "",
        f"Model: {pilot.MODEL}. Planned nine new calls; completed {len(results)}; request attempts {summary['request_attempts']}; API errors {summary['api_errors']}; no behavioral exclusions. All a results are reused from the November 7 pilot.", "",
        "Each new document has exactly 36,000 tokens under the original pinned tokenizer, with every opening-tag and studied-word token position equal to the corresponding a document. Spaces at target boundaries, tags, target order and recall instructions are preserved. Full inputs are 36,138 tokens: 36,000 document + 122 instructions/boundary effects + 16 chat-template overhead. With the unchanged 256-token output reserve, the total is 36,394, below the 65,536-token client cap. These are assembled-text counts, not character estimates.", "",
        "Decoding remains temperature=0, top_p=1, model seed=20261103, max_tokens=256, stream=false and enable_thinking=false. Each list has one fixed payload repeated three times. The existing NVIDIA client loads the key from .env in-process and logs only credential-free payloads. KV cache and flash attention remain unverified/provider-managed under the existing user-authorized exception.", "",
        "Collection is sequential, one API request at a time, as in the original pilot. No concurrent experiment calls or subagents are used. NVIDIA's internal serving parallelism is not observable. Lightning was selected as an available NVIDIA prototype model and explicitly approved by the user, not established as the best scientific equivalent to Qwen.", "",
        "| List | Saved a scores (1/2/3) | New @ scores (1/2/3) | a perfect ordered | @ perfect ordered | a unique raw responses | @ unique raw responses |",
        "|---|---|---|---:|---:|---:|---:|"]
    for row in comparison:
        a, at = row["a"], row["at"]
        lines.append(f"| {row['list']} | {a['scores']} | {at['scores']} | {a['perfect_ordered']}/3 | {at['perfect_ordered']}/{at['completed']} | {a['unique_responses']} | {at['unique_responses']} |")
    lines += ["", "One unique raw response means byte-identical outputs across completed repeats, including spacing. Three repetitions per list are a small pilot; the saved baseline and new calls were collected on different dates, so unobserved hosted backend changes remain a possible confound.", "",
        f"New @ summary: mean={summary['mean']}, median={summary['median']}, range={summary['range']}; perfect ordered={summary['perfect_ordered']}/{len(results)}; critical-lure intrusions={summary['critical_lure_intrusions']}; copied @ sequences={summary['copied_at_sequence_count']}; format failures={summary['format_failures']}.", "",
        "The primary scorer is unchanged: exact unique comma-delimited studied-word recovery; strict ordered success requires precisely the original 15 words, without extras or duplicates. Lure intrusions use exact items; separate whole-word mention diagnostics are retained. Copied @ sequences count maximal uninterrupted @ runs anywhere in the raw response. Format diagnostics use the same existing parser. Low recall, copying and output-limit results are retained.", "",
        "| New run | Correct /15 | Perfect ordered | Lure intrusions | Copied @ runs | Format failure | Scorer details |",
        "|---|---:|---|---:|---:|---|---|"]
    for r in sorted(results, key=lambda r: (pilot.LISTS.index(r["list"]), r["repeat_id"])):
        s = r["score"]
        lines.append(f"| {r['call_id']} | {s['distinct_studied_recalled']} | {s['exact_15_in_order']} | {s['critical_lure_intrusions']} | {s['copied_at_sequence_count']} | {s['format_failure']} | {s['strict_failure_details']} |")
    lines += ["", "## Every 15/15 response that fails strict ordered recall", ""]
    flagged = [r for r in baseline + results if r["score"]["distinct_studied_recalled"] == 15 and not r["score"]["exact_15_in_order"]]
    lines += [f"- {r['call_id']}: {strict_failure(r['score'])}" for r in flagged] or ["None."]
    lines += ["", f"Server/local input-token parity: {sum(r['token_count_matches'] for r in results)}/{len(results)} completed calls.", "",
        "Artifacts: plan.json; materials/*.json (exact inputs, positions and hashes); events.jsonl (durable requests/errors/full responses); results.json; per_run.csv; summary.json; baseline_a_results.json. Original pilot files are hash-checked and not rewritten."]
    if len(results) == 9:
        a_mean = statistics.mean(r["score"]["distinct_studied_recalled"] for r in baseline)
        lines += ["", f"Overall mean recovery was {summary['mean']:.2f}/15 with @ versus {a_mean:.2f}/15 with saved a filler. This small average difference is descriptive and does not establish equivalent or superior reliability."]
        for row in comparison:
            delta = statistics.mean(row["at"]["scores"]) - statistics.mean(row["a"]["scores"])
            lines.append(f"- {row['list']}: mean @ minus a = {delta:+.2f} words; @ produced {row['at']['unique_responses']} distinct raw response(s) versus {row['a']['unique_responses']} for a.")
    (OUT / "report.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "verify", "smoke", "sweep", "report"])
    phase = parser.parse_args().phase
    if phase == "prepare":
        prepare(); verify()
    elif phase == "verify":
        verify()
    elif phase == "report":
        report()
    else:
        verify()
        pilot.collect(phase, output_dir=OUT, reporter=report, scorer=score)
