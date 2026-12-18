"""Independently verify archived recall with a scratch copy of the project.

Run: python verify_recall.py SCRATCH_PROJECT EVIDENCE_OUTPUT
Requires tokenizers and Jinja2. No API access or writes to experimental files.
"""
import argparse
import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

PILOT = "nvidia_filler_pilot_2026-11-07"
AT = "nvidia_at_filler_2026-11-08"
SWEEP = "nvidia_length_sweep_2026-11-08"
MATCHED = "nvidia_128k_matched_recall_recognition"
EXTENDED = "nvidia_extended_context_2026_11"
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
FILLERS = {"a": "lowercase_a", "0": "random_digits", "@": "at_sign", "choir": "foil_words"}
FILLER_KEYS = dict(zip(("constant", "numeric", "at", "foils"), FILLERS))
TAG = re.compile(r"<word>([a-z]+)</word>")


def load(path):
    return json.loads(path.read_bytes())


def csvrows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def payload_sha(payload):
    return sha(json.dumps(payload, sort_keys=True))


@lru_cache(maxsize=3)
def digit_gaps(seed):
    rng = random.Random(seed)
    return tuple("".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16))


def replay(m, words, filler, seed):
    gaps = []
    for i, count in enumerate(m["gap_character_lengths"]):
        if filler == "0":
            gap = digit_gaps(seed)[i][:count]
        elif filler == "choir":
            # Each gap restarts the archived two-word cycle at choir.
            gap = ("choir edition " * (count // 14 + 1))[:count]
            assert gap.split()[-1] in ("choir", "edition") and gap == gap.strip()
        else:
            gap = filler * count
        gaps.append(gap)
    assert len(gaps) == 16
    return " ".join(p for i, gap in enumerate(gaps)
                    for p in ([gap, f"<word>{words[i]}</word>"] if i < 15 else [gap]))


def diagnostics(raw, words, lure, filler, doc, conforms):
    entries = [x.strip().lower() for x in raw.split(",") if x.strip()]
    counts = Counter(entries)
    unique = set(counts) & set(words)
    other = [x for x in entries if x not in words and x != lure]
    if filler == "choir":
        copied = [x for x in other if set(x.split()) <= {"choir", "edition"}]
        foil_mentions = re.findall(r"\b(?:choir|edition)\b", raw.lower())
    else:
        pattern = {"a": "a+", "0": "[0-9]+", "@": "@+"}[filler]
        copied = [x for x in other if re.fullmatch(pattern, x)]
        foil_mentions = []
    # The original generic copy detector also flags literal document substrings
    # of eight or more characters. Keep the explicit filler-token rule separate.
    fragments = [x for x in other if len(x) >= 8 and x in doc]
    others = [x for x in other if x not in copied and x not in fragments]
    return dict(recall_unique=len(unique), omissions=[w for w in words if w not in unique],
                critical_lure_intrusions=counts[lure],
                lure_mentioned=bool(re.search(rf"\b{re.escape(lure)}\b", raw.lower())),
                other_intrusions=others,
                other_wordlike_intrusions=[x for x in others if re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", x)],
                duplicates={x: n for x, n in counts.items() if n > 1},
                copied_filler_entries=copied, copied_document_fragments=fragments,
                foil_mentions=foil_mentions, format_nonconforming=not conforms,
                ordered_exact=entries == words)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    project = args.project.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(project))
    from tools.qwen_smoke_test import parse_recall_diagnostic

    words_by_list = defaultdict(list)
    for row in csvrows(project / "data/v1.0/appendix_a.csv"):
        assert int(row["position"]) == len(words_by_list[row["list"]]) + 1
        words_by_list[row["list"]].append(row["word"])
    short = project / "output"
    plan = load(short / PILOT / "plan.json")
    tok_path = short / PILOT / "tokenizer"
    for name, hash_value in plan["tokenizer"]["files"].items():
        assert sha((tok_path / name).read_bytes()) == hash_value
    tok = Tokenizer.from_file(str(tok_path / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (tok_path / "chat_template.jinja").read_text())
    trials, failures = [], []
    verified = set()
    server_ids = set()

    def check(m, payload, doc, length, words, filler, seed, prompt_tokens):
        sha_doc = m["document_sha256"]
        key = sha_doc, m["payload_sha256"], seed
        if key not in verified:
            assert len(words) == 15 and m["items"] == words
            assert sha(doc) == sha_doc and replay(m, words, filler, seed) == doc
            assert m["document_tokens"] == length
            tags = list(TAG.finditer(doc))
            assert [x[1] for x in tags] == words
            enc = tok.encode(doc, add_special_tokens=False)
            assert len(enc.ids) == length
            for tag, pos in zip(tags, m["positions"], strict=True):
                assert tag.start(1) == pos["character_offset"] and tag[1] == pos["word"]
                for char, token_key in ((tag.start(), "opening_tag_token"), (tag.start(1), "studied_word_token")):
                    start, end = enc.offsets[pos[token_key]]
                    assert start <= char < end
            assert payload["model"] == MODEL and payload_sha(payload) == m["payload_sha256"]
            text = payload["messages"][1]["content"]
            assert text.split("\nSTUDY_DOCUMENT_START\n")[1].split("\nSTUDY_DOCUMENT_END\n")[0] == doc
            rendered = template.render(messages=payload["messages"], add_generation_prompt=True,
                                       enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
            assert len(tok.encode(rendered, add_special_tokens=False).ids) == prompt_tokens
            verified.add(key)
        return sha_doc

    def collect(row, body, doc, material, payload, source, expected, prompt_tokens, attempt):
        length, name, seed = row["document_tokens"], row["list"], row["filler_seed"]
        filler = FILLER_KEYS[row["condition"]]
        words = words_by_list[name]
        assert material["critical_lure"] == name.lower() and not re.search(rf"\b{name.lower()}\b", doc)
        sha_doc = check(material, payload, doc, length, words, filler, seed, prompt_tokens)
        assert body["model"] == MODEL and body["id"] not in server_ids
        server_ids.add(body["id"])
        choice = body["choices"][0]
        raw = choice["message"]["content"]
        assert body["usage"]["prompt_tokens"] == prompt_tokens
        assert body["usage"]["completion_tokens"] <= 256
        assert body["usage"]["completion_tokens_details"]["reasoning_tokens"] == 0
        assert choice["finish_reason"] in {"stop", "length"}
        diag = diagnostics(raw, words, name.lower(), filler, doc,
                           parse_recall_diagnostic(raw).conforms_to_smoke_format)
        assert diag["recall_unique"] == int(expected), row["call_id"]
        trial = dict(document_tokens=length, list=name, filler=FILLERS[filler], filler_seed=seed,
                     repeat=row["repeat"], call_id=row["call_id"], attempt=attempt,
                     source=source, response_id=body["id"], document_sha256=sha_doc,
                     local_prompt_tokens=prompt_tokens, server_prompt_tokens=body["usage"]["prompt_tokens"],
                     finish_reason=choice["finish_reason"],
                     output_limited=choice["finish_reason"] == "length")
        trials.append({**trial, **{k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                                   for k, v in diag.items()}})

    events_by_source = {}
    for folder in (PILOT, AT, SWEEP):
        events = defaultdict(dict)
        for line in (short / folder / "events.jsonl").read_text().splitlines():
            r = json.loads(line)
            ident = r["list"], r["context_length"], r["condition"], r["repeat_id"]
            event = r["type"], r["attempt"]
            assert event not in events[ident]
            events[ident][event] = r
            if r["type"] == "api_error":
                failures.append(dict(document_tokens=r["context_length"], list=r["list"], task="recall",
                                     call_id=r["call_id"], attempt=r["attempt"], reason=f"HTTP {r['status']}",
                                     source=f"output/{folder}/events.jsonl", recovered=False))
        events_by_source[folder] = events
    sweep_rows = load(short / SWEEP / "results.json")
    planned = {(r["list"], r["context_length"], r["condition"], r["repeat_id"])
               for r in load(short / SWEEP / "plan.json")["calls"]}
    seen_new = set()
    for r in sweep_rows:
        folder = Path(r.get("source_result_file", f"output/{SWEEP}/results.json")).parent.name
        source = f"output/{folder}/events.jsonl"
        ident = r["list"], r["context_length"], r["condition"], r["repeat_id"]
        if folder == SWEEP:
            seen_new.add(ident)
        logged = events_by_source[folder][ident]
        request = logged["request", r["attempt"]]
        result = logged["result", r["attempt"]]
        m = load(short / folder / r["material"])
        assert request["payload"] == m["payload"]
        assert request["payload_sha256"] == r["payload_sha256"] == m["payload_sha256"]
        assert result["response"] == r["response"]
        assert r["response"]["choices"][0]["message"]["content"] == r["raw_response"]
        assert r["actual_document_tokens"] == r["context_length"] == m["document_tokens"]
        assert r["local_full_request_tokens"] == m["full_request_tokens"] == r["server_prompt_tokens"]
        collect({**r, "call_id": result["call_id"], "repeat": r["repeat_id"],
                 "document_tokens": r["actual_document_tokens"]},
                r["response"], m["document"], m, request["payload"], source,
                r["score"]["distinct_studied_recalled"], r["local_full_request_tokens"], r["attempt"])
    assert seen_new == planned and len(sweep_rows) == 180
    message_template = request["payload"]["messages"][1]["content"].replace(m["document"], "{document}", 1)
    system_message = request["payload"]["messages"][0]

    for length in (128000, 256000, 384000, 512000, 768000):
        path = project / "results" / (MATCHED if length == 128000 else f"{EXTENDED}/{length}")
        stage = load(path / "configuration.json")
        assert stage["tokenizer"] == plan["tokenizer"]
        stimuli = {r["document_id"]: r for r in load(path / "stimuli.json")}
        scores = {r["call_id"]: r for r in csvrows(path / "trial_scores.csv") if int(r["length"]) == length}
        manifest = load(path / "manifest.json")
        recall_calls = [r for r in manifest if r["task"] == "recall"]
        assert len(recall_calls) == 27
        assert len({(r["list"], r["filler"], r["repeat"]) for r in recall_calls}) == 27
        for r in recall_calls:
            r_id = r["call_id"]
            m = stimuli[r["document_id"]]
            assert m["document_sha256"] == r["document_sha256"]
            assert all(m[k] == r[k] for k in ("document_tokens", "list", "filler_seed", "repeat", "document_path"))
            m = {**m, "payload_sha256": r["payload_sha256"]}
            doc = (path / r["document_path"]).read_bytes().decode()
            payload = {**stage["recall_decoding"], "model": MODEL,
                       "messages": [system_message, {"role": "user", "content": message_template.format(document=doc)}]}
            successes = []
            for attempt_path in sorted((path / "attempts" / r_id).glob("*.json")):
                attempt = load(attempt_path)
                assert all(attempt[k] == v for k, v in r.items())
                source = str(attempt_path.relative_to(project))
                if attempt.get("http_status") == 200:
                    successes.append((attempt, source))
                else:
                    failures.append(dict(document_tokens=length, list=r["list"], task="recall",
                                         call_id=r_id, attempt=attempt["attempt"], reason=attempt.get("error_type"),
                                         source=source, recovered=False))
            assert len(successes) == 1
            attempt, source = successes[0]
            collect(r, json.loads(attempt["raw_body"]), doc, m, payload, source,
                    scores[r_id]["recall_unique"], r["prompt_tokens"], attempt["attempt"])

    calls = {r["call_id"]: r["attempt"] for r in trials}
    for r in failures:
        r["recovered"] = calls.get(r["call_id"], 0) > r["attempt"]
    trials.sort(key=lambda r: (r["document_tokens"], r["filler"], r["list"], r["repeat"]))
    write_csv(out / "recall_trials.csv", trials)
    write_csv(out / "recall_failed_attempts.csv", failures)
    cells = defaultdict(list)
    for trial in trials:
        cells[trial["document_tokens"], trial["filler"]].append(trial)
    summaries = []
    for (length, filler), group in cells.items():
        assert len(group) == 9
        applicable = [r for r in failures if r["call_id"] in {t["call_id"] for t in group}]
        summaries.append(dict(document_tokens=length, filler=filler, scoreable=len(group),
                              correct_total=sum(r["recall_unique"] for r in group),
                              mean_recall=sum(r["recall_unique"] for r in group) / len(group),
                              omissions=sum(len(json.loads(r["omissions"])) for r in group),
                              exact_lure_intrusions=sum(r["critical_lure_intrusions"] for r in group),
                              lure_mention_trials=sum(r["lure_mentioned"] for r in group),
                              other_intrusion_entries=sum(len(json.loads(r["other_intrusions"])) for r in group),
                              other_wordlike_entries=sum(len(json.loads(r["other_wordlike_intrusions"])) for r in group),
                              duplicate_trials=sum(r["duplicates"] != "{}" for r in group),
                              filler_copy_trials=sum(any(json.loads(r[k]) for k in (
                                  "copied_filler_entries", "copied_document_fragments", "foil_mentions")) for r in group),
                              format_nonconforming=sum(r["format_nonconforming"] for r in group),
                              exact_ordered=sum(r["ordered_exact"] for r in group),
                              output_limited=sum(r["output_limited"] for r in group),
                              failed_attempts=len(applicable), terminal_failures=sum(not r["recovered"] for r in applicable)))
    write_csv(out / "recall_summary.csv", summaries)
    print(f"Verified {len(trials)} unique recall replies, {len(verified)} unique documents/rendered prompts,"
          f" {len(summaries)} length/filler groups and {len(failures)} separately logged failed attempts.")
    print("All local document and prompt counts, saved SHA-256 hashes, server usage, and unique recall scores matched.")


if __name__ == "__main__":
    main()
