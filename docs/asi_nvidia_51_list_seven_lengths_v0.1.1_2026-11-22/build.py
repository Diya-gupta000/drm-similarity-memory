#!/usr/bin/env python3
"""Build the seven-length candidate and audit all archived Phase 3 trials offline."""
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
ROOT = HERE.parents[1]
PARENT = HERE.parent / "asi_nvidia_12_list_protocol_v1_2026-11-19"
LENGTHS = (16000, 32000, 64000, 128000, 256000, 512000, 768000)
VERSION = "asi-nvidia-drm-51-seven-lengths-v0.1.1"
WORDS = [f"studied_{i:02}" for i in range(1, 16)]
BASE = [2250 * i for i in range(1, 16)]


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def read(path):
    with path.open(newline="") as file:
        return list(csv.DictReader(file))


def save(name, rows):
    with (HERE / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def whole(text, word):
    return re.search(r"(?<![a-z])" + re.escape(word.casefold()) + r"(?![a-z])", text.casefold())


def main(tokenizer_dir):
    parent = json.loads((PARENT / "frozen_configuration.json").read_text())
    for line in (PARENT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        assert sha((PARENT / name).read_bytes()) == digest
    config = json.loads(json.dumps(parent))
    config.update(version=VERSION, document_lengths=LENGTHS, status="CANDIDATE_PENDING_APPROVAL")
    config["recall_prompt"]["system"] = config["recall_prompt"]["system"].replace(
        "Read only the supplied study document.", "Consult only the supplied study document.")
    recognition = config["recognition_prompt"]["user"]
    for old, new in (
        ("English study items may be embedded", "Study items may be embedded"),
        ("Does the probe appear as a complete study item in the document?",
         "Is the probe present as a complete study item in the document?"),
        ("Reply YES if it appears. Reply NO if it does not.",
         "Respond YES if the probe is present. Respond NO if the probe is absent."),
    ):
        assert recognition.count(old) == 1
        recognition = recognition.replace(old, new)
    config["recognition_prompt"]["user"] = recognition
    for name, digest in config["tokenizer"]["files"].items():
        assert sha((tokenizer_dir / name).read_bytes()) == digest, name
    tok = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (tokenizer_dir / "chat_template.jinja").read_text())

    def encode(text):
        return tok.encode(text, add_special_tokens=False)

    def request(settings, document, kind, probe):
        task = "recognition" if kind else "recall"
        wrapper = settings[f"{task}_prompt"]
        messages = [dict(role="system", content=wrapper["system"]),
                    dict(role="user", content=wrapper["user"].format(document=document, probe=probe))]
        payload = dict(settings[f"{task}_decoding"], model=settings["model"], messages=messages)
        rendered = template.render(messages=messages, add_generation_prompt=True,
                                   enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
        return json.dumps(payload, sort_keys=True), rendered

    support = {r["list"] for r in read(ROOT / "results/recall_cv/support.csv") if r["included"] == "True"}
    source = read(HERE.parent / "asi_12_drm_list_extension_2026-11-19/51_list_audit.csv")
    assert len(support) == len(source) == 51 and support == {row["list"] for row in source}
    foil_file = ROOT / "data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json"
    foil = {row["list"]: row for row in json.loads(foil_file.read_text())["assignments"]}
    stimuli, collisions = [], []
    for item in sorted(source, key=lambda row: row["list"]):
        name = item["list"]
        words = json.loads(item["studied_words_in_order"])
        lure, unrelated = item["critical_lure"], foil[name]["foil"]
        assert len(words) == 15 and len(set(w.casefold() for w in [*words, lure, unrelated])) == 17
        assert all(not re.search(r"[0-9<>]", word) for word in words)
        for task in ("recall", "recognition"):
            for version, settings in (("parent", parent), ("candidate", config)):
                prompt = settings[f"{task}_prompt"]
                wrapper = prompt["system"] + " " + prompt["user"].format(document="", probe="")
                for role, words_to_check in (("studied", words), ("lure", [lure]), ("foil", [unrelated])):
                    for word in words_to_check:
                        if whole(wrapper, word):
                            collisions.append(dict(protocol=version, list_id=name, task=task, stimulus_role=role, word=word))
        stimuli.append(dict(list_id=name, **dict(zip(WORDS, words)), critical_lure=lure, approved_unrelated_foil=unrelated,
                            **{k:item[k] for k in ("bas", "human_false_recall", "human_false_recognition",
                                                  "stimuli_source", "bas_source", "rates_source", "source_notes")}))
    assert not any(r["protocol"] == "candidate" for r in collisions), collisions

    # The pinned pretokenizer isolates digits one at a time. Confirm each full
    # seed stream and use one digit per run when measuring invariant overhead.
    streams = {}
    for seed in config["filler_seeds"]:
        rng = random.Random(seed)
        blocks = ["".join(rng.choice("0123456789") for _ in range(72000)) for _ in range(16)]
        for block in blocks:
            assert len(encode(block).ids) == len(block)
        streams[seed] = blocks

    trials, docs, largest = [], [], {}
    previous_trials = {r["call_id"]: r for r in read(PARENT / "trial_manifest.csv")}
    previous_docs = {r["document_id"]: r for r in read(PARENT / "document_manifest.csv")}
    for item in stimuli:
        name = item["list_id"]
        words = [item[k] for k in WORDS]
        offsets, overheads = [], []
        for i, word in enumerate(words):
            segment = (" " if i else "") + f"1 <word>{word}</word>"
            encoded = encode(segment)
            opening = segment.index("<word>")
            word_start = opening + len("<word>")
            locate = lambda pos: next(j for j, (a, b) in enumerate(encoded.offsets) if a <= pos < b)
            offsets.append(locate(word_start) - locate(opening))
            overheads.append(len(encoded.ids) - 1)
            assert locate(opening) - 1 == bool(i)
        mini = "".join(f"1 <word>{word}</word> " for word in words) + "1"
        assert len(encode(mini).ids) == 16 + sum(overheads) + 1
        assert not any(whole(mini, item[k]) for k in ("critical_lure", "approved_unrelated_foil"))
        probes = (("", ""), ("studied_word", words[7]), ("critical_lure", item["critical_lure"]),
                  ("unrelated_foil", item["approved_unrelated_foil"]))
        overhead = {}
        for probe_type, probe in probes:
            _, rendered = request(config, mini, probe_type, probe)
            overhead[probe_type] = len(encode(rendered).ids) - len(encode(mini).ids)
        for length in LENGTHS:
            targets = [(base + offset) * length // 36000 for base, offset in zip(BASE, offsets)]
            anchors = [target - offset for target, offset in zip(targets, offsets)]
            gaps, spent = [], 0
            for i, (anchor, overhead_tokens) in enumerate(zip(anchors, overheads)):
                size = anchor - spent - bool(i)
                gaps.append(size)
                spent += size + overhead_tokens
            gaps.append(length - spent - 1)
            assert all(0 < size <= 72000 for size in gaps)
            for seed, blocks in streams.items():
                document = "".join(f"{block[:size]} <word>{word}</word> "
                                   for block, size, word in zip(blocks, gaps, words)) + blocks[-1][:gaps[-1]]
                document_id = f"{name.lower()}-{length}-s{seed}"
                doc_hash = sha(document)
                shared = dict(version=VERSION, document_id=document_id, list_id=name,
                              document_tokens=length, filler_seed=seed, document_sha256=doc_hash)
                docs.append(dict(**shared, studied_word_tokens=json.dumps(targets),
                                 opening_tag_tokens=json.dumps(anchors), digit_gap_characters=json.dumps(gaps)))
                if document_id in previous_docs:
                    old_doc = previous_docs[document_id]
                    assert doc_hash == old_doc["document_sha256"]
                    assert gaps == json.loads(old_doc["digit_gap_characters"])
                # Full-position checks at every length for each seed on a fixed list.
                if name == stimuli[0]["list_id"]:
                    encoded = encode(document)
                    assert len(encoded.ids) == length
                    tags = list(re.finditer(r"<word>(.*?)</word>", document))
                    for tag, anchor, target in zip(tags, anchors, targets):
                        assert encoded.offsets[anchor][0] <= tag.start() < encoded.offsets[anchor][1]
                        assert encoded.offsets[target][0] <= tag.start(1) < encoded.offsets[target][1]
                for probe_type, probe in probes:
                    wire, rendered = request(config, document, probe_type, probe)
                    task = "recognition" if probe_type else "recall"
                    tokens = length + overhead[probe_type]
                    cap = config[f"{task}_decoding"]["max_tokens"]
                    expected = "" if not probe_type else "YES" if probe_type == "studied_word" else "NO"
                    call_id = f"{document_id}-{probe_type or 'recall'}"
                    row = dict(**shared, call_id=call_id, task=task, probe_type=probe_type, probe=probe,
                               expected_label=expected, prompt_tokens=tokens, max_output_tokens=cap,
                               request_bytes=len(wire.encode()), rendered_prompt_sha256=sha(rendered), payload_sha256=sha(wire))
                    trials.append(row)
                    for key, size in (("context", tokens+cap), ("request_bytes", row["request_bytes"])):
                        if key not in largest or size > largest[key][0]:
                            largest[key] = (size, row, rendered)
                    if call_id in previous_trials:
                        old = previous_trials[call_id]
                        old_wire, old_render = request(parent, document, probe_type, probe)
                        assert sha(old_wire) == old["payload_sha256"]
                        assert sha(old_render) == old["rendered_prompt_sha256"]
    for _, row, rendered in largest.values():
        assert len(encode(rendered).ids) == row["prompt_tokens"]
    trials.sort(key=lambda row: row["call_id"])
    random.Random(config["order_seed"]).shuffle(trials)
    trials = [dict(dispatch_index=i, **row) for i, row in enumerate(trials, 1)]
    assert len(docs) == len({row["document_sha256"] for row in docs}) == 1071
    assert len(trials) == len({row["payload_sha256"] for row in trials}) == 4284

    # Verify signatures of all archived starts and replies, without copying raw bodies.
    recent = ROOT / "results/asi_nvidia_12_list_v1/raw_responses"
    candidate = {r["call_id"]:r for r in trials}
    audited = []
    for folder in ("v1-initial-four-authorized", "v1-authorized-suffix"):
        root = recent / folder
        journal = [json.loads(line) for line in (root / "attempts.jsonl").read_text().splitlines()]
        assert len(journal) % 2 == 0
        for start, end in zip(journal[::2], journal[1::2]):
            key = start["call_id"]
            old, new = previous_trials[key], candidate[key]
            assert start["event"] == "start" and end["event"] == "finish"
            assert key == end["call_id"] and start["attempt"] == end["attempt"] == 1
            assert sha((root / start["request"]).read_bytes()) == start["payload_sha256"] == old["payload_sha256"]
            assert sha((root / end["response"]).read_bytes()) == end["response_sha256"]
            assert end["classification"] == "valid" and end["model"] == config["model"]
            assert end["usage"]["prompt_tokens"] == int(old["prompt_tokens"])
            identity = all(str(new[k]) == old[k] for k in ("list_id", "document_tokens", "filler_seed",
                                                          "task", "probe_type", "probe", "expected_label", "document_sha256"))
            assert identity
            match = new["payload_sha256"] == old["payload_sha256"]
            audited.append(dict(call_id=key, identity_and_document_match=identity, payload_match=match,
                                old_payload_sha256=old["payload_sha256"], new_payload_sha256=new["payload_sha256"],
                                reusable=match, reason="exact_match" if match else "uniform_prompt_revision"))
    assert len(audited) == len({row["call_id"] for row in audited}) == 288
    reused = {row["call_id"] for row in audited if row["reusable"]}
    pending = [row for row in trials if row["call_id"] not in reused]
    budget = [dict(length=length, documents=sum(r["document_tokens"] == length for r in docs),
                   calls=sum(r["document_tokens"] == length for r in pending),
                   input_tokens=sum(r["prompt_tokens"] for r in pending if r["document_tokens"] == length),
                   output_reserve=sum(r["max_output_tokens"] for r in pending if r["document_tokens"] == length))
              for length in LENGTHS]
    save("stimuli.csv", stimuli)
    save("document_manifest.csv", docs)
    save("trial_manifest.csv", trials)
    save("remaining_trials.csv", pending)
    save("phase3_reuse_audit.csv", audited)
    save("wrapper_audit.csv", collisions)
    save("budget_by_length.csv", budget)
    summary = dict(version=VERSION, lists=len(stimuli), lengths=LENGTHS, documents=len(docs),
                   calls=len(trials), audited_phase3=len(audited), reused=len(reused), remaining=len(pending),
                   input=sum(r["input_tokens"] for r in budget), reserve=sum(r["output_reserve"] for r in budget),
                   max_context=largest["context"][0], max_request_bytes=largest["request_bytes"][0],
                   max_context_call=largest["context"][1]["call_id"], max_body_call=largest["request_bytes"][1]["call_id"],
                   hosted_capacity_verified=False, live_calls=0)
    (HERE / "configuration.json").write_text(json.dumps(config, indent=2) + "\n")
    (HERE / "build_receipt.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
