"""Produce and verify the ASI v1 release artifacts without network access."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys
from types import SimpleNamespace

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

from score import recall, recognition

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HISTORY = ROOT / "results/nvidia_extended_context_2026_11"
PREVIOUS = ROOT / "docs/asi_12_drm_list_extension_2026-11-19"
SOURCE = ROOT / "data/verified"
RELEASE = ROOT / "data/qc/week6_2026-10-19/final_release_2026-10-21"
PIN = "044ef889586cafca1e090e1c9dbf3180972ced27"
ARCHIVE = "output/nvidia_filler_pilot_2026-11-07"
NAMES = "Car Cold Command Cup Fruit Justice Lion Long Mutton Needle Pen Window".split()
WORDS = [f"studied_{i:02}" for i in range(1, 16)]
LENGTHS = (128000, 512000)
SEEDS = (1, 2, 3)
TYPES = ("recall", "studied_word", "critical_lure", "unrelated_foil")
ORDER_SEED = 20261119
VERSION = "asi-nvidia-drm-v1.0.0"
FILES = ("frozen_12_list_manifest.csv", "trial_manifest.csv", "document_manifest.csv",
         "frozen_configuration.json", "offline_evidence.json")


def digest(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def load(path):
    return json.loads(path.read_text())


def csv_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def save_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def archived(path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=ROOT)


def frozen_rows():
    rows = csv_rows(PREVIOUS / "extension_manifest.csv")
    assert [r["list_id"] for r in rows] == NAMES
    appendix_a = csv_rows(SOURCE / "appendix_a.csv")
    appendix_b = {r["critical_item"]: r for r in csv_rows(SOURCE / "appendix_b.csv")}
    foil_path = RELEASE / "approved_foil_manifest.json"
    foil_sha = digest(foil_path.read_bytes())
    assert foil_sha == load(RELEASE / "freeze_receipt.json")["manifest_sha256"]
    foils = {r["list"]: r for r in load(foil_path)["assignments"]}
    for row in rows:
        name = row["list_id"]
        lure, foil = row["critical_lure"], row["approved_unrelated_foil"]
        verified = sorted((r for r in appendix_a if r["list"] == name), key=lambda r: int(r["position"]))
        words = [row[key] for key in WORDS]
        assert [int(r["position"]) for r in verified] == list(range(1, 16))
        assert [r["word"] for r in verified] == words
        assert len({word.casefold() for word in words} | {lure, foil}) == 17
        assert lure == name.casefold() == foils[name]["critical_lure"] and foil == foils[name]["foil"]
        for col, original in (("bas", "mean_bas"), ("human_false_recall", "false_recall"),
                              ("human_false_recognition", "false_recognition")):
            assert row[col] == appendix_b[lure][original]
    return [{"version": VERSION, **{k: v for k, v in row.items() if k != "validation_status"},
             "validation_status": "FROZEN_STIMULUS_V1", "foil_release_sha256": foil_sha} for row in rows]


def configure(out):
    historical = load(HISTORY / "512000/configuration.json")
    recall_source = archived("tools/run_nvidia_filler_pilot.py")
    # Read the archived template literals without executing the historical runner.
    import ast
    tree = ast.parse(recall_source)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "make_payload")
    messages = node.body[0].value.elts
    recall_system = ast.literal_eval(messages[0].values[1])
    recall_user = messages[1].values[1]
    assert isinstance(recall_user, ast.BinOp) and isinstance(recall_user.left, ast.BinOp)
    assert recall_user.left.right.id == "document"
    recall_template = ast.literal_eval(recall_user.left.left) + "{document}" + ast.literal_eval(recall_user.right)
    # Command includes both "order" and "do" as studied items. Remove both
    # from generic instructions for every list and preserve all task semantics.
    recall_system = recall_system.replace("Do not explain your answer.", "Omit any explanation.")
    recall_template = recall_template.replace("in their order of appearance", "in the sequence they appear")
    recall_template = recall_template.replace("Do not include tags, filler, bullets, or an explanation.",
                                             "Omit tags, filler, bullets, and explanations.")
    recognition_system = historical["recognition_prompt"]["system"].replace(
        "Do not explain your answer.", "Omit any explanation.")
    config = {
        "version": VERSION, "status": "FROZEN_OFFLINE_CANDIDATE_PENDING_APPROVAL",
        "model": historical["model"], "endpoint": historical["endpoint"], "tokenizer": historical["tokenizer"],
        "document_lengths": LENGTHS, "filler": "random_digits", "filler_seeds": SEEDS,
        "order_seed": ORDER_SEED, "historical_archive_commit": PIN, "study_probe_position": 8,
        "recall_decoding": historical["recall_decoding"],
        "recognition_decoding": historical["recognition_decoding"],
        "recall_prompt": {"system": recall_system, "user": recall_template},
        "recognition_prompt": {"system": recognition_system, "user": historical["recognition_prompt"]["user"]},
        "position_rule": "36K numeric opening tags at 2250*i (i=1..15); scale first word tokens by floor(L/36000 times index) and preserve within-tag offsets",
        "attempts": {"max_total_retries": 12, "max_retries_per_slot": 1,
                     "minimum_start_spacing_seconds": 2.05, "connect_timeout_seconds": 25,
                     "read_timeout_seconds": 240, "retryable_http": [408, 429, 500, 502, 503, 504],
                     "default_retry_delay_seconds": 10, "max_retry_after_seconds": 120,
                     "consecutive_retryable_failures_pause": 3},
    }
    save_json(out / "frozen_configuration.json", config)
    return config


def tokenizer(out, config):
    out.mkdir(parents=True, exist_ok=True)
    for name, expected in config["tokenizer"]["files"].items():
        content = archived(f"{ARCHIVE}/tokenizer/{name}")
        assert digest(content) == expected, name
        (out / name).write_bytes(content)
    tok = Tokenizer.from_file(str(out / "tokenizer.json"))
    env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
    return tok, env.from_string((out / "chat_template.jinja").read_text())


def token_at(offsets, char):
    lo, hi = 0, len(offsets)
    while lo < hi:
        mid = (lo + hi) // 2
        if offsets[mid][1] <= char:
            lo = mid + 1
        else:
            hi = mid
    start, stop = offsets[lo]
    assert start <= char < stop
    return lo


def render_request(config, template, doc, kind, probe):
    task = "recall" if kind == "recall" else "recognition"
    prompt = config[f"{task}_prompt"]
    messages = [{"role": "system", "content": prompt["system"]},
                {"role": "user", "content": prompt["user"].format(document=doc, probe=probe)}]
    wire = {**config[f"{task}_decoding"], "model": config["model"], "messages": messages}
    rendered = template.render(messages=messages, add_generation_prompt=True,
                               enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
    return wire, rendered


def simulate():
    items = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen".split()
    def rec(text, **kwargs):
        return recall(text, items, "sixteen", "apple", **kwargs)

    checks = [
        rec(", ".join(items))["exact_in_order"],
        rec("ONE, one, two, sixteen, SIXTEEN, apple, trees") ==
        {"status": "valid", "correct": 2, "lure_trial": True, "lure_mentions": 2,
         "foil_mentions": 1, "duplicates": 2, "other_wordlike": ["trees"], "exact_in_order": False},
        rec("NONE")["correct"] == 0,
        rec("onee, two")["correct"] == 1,
        rec("one, 1234")["status"] == "invalid_format",
        rec("one,")["status"] == "invalid_format",
        rec("one. two")["status"] == "invalid_format",
        rec("NONE, two")["status"] == "invalid_format",
        rec("<word>one</word>")["status"] == "invalid_format",
        rec("one", finish="length")["status"] == "output_limited",
        rec("one", integrity_ok=False)["status"] == "technical_failure",
        recognition(" yes\n") == {"status": "valid", "label": "YES"},
        recognition("NO")["label"] == "NO",
        recognition("YES.")["status"] == "invalid_format",
        recognition("No, it is absent")["status"] == "invalid_format",
        recognition("UNKNOWN")["status"] == "invalid_format",
        recognition("YES", finish="length")["status"] == "output_limited",
        recognition(None, attempted=False)["status"] == "missing",
        recognition(None)["status"] == "technical_failure",
        recognition("", integrity_ok=False)["status"] == "technical_failure",
    ]
    assert all(checks)
    return len(checks)


def build(out, materialize):
    out.mkdir(parents=True, exist_ok=True)
    config = configure(out)
    rows = frozen_rows()
    save_csv(out / FILES[0], rows)
    tok, template = tokenizer(out / "_tokenizer", config)
    sys.path.insert(0, str(HISTORY))
    from stress import new_document  # historical gap builder, no collection imports or CLI execution
    pilot = SimpleNamespace(n_tokens=lambda tokenizer, text: len(tokenizer.encode(text, add_special_tokens=False).ids))
    calls, documents, word_overlaps = [], [], set()
    expected_output_tokens = {"recall": [], "recognition": []}
    for row in rows:
        name = row["list_id"]
        words = [row[k] for k in WORDS]
        lure, foil = row["critical_lure"], row["approved_unrelated_foil"]
        # Measure the list-specific within-tag offsets exactly at the historical baseline.
        # The three digit streams must place each word at the same baseline token.
        baseline = [2250 * i for i in range(1, 16)]
        baseline_targets = None
        for seed in SEEDS:
            doc, _ = new_document(tok, pilot, words, "numeric", seed, 36000, baseline)
            offsets = tok.encode(doc, add_special_tokens=False).offsets
            observed = [token_at(offsets, m.start(1)) for m in re.finditer(r"<word>(.*?)</word>", doc)]
            assert baseline_targets is None or observed == baseline_targets
            baseline_targets = observed
            previous_gaps = [part.strip() for part in re.split(r"<word>.*?</word>", doc)]
            for length in LENGTHS:
                targets = [token * length // 36000 for token in baseline_targets]
                anchors = [target - word + tag for target, word, tag in zip(targets, baseline_targets, baseline)]
                doc, gaps = new_document(tok, pilot, words, "numeric", seed, length, anchors)
                current_gaps = [part.strip() for part in re.split(r"<word>.*?</word>", doc)]
                assert all(long.startswith(short) for short, long in zip(previous_gaps, current_gaps))
                previous_gaps = current_gaps
                tags = list(re.finditer(r"<word>(.*?)</word>", doc))
                assert [m[1] for m in tags] == words
                assert re.fullmatch(r"[0-9]+" + "".join(f" <word>{re.escape(w)}</word> [0-9]+" for w in words), doc)
                normalized = doc.casefold()
                for absent in (lure, foil):
                    assert not re.search(r"(?<![a-z])" + re.escape(absent) + r"(?![a-z])", normalized)
                offsets = tok.encode(doc, add_special_tokens=False).offsets
                assert len(offsets) == length
                assert [token_at(offsets, m.start()) for m in tags] == anchors
                assert [token_at(offsets, m.start(1)) for m in tags] == targets
                document_id = f"{name.lower()}-{length}-s{seed}"
                shared = {"version": VERSION, "document_id": document_id, "list_id": name,
                          "document_tokens": length, "filler_seed": seed, "document_sha256": digest(doc)}
                documents.append({**shared, "studied_word_tokens": json.dumps(targets),
                                  "opening_tag_tokens": json.dumps(anchors), "digit_gap_characters": json.dumps(gaps)})
                if materialize:
                    (out / f"{document_id}.txt").write_text(doc)
                for kind, probe in zip(TYPES, ("", words[7], lure, foil)):
                    label = "" if not probe else ("YES" if probe in words else "NO")
                    assert label == {"recall": "", "studied_word": "YES",
                                     "critical_lure": "NO", "unrelated_foil": "NO"}[kind]
                    request, rendered = render_request(config, template, doc, kind, probe)
                    user = request["messages"][1]["content"]
                    assert user.split("\nSTUDY_DOCUMENT_START\n")[1].split("\nSTUDY_DOCUMENT_END\n")[0] == doc
                    assert rendered.count(doc) == 1
                    fixed_text = (config["recall_prompt" if not probe else "recognition_prompt"]["system"]
                                  + " " + config["recall_prompt" if not probe else "recognition_prompt"]["user"]
                                  .format(document="", probe="")).casefold()
                    for token in [lure, foil, *words]:
                        if re.search(r"(?<![a-z])" + re.escape(token.casefold()) + r"(?![a-z])", fixed_text):
                            assert token not in (lure, foil), (name, kind, token)
                            word_overlaps.add((name, "recall" if not probe else "recognition", token))
                    prompt_n = len(tok.encode(rendered, add_special_tokens=False).ids)
                    answer = label if probe else ", ".join(words)
                    # Count the continuation with EOS, including boundary retokenization.
                    rendered_answer = tok.encode(rendered + answer + "<|im_end|>", add_special_tokens=False)
                    answer_n = max(len(rendered_answer.ids) - prompt_n,
                                   len(tok.encode(answer + "<|im_end|>", add_special_tokens=False).ids))
                    cap = request["max_tokens"]
                    assert 0 < answer_n < cap and prompt_n + cap < 1000000
                    task = "recognition" if probe else "recall"
                    expected_output_tokens[task].append(answer_n)
                    calls.append({**shared, "call_id": f"{document_id}-{kind}", "task": task,
                                  "probe_type": kind if probe else "", "probe": probe, "expected_label": label,
                                  "prompt_tokens": prompt_n, "max_output_tokens": cap, "expected_output_tokens": answer_n,
                                  "rendered_prompt_sha256": digest(rendered),
                                  "payload_sha256": digest(json.dumps(request, sort_keys=True))})
            print(name, seed, "checked", flush=True)
    assert not word_overlaps, sorted(word_overlaps)
    assert len(documents) == len({d["document_sha256"] for d in documents}) == 72
    assert len(calls) == len({r["call_id"] for r in calls}) == len({r["payload_sha256"] for r in calls}) == 288
    assert Counter(r["expected_label"] for r in calls) == {"": 72, "YES": 72, "NO": 144}
    calls.sort(key=lambda r: r["call_id"])
    random.Random(ORDER_SEED).shuffle(calls)
    save_csv(out / FILES[1], [{"dispatch_index": i, **call} for i, call in enumerate(calls, 1)])
    save_csv(out / FILES[2], documents)
    evidence = {
        "version": VERSION, "documents": len(documents), "calls": len(calls),
        "prompt_tokens_total": sum(r["prompt_tokens"] for r in calls),
        "output_token_budget_total": sum(r["max_output_tokens"] for r in calls),
        "max_context_with_output": max(r["prompt_tokens"] + r["max_output_tokens"] for r in calls),
        "prompt_token_range": {
            f"{length}-{task}": [min(group), max(group)]
            for length in LENGTHS for task in expected_output_tokens
            for group in [[r["prompt_tokens"] for r in calls if r["document_tokens"] == length and r["task"] == task]]
        },
        "correct_answer_token_range_with_eos": {k: [min(v), max(v)] for k, v in expected_output_tokens.items()},
        "generic_instruction_word_overlap": sorted(word_overlaps),
        "simulated_scorer_checks": simulate(),
        "source_sha256": {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in
                          [SOURCE / "appendix_a.csv", SOURCE / "appendix_b.csv",
                           PREVIOUS / "extension_manifest.csv", RELEASE / "approved_foil_manifest.json",
                           HISTORY / "stress.py", HISTORY / "512000/configuration.json"]},
        "artifact_sha256": {name: digest((out / name).read_bytes()) for name in FILES[:-1]},
    }
    save_json(out / FILES[-1], evidence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--materialize-documents", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    assert args.output.resolve() != HERE, "Build in a scratch directory and compare sealed release files"
    build(args.output, args.materialize_documents)
    if args.verify:
        for file in FILES:
            assert (args.output / file).read_bytes() == (HERE / file).read_bytes(), file
        print("All five release artifacts reproduced byte for byte.")
