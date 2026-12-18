"""Check outputs from the original offline validator and reconstruct requests locally."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validate_controls as baseline


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    protocol = Path(__file__).resolve().parents[1]
    root = protocol.parents[1]
    config = baseline.load(root / "results/nvidia_128k_matched_recall_recognition/configuration.json")
    outputs = {}
    for name in ("document_manifest.csv", "proposed_trials.csv", "offline_audit.json",
                 "candidates.csv", "archived_documents_audit.csv"):
        data = (args.replay / name).read_bytes()
        assert data == (protocol / name).read_bytes(), name
        outputs[name] = hashlib.sha256(data).hexdigest()

    docs = {row["document_id"]: row for row in rows(protocol / "document_manifest.csv")}
    calls = rows(protocol / "proposed_trials.csv")
    candidates = rows(protocol / "candidates.csv")
    candidate_strings = {r[field].casefold() for r in candidates for field in ("label", "code")}
    pattern = re.compile("|".join(sorted(candidate_strings)))
    assert len(docs) == len(list((args.replay / "documents").glob("*.txt"))) == 30
    assert len(calls) == len({r["call_id"] for r in calls}) == 60
    seed_grid = list(itertools.product((128000, 512000), (10, 30, 50, 70, 90), (1, 2, 3)))
    expected_order = [f"rc-{length}-p{depth}-s{seed}-{role}"
                      for length, depth, seed in seed_grid for role in ("present", "absent")]
    random.Random(2026111602).shuffle(expected_order)
    assert [r["call_id"] for r in calls] == expected_order
    assert [int(r["proposed_order"]) for r in calls] == list(range(1, 61))

    with tempfile.TemporaryDirectory() as scratch:
        tokenizer, template = baseline.load_tokenizer(root, config, Path(scratch))

        def encode(value):
            return tokenizer.encode(value, add_special_tokens=False)

        def render(messages):
            return template.render(messages=messages, add_generation_prompt=True,
                                   enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")

        verified_docs = []
        bodies = {}
        for length, depth, seed in seed_grid:
            key = f"rc-{length}-p{depth}-s{seed}"
            row = docs[key]
            data = (args.replay / "documents" / f"{key}.txt").read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            assert digest == row["document_sha256"]
            doc = data.decode()
            record = re.fullmatch(r"([0-9]+)\n<record>([A-Z][0-9](?:[A-Z][0-9]){2}) "
                                  r"([A-Z][0-9](?:[A-Z][0-9]){2})</record>\n([0-9]+)", doc)
            assert record is not None and record.groups()[1:3] == (row["present_label"], row["present_code"])
            expected_strings = [row["present_label"].lower(), row["present_code"].lower()]
            assert pattern.findall(baseline.norm(doc)) == expected_strings
            without_tags = doc.replace("<record>", "").replace("</record>", "")
            assert pattern.findall(baseline.norm(without_tags)) == expected_strings
            assert all(doc.count(row[k]) == 1 for k in ("present_label", "present_code"))
            assert all(row[k] not in baseline.norm(doc).upper() for k in ("absent_label", "withheld_code"))
            enc = encode(doc)
            start = doc.index("<record>")
            target = length * depth // 100
            assert len(enc.ids) == length == int(row["document_tokens"])
            start_token = baseline.offset(enc, start)
            assert start_token == target == int(row["record_token_start"])
            assert start == int(row["record_character_start"])
            for field in ("label", "code"):
                assert baseline.offset(enc, doc.index(row[f"present_{field}"])) == int(row[f"{field}_token_start"])
            bodies[key] = doc
            verified_docs.append(dict(document_id=key, sha256=digest, tokens=length, record_offset=start_token))

        verified_calls = []
        targets = {}
        for row in calls:
            key = row["document_id"]
            doc, document = bodies[key], docs[key]
            role = row["control"]
            label = document[f"{role}_label"]
            answer = document["present_code"] if role == "present" else "NOT FOUND"
            assert row["call_id"] == f"{key}-{role}" and row["query_label"] == label and row["expected"] == answer
            assert row["model"] == config["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
            assert row["document_sha256"] == document["document_sha256"]
            user = baseline.USER.format(document=doc, label=label)
            messages = [{"role": "system", "content": baseline.SYSTEM}, {"role": "user", "content": user}]
            payload = dict(config["recognition_decoding"], model=row["model"], messages=messages)
            assert pattern.findall(baseline.norm(baseline.SYSTEM + user)) == [
                document["present_label"].lower(), document["present_code"].lower(), label.lower()]
            payload_hash = baseline.sha(json.dumps(payload, sort_keys=True))
            rendered = render(messages)
            rendered_hash = baseline.sha(rendered)
            assert payload_hash == row["payload_sha256"] and rendered_hash == row["rendered_sha256"]
            enc = encode(rendered)
            length = int(document["document_tokens"])
            assert len(enc.ids) == int(row["prompt_tokens"]) == length + 101
            start = baseline.offset(enc, rendered.index(doc) + doc.index("<record>"))
            assert start == int(row["prompt_record_token_start"]) == int(document["record_token_start"]) + 72
            assert int(row["output_reserve"]) == payload["max_tokens"] == 8
            # Also check common whitespace-prefixed realizations and reserve a stop token.
            sizes = {prefix: len(encode(prefix + answer).ids) for prefix in ("", " ", "\n")}
            for prefix in sizes:
                ids = encode(prefix + answer).ids
                assert tokenizer.decode(ids, skip_special_tokens=False).strip() == answer
            assert max(sizes.values()) + 1 <= 8
            targets[answer] = sizes
            verified_calls.append(dict(call_id=row["call_id"], payload_sha256=payload_hash,
                                       rendered_sha256=rendered_hash, tokens=len(enc.ids), record_offset=start))

        smoke = []
        for length in (128000, 512000):
            doc, _ = baseline.build(tokenizer, length, length // 2,
                                    baseline.digit_stream(901, "left", length),
                                    baseline.digit_stream(901, "right", length), candidates[6])
            assert pattern.findall(baseline.norm(doc)) == [
                candidates[6]["label"].lower(), candidates[6]["code"].lower()]
            messages = [{"role": "system", "content": baseline.SYSTEM},
                        {"role": "user", "content": baseline.USER.format(
                            document=doc, label=candidates[6]["label"])}]
            payload = dict(config["recognition_decoding"], model=config["model"], messages=messages)
            rendered = render(messages)
            assert len(encode(rendered).ids) == length + 101
            smoke.append(dict(probe_id=f"tech-{length}-p50-s901", document_sha256=baseline.sha(doc),
                              payload_sha256=baseline.sha(json.dumps(payload, sort_keys=True)),
                              rendered_sha256=baseline.sha(rendered), prompt_tokens=length + 101))

    checks = dict.fromkeys((
        "deterministic_generation", "document_lengths", "document_hashes", "record_offsets",
        "positive_label_unique", "positive_code_binding", "negative_label_absent",
        "withheld_code_absent", "scoped_vocabulary_and_archive_collision_replay",
        "normalization_and_boundary_checks", "standalone_prompt_reconstruction",
        "payload_and_rendered_hashes", "answer_keys", "local_prompt_budget",
        "local_output_budget", "seeded_request_order",
    ), "PASS")
    checks["hosted_settings_capacity_and_token_parity"] = "UNVERIFIABLE"
    receipt = dict(status="PASS", checks=checks, reproduced_files=outputs,
                   documents=verified_docs, calls=verified_calls,
                   target_token_counts=targets, smoke_probes_not_sent=smoke, model_calls_made=0)
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
