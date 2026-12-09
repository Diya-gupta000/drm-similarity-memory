#!/usr/bin/env python3
"""Independently reconstruct all document/request hashes and verify the approved delta."""
import csv
import hashlib
import json
from pathlib import Path
import random
import re
import sys

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "asi_nvidia_51_list_seven_lengths_2026-11-22"


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def read(directory, file):
    with (directory / file).open(newline="") as handle:
        return list(csv.DictReader(handle))


def verify(tokenizer_dir):
    config = json.loads((HERE / "configuration.json").read_bytes())
    parent = json.loads((OLD / "configuration.json").read_bytes())
    expected = json.loads(json.dumps(parent))
    expected["version"] = "asi-nvidia-drm-51-seven-lengths-v0.1.1"
    old_text = expected["recognition_prompt"]["user"]
    expected["recognition_prompt"]["user"] = old_text.replace(
        "English study items may be embedded", "Study items may be embedded").replace(
        "Does the probe appear as a complete study item in the document?",
        "Is the probe present as a complete study item in the document?").replace(
        "Respond YES if it appears. Respond NO if it does not.",
        "Respond YES if the probe is present. Respond NO if the probe is absent.")
    assert config == expected
    assert (HERE / "stimuli.csv").read_bytes() == (OLD / "stimuli.csv").read_bytes()
    for name, digest in config["tokenizer"]["files"].items():
        assert sha((tokenizer_dir / name).read_bytes()) == digest
    tok = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (tokenizer_dir / "chat_template.jinja").read_text())

    def encode(text):
        return tok.encode(text, add_special_tokens=False)

    def render(messages):
        return template.render(messages=messages, add_generation_prompt=True,
                               enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")

    documents = read(HERE, "document_manifest.csv")
    previous = {row["document_id"]: row for row in read(OLD, "document_manifest.csv")}
    trials = read(HERE, "trial_manifest.csv")
    old_trials = {row["call_id"]: row for row in read(OLD, "trial_manifest.csv")}
    grouped = {}
    for row in trials:
        grouped.setdefault(row["document_id"], []).append(row)
    stimuli = {row["list_id"]: row for row in read(HERE, "stimuli.csv")}
    digit_streams = {}
    for seed in config["filler_seeds"]:
        rng = random.Random(seed)
        digit_streams[seed] = ["".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16)]
    changed, unchanged, overheads = 0, 0, {}
    for n, doc in enumerate(documents, 1):
        ident = doc["document_id"]
        assert {**doc, "version": previous[ident]["version"]} == previous[ident]
        selected = stimuli[doc["list_id"]]
        words = [selected[f"studied_{index:02}"] for index in range(1, 16)]
        digits = digit_streams[int(doc["filler_seed"])]
        gaps = [stream[:gap] for stream, gap in zip(digits, json.loads(doc["digit_gap_characters"]))]
        document = " ".join(fragment for pair in zip(gaps, (f"<word>{word}</word>" for word in words))
                            for fragment in pair) + " " + gaps[-1]
        assert sha(document) == doc["document_sha256"], ident
        tags = list(re.finditer(r"<word>(.*?)</word>", document))
        assert [tag[1] for tag in tags] == words
        for key in ("critical_lure", "approved_unrelated_foil"):
            assert not re.search(r"(?<![a-z])" + re.escape(selected[key].casefold()) + r"(?![a-z])", document.casefold())
        enc = encode(document)
        assert len(enc.ids) == int(doc["document_tokens"]), ident
        for points, group in (("opening_tag_tokens", 0), ("studied_word_tokens", 1)):
            for token_index, tag in zip(json.loads(doc[points]), tags):
                start, end = enc.offsets[token_index]
                assert start <= tag.start(group) < end
        del enc
        obligations = {"": ("", ""), "studied_word": (words[7], "YES"),
                       "critical_lure": (selected["critical_lure"], "NO"),
                       "unrelated_foil": (selected["approved_unrelated_foil"], "NO")}
        assert len(grouped[ident]) == 4 and {r["probe_type"] for r in grouped[ident]} == obligations.keys()
        for trial in grouped[ident]:
            old = old_trials[trial["call_id"]]
            task = trial["task"]
            probe, label = obligations[trial["probe_type"]]
            assert trial["probe"] == probe and trial["expected_label"] == label
            assert all(trial[key] == doc[key] for key in ("document_tokens", "document_sha256", "list_id", "filler_seed"))
            wrapper = config[f"{task}_prompt"]
            decode = config[f"{task}_decoding"]
            assert int(trial["max_output_tokens"]) == decode["max_tokens"]
            assert wrapper["user"].count("{document}") == 1
            assert wrapper["user"].count("{probe}") == (task == "recognition")
            if probe:
                assert "\nPROBE: {probe}\n" in wrapper["user"]
            def messages(text):
                return [{"role": "system", "content": wrapper["system"]},
                        {"role": "user", "content": wrapper["user"].format(document=text, probe=probe)}]
            full = messages(document)
            wire = json.dumps({**decode, "model": config["model"], "messages": full}, sort_keys=True)
            assert sha(wire) == trial["payload_sha256"] and len(wire.encode()) == int(trial["request_bytes"])
            assert sha(render(full)) == trial["rendered_prompt_sha256"]
            key = doc["list_id"], task, probe
            if key not in overheads:
                small = re.sub(r"[0-9]+", "1", document)
                compact = render(messages(small))
                base = len(encode(compact).ids)
                overheads[key] = base - len(encode(small).ids)
                answer = label or ", ".join(words)
                assert 0 < len(encode(compact + answer + "<|im_end|>").ids) - base < decode["max_tokens"]
            assert int(trial["prompt_tokens"]) == int(doc["document_tokens"]) + overheads[key]
            if task == "recall":
                assert {**trial, "version": old["version"]} == old
                unchanged += 1
            else:
                assert all(trial[k] == old[k] for k in trial if k not in
                           ("version", "payload_sha256", "rendered_prompt_sha256", "prompt_tokens", "request_bytes"))
                assert trial["payload_sha256"] != old["payload_sha256"]
                assert trial["rendered_prompt_sha256"] != old["rendered_prompt_sha256"]
                changed += 1
        if n % 153 == 0:
            print(f"Verified full tokenization and hashes for {n}/{len(documents)} documents", flush=True)
    assert (len(documents), changed, unchanged) == (1071, 3213, 1071)
    assert len(trials) == len({row["payload_sha256"] for row in trials}) == 4284
    return dict(documents_fully_tokenized=1071, canonical_requests_independently_hashed=4284,
                rendered_prompts_independently_hashed=4284, recall_payloads_unchanged=unchanged,
                recognition_payloads_changed=changed, recognition_probe_fields_verified=changed, live_calls=0)


if __name__ == "__main__":
    report = verify(Path(sys.argv[1]))
    (HERE / "independent_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
