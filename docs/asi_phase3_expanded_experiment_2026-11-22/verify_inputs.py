#!/usr/bin/env python3
"""Independently reconstruct and verify frozen inputs without any API access."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "docs/asi_nvidia_12_list_protocol_v1_2026-11-19"
WEEK7 = ROOT / "docs/asi_week7_final_protocol_2026-12-28"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def verify():
    ledger = RELEASE / "SHA256SUMS"
    for line in ledger.read_text().splitlines():
        expected, path = line.split()
        assert sha((RELEASE / path).read_bytes()) == expected, path
    config = json.loads((RELEASE / "frozen_configuration.json").read_text())
    assert config["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert config["endpoint"] == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert config["document_lengths"] == [128000, 512000] and config["filler_seeds"] == [1, 2, 3]
    pinned = {}
    for name, expected in config["tokenizer"]["files"].items():
        data = subprocess.check_output(
            ["git", "show", f"{config['historical_archive_commit']}:output/nvidia_filler_pilot_2026-11-07/tokenizer/{name}"],
            cwd=ROOT)
        assert sha(data) == expected
        pinned[name] = data.decode()
    tokenizer = Tokenizer.from_str(pinned["tokenizer.json"])
    env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
    template = env.from_string(pinned["chat_template.jinja"])
    appendix = defaultdict(list)
    for row in rows(ROOT / "data/verified/appendix_a.csv"):
        appendix[row["list"]].append((int(row["position"]), row["word"]))
    rates = {row["critical_item"]: row for row in rows(ROOT / "data/verified/appendix_b.csv")}
    foil_bytes = (ROOT / "data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json").read_bytes()
    foils = {row["list"]: row for row in json.loads(foil_bytes)["assignments"]}
    stimuli = {row["list_id"]: row for row in rows(RELEASE / "frozen_12_list_manifest.csv")}
    assert list(stimuli) == "Car Cold Command Cup Fruit Justice Lion Long Mutton Needle Pen Window".split()
    study = {}
    for name, row in stimuli.items():
        words = [row[f"studied_{i:02}"] for i in range(1, 16)]
        assert list(enumerate(words, 1)) == sorted(appendix[name])
        lure, foil = row["critical_lure"], row["approved_unrelated_foil"]
        assert (lure, foil) == (foils[name]["critical_lure"], foils[name]["foil"])
        assert lure == name.casefold() and sha(foil_bytes) == row["foil_release_sha256"]
        for key, source in (("bas", "mean_bas"), ("human_false_recall", "false_recall"),
                            ("human_false_recognition", "false_recognition")):
            assert row[key] == rates[lure][source]
        study[name] = words, lure, foil

    trials = rows(RELEASE / "trial_manifest.csv")
    grouped = defaultdict(list)
    for trial in trials:
        grouped[trial["document_id"]].append(trial)
    order = sorted(row["call_id"] for row in trials)
    random.Random(config["order_seed"]).shuffle(order)
    assert len(order) == len(set(order)) == 288
    assert order == [row["call_id"] for row in trials]
    assert [int(row["dispatch_index"]) for row in trials] == list(range(1, 289))
    streams = {}
    for seed in config["filler_seeds"]:
        rng = random.Random(seed)
        streams[seed] = ["".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16)]
    keys, payloads = Counter(), set()
    documents = rows(RELEASE / "document_manifest.csv")
    assert len(documents) == len(grouped) == 72
    assert {(row["list_id"], int(row["document_tokens"]), int(row["filler_seed"])) for row in documents} == {
        (name, length, seed) for name in stimuli for length in config["document_lengths"] for seed in streams}
    for meta in documents:
        name = meta["list_id"]
        words, lure, foil = study[name]
        seed = int(meta["filler_seed"])
        lengths = json.loads(meta["digit_gap_characters"])
        assert len(lengths) == 16 and all(0 < n <= 72000 for n in lengths)
        gaps = [block[:size] for block, size in zip(streams[seed], lengths)]
        document = "".join(f"{gap} <word>{word}</word> " for gap, word in zip(gaps, words)) + gaps[-1]
        tags = list(re.finditer(r"<word>(.*?)</word>", document))
        assert [tag[1] for tag in tags] == words
        assert sha(document.encode()) == meta["document_sha256"]
        encoding = tokenizer.encode(document, add_special_tokens=False)
        assert len(encoding.ids) == int(meta["document_tokens"])
        for label, group in (("opening_tag_tokens", 0), ("studied_word_tokens", 1)):
            positions = json.loads(meta[label])
            assert len(positions) == len(tags)
            for tag, token in zip(tags, positions):
                start, end = encoding.offsets[token]
                assert start <= tag.start(group) < end
        expected = {"": ("", ""), "studied_word": (words[7], "YES"),
                    "critical_lure": (lure, "NO"), "unrelated_foil": (foil, "NO")}
        group = grouped[meta["document_id"]]
        assert len(group) == 4 and {r["probe_type"] for r in group} == set(expected)
        for trial in group:
            probe_type = trial["probe_type"]
            probe, key = expected[probe_type]
            task = "recognition" if probe_type else "recall"
            assert trial["task"] == task
            assert trial["call_id"] == f"{meta['document_id']}-{probe_type or 'recall'}"
            assert (trial["probe"], trial["expected_label"]) == (probe, key)
            assert all(trial[k] == meta[k] for k in ("list_id", "document_tokens", "filler_seed", "document_sha256"))
            assert not probe_type or (probe in [tag[1] for tag in tags]) == (key == "YES")
            prompt = config[f"{task}_prompt"]
            wrapper = prompt["system"] + " " + prompt["user"].format(document="", probe="")
            for word in [*words, lure, foil]:
                pattern = r"(?<![a-z])" + re.escape(word.casefold()) + r"(?![a-z])"
                assert not re.search(pattern, wrapper.casefold())
                if word in (lure, foil):
                    assert not re.search(pattern, document.casefold())
            messages = [{"role": "system", "content": prompt["system"]},
                        {"role": "user", "content": prompt["user"].format(document=document, probe=probe)}]
            rendered = template.render(messages=messages, add_generation_prompt=True,
                                       enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
            payload = dict(config[f"{task}_decoding"], model=config["model"], messages=messages)
            assert rendered.count(document) == 1
            assert len(tokenizer.encode(rendered, add_special_tokens=False).ids) == int(trial["prompt_tokens"])
            assert sha(rendered.encode()) == trial["rendered_prompt_sha256"]
            assert sha(json.dumps(payload, sort_keys=True).encode()) == trial["payload_sha256"]
            payloads.add(trial["payload_sha256"])
            keys[f"{probe_type or 'recall'}:{key or 'ordered_words'}"] += 1
    assert len(payloads) == 288 and list(sorted(keys.values())) == [72] * 4
    gate_bytes = (WEEK7 / "gate_roster.json").read_bytes()
    gate = json.loads(gate_bytes)
    assert [(row["length"], row["call_id"].split("-", 2)[2]) for row in gate] == [
        (length, task) for length in config["document_lengths"] for task in ("recall", "studied_word")]
    return dict(release_ledger_sha256=sha(ledger.read_bytes()), lists=len(study), study_words=180,
                documents=len(documents), requests=len(payloads), recognition_requests=216,
                answer_keys=dict(keys), gate_roster_sha256=sha(gate_bytes), live_requests=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    with parser.parse_args().receipt.open("x") as out:
        json.dump(verify(), out, indent=2)
        out.write("\n")
