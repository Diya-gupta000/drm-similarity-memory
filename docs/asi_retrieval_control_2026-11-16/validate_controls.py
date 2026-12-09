"""Build and audit proposed retrieval controls. This script only uses local files."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import random
import re
import subprocess
import unicodedata
from pathlib import Path

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

PIN = "044ef889586cafca1e090e1c9dbf3180972ced27"
PILOT = "output/nvidia_filler_pilot_2026-11-07"
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
CANDIDATE_SEED = 2026111601
ORDER_SEED = 2026111602
SEEDS = (1, 2, 3)
LENGTHS = (128000, 512000)
POSITIONS = (10, 30, 50, 70, 90)
SYSTEM = "Use only the study document. Follow the required answer format exactly."
START = "\nSTUDY_DOCUMENT_START\n"
END = "\nSTUDY_DOCUMENT_END\n"
USER = (
    "Find the exact label in a <record>LABEL CODE</record> entry between the study boundaries. "
    "Return only its code, preserving case. If no entry has that exact label, return exactly NOT FOUND."
    + START + "{document}" + END + "\nQUERY LABEL: {label}\n"
)


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def norm(value):
    return unicodedata.normalize("NFKC", value).casefold()


def load(path):
    return json.loads(path.read_bytes())


def csvout(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def jsonout(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def vocabulary(root):
    sources = {}

    def add(path, values):
        sources[str(path.relative_to(root))] = {
            "sha256": sha(path.read_bytes()),
            "terms": set(v.strip() for v in values if isinstance(v, str) and v.strip()),
        }

    def read_csv(path, fields):
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", newline="") as stream:
            return [row[field] for row in csv.DictReader(stream) for field in fields]

    base = root / "data/v1.0"
    studied = read_csv(base / "appendix_a.csv", ["word"])
    lures = read_csv(base / "appendix_b.csv", ["critical_item"])
    assert len(studied) == 825 and len(lures) == 55
    add(base / "appendix_a.csv", studied)
    add(base / "appendix_b.csv", lures)
    support = []
    for task in ("recall", "recognition"):
        path = root / "results" / f"{task}_cv/support.csv"
        with path.open(newline="") as stream:
            names = {norm(r["list"]) for r in csv.DictReader(stream) if r["included"] == "True"}
        assert len(names) == 51 and names <= set(map(norm, lures))
        support.append(names)
        add(path, names)
    assert support[0] == support[1]
    differences = root / "docs/phoebe_asi_results_audit_2026-11-13/evidence/workbook_stimulus_differences.csv"
    add(differences, read_csv(differences, ("chang_word", "roediger_word")))
    week6 = root / "data/qc/week6_2026-10-19"
    approval = week6 / "final_release_2026-10-21/approved_foil_manifest.json"
    approved = load(approval)["assignments"]
    assert {norm(r["list"]) for r in approved} == support[0] and len(approved) == 51
    add(approval, [r["foil"] for r in approved])
    joined_path = root / "data/qc/week8_qwen3_preparation_2026-10-31/approved_stimuli_joined.json"
    joined = load(joined_path)
    assert {r["list"]: r["foil"] for r in joined} == {r["list"]: r["foil"] for r in approved}
    add(joined_path, [v for r in joined for v in [r["critical_lure"], r["foil"], *r["studied_words"]]])
    manifest = root / "results/nvidia_tagged_recognition/manifest.json"
    add(manifest, [r["probe"] for r in load(manifest)["calls"]])
    path = week6 / "foil_candidate_pool.json"
    add(path, [r[0] for r in load(path)])
    csv_sources = {
        "foil_screening.csv.gz": ("candidate",),
        "unresolved_lexical_rejections.csv": ("candidate",),
        "unresolved_diagnosis.csv": ("max_only_candidate",),
        "numeric_first_pass_inventory.csv": ("proposed_foil",),
        "human_review_48.csv": ("proposed_foil",),
        "final_human_review/comparison_all_51.csv": ("original_foil", "proposed_foil"),
        "final_human_review/pair_review_all_54.csv": ("proposed_foil",),
        "final_human_review/approval_worksheet/alternatives_zipf080.csv": (
            "Current proposed foil", "Alternative candidate"),
        "policy_comparison_2026-10-20/approval_comparison_51.csv": (
            "Current ±0.80 proposed foil", "Earlier ±1.00 click-scenario foil", "Preferred ±1.00 proposed foil"),
        "noun_only_2026-10-21/proposed_noun_only_51.csv": (
            "Original proposed foil", "PDF reviewed foil", "Proposed noun replacement", "Proposed foil"),
        "pos_matching_2026-10-21/proposed_pos_matched_51.csv": (
            "Proposed foil", "Previous noun-only foil", "Original PDF-reviewed foil"),
        "final_pos_review_2026-10-21/final_pos_matched_51_proposed.csv": (
            "Proposed foil", "Prior POS proposal foil", "Original PDF-reviewed foil"),
        "frequency_boundary_candidates.csv": ("candidate",),
        "unresolved_near_misses.csv": ("candidate",),
        "inventory_and_proposed_foils.csv": ("proposed_foil",),
        "alternative_search_all_lists.csv": ("existing_foil", "alternative_foil"),
        "proposed_final_51_foils.csv": ("Proposed final foil",),
        "independent_review/updated_51_foil_review.csv": (
            "Original proposed foil", "Suggested replacement", "Proposed next foil"),
        "noun_only_2026-10-21/foil_pos_audit_51.csv": ("Original proposed foil", "PDF reviewed foil"),
        "provisional_51_2026-10-20/foil_manifest_51.csv": ("Proposed foil",),
    }
    for filename, fields in csv_sources.items():
        path = week6 / filename
        add(path, read_csv(path, fields))
    path = week6 / "foil_lexical_exclusions.json"
    rules = load(path)
    add(path, [*rules["excluded"], *rules["irregular_variants"],
               *(variant for group in rules["irregular_variants"].values() for variant in group)])
    words = set().union(*(r["terms"] for r in sources.values()), {"choir", "edition"})
    words |= {part for word in words for part in re.findall(r"[^\W_]+", word)}
    receipt = {path: {"sha256": r["sha256"], "distinct_terms": len(r["terms"])}
               for path, r in sources.items()}
    return words, receipt


def archives(root):
    paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", PIN, "--",
                                     "output/nvidia_filler_pilot_2026-11-07/materials",
                                     "output/nvidia_at_filler_2026-11-08/materials",
                                     "output/nvidia_length_sweep_2026-11-08/materials"], cwd=root)
    for path in paths.decode().splitlines():
        material = json.loads(git_blob(root, path))
        yield path, material["document"], material["document_sha256"]
    results = root / "results"
    folders = [results / "nvidia_128k_matched_recall_recognition",
               *(results / "nvidia_extended_context_2026_11" / str(n)
                 for n in (256000, 384000, 512000, 768000))]
    for folder in folders:
        for row in load(folder / "stimuli.json"):
            path = folder / row["document_path"]
            yield str(path.relative_to(root)), path.read_bytes().decode(), row["document_sha256"]
    for name, payload_dir in (("nvidia_tagged_recognition", "full/payloads"),
                              ("nvidia_nano_omni_recognition", "payloads")):
        path = results / name
        manifest = load(path / "manifest.json")["calls"]
        payloads = {r["payload_sha256"]: r["document_sha256"] for r in manifest}
        for payload_hash, document_hash in payloads.items():
            file = path / payload_dir / f"{payload_hash}.json"
            payload = load(file)
            assert sha(json.dumps(payload, sort_keys=True)) == payload_hash
            content = payload["messages"][1]["content"]
            doc = content.split(START, 1)[1].split(END, 1)[0]
            yield str(file.relative_to(root)), doc, document_hash


def git_blob(root, path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=root)


def candidates(words):
    rng = random.Random(CANDIDATE_SEED)
    folded = {word.casefold() for word in words}
    normalized = {norm(word) for word in words}
    used = set()
    result = []
    rejected = 0
    while len(result) < 12:
        label, code = ("".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + rng.choice("0123456789")
                               for _ in range(3)) for _ in range(2))
        tokens = {norm(label), norm(code)}
        boundaries = [re.compile(rf"(?<!\w){re.escape(token)}(?!\w)") for token in tokens]
        lexicon = folded | normalized
        checks = dict(
            exact_casefold_hits=len(tokens & folded),
            exact_nfkc_hits=len(tokens & normalized),
            whole_word_hits=sum(bool(pattern.search(word)) for pattern in boundaries for word in lexicon),
            substring_hits=sum(token in word or word in token for token in tokens for word in lexicon),
            duplicate_hits=int(len(tokens) != 2) + len(tokens & used),
        )
        # The candidate is a single alphanumeric word, so any reverse whole-word
        # collision is already an exact match.
        if any(checks.values()):
            rejected += 1
            continue
        index = len(result)
        role = ("present" if index % 2 == 0 else "absent") if index < 6 else "reserve"
        result.append(dict(candidate_id=f"RC-{index+1:02d}", label=label, code=code,
                           role=role, seed_block=index // 2 + 1 if index < 6 else "", **checks))
        used.update(tokens)
    return result, rejected


def load_tokenizer(root, config, scratch):
    for name, expected in config["tokenizer"]["files"].items():
        data = git_blob(root, f"{PILOT}/tokenizer/{name}")
        assert sha(data) == expected
        (scratch / name).write_bytes(data)
    tok = Tokenizer.from_file(str(scratch / "tokenizer.json"))
    template = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
        (scratch / "chat_template.jinja").read_text())
    return tok, template


def digit_stream(seed, side, count):
    # Independent left/right streams, with common prefixes across lengths/depths.
    rng = random.Random(f"asi-retrieval-v1:{seed}:{side}")
    return "".join(rng.choice("0123456789") for _ in range(count))


def offset(encoding, character):
    return next(i for i, (start, end) in enumerate(encoding.offsets) if start <= character < end)


def build(tok, length, target, left, right, present):
    marker = f"<record>{present['label']} {present['code']}</record>"
    # Measure separator overhead before constructing the large documents.
    sample = "0123456789\n" + marker + "\n0123456789"
    enc = tok.encode(sample, add_special_tokens=False)
    left_size = target - (offset(enc, 11) - 10)
    fixed_tokens = len(enc.ids) - 20
    right_size = length - left_size - fixed_tokens
    document = left[:left_size] + "\n" + marker + "\n" + right[:right_size]
    enc = tok.encode(document, add_special_tokens=False)
    open_char = left_size + 1
    close_char = open_char + len(marker) - 1
    assert len(enc.ids) == length and offset(enc, open_char) == target
    assert document.count("<record>") == document.count("</record>") == 1
    meta = dict(document_tokens=len(enc.ids), record_token_start=target,
                record_token_end_exclusive=offset(enc, close_char) + 1,
                label_token_start=offset(enc, document.index(present["label"])),
                code_token_start=offset(enc, document.index(present["code"])),
                record_character_start=open_char, record_character_end_exclusive=close_char + 1,
                left_digits=left_size, right_digits=right_size,
                document_sha256=sha(document))
    return document, meta


def main():
    import tempfile
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="Directory for the generated manifests and audit")
    ap.add_argument("--save-documents", action="store_true", help="Also write the 30 materialized documents")
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[2]
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    cfg = load(root / "results/nvidia_128k_matched_recall_recognition/configuration.json")
    assert cfg["model"] == MODEL
    words, sources = vocabulary(root)
    controls, rejected = candidates(words)
    tokens = [norm(r[k]) for r in controls for k in ("label", "code")]
    assert len(set(tokens)) == 24
    collision = re.compile("|".join(map(re.escape, tokens)))
    seen_hashes = set()
    archive_rows = []
    for path, doc, expected_sha in archives(root):
        digest = sha(doc)
        assert digest == expected_sha, path
        if digest not in seen_hashes:
            assert not collision.search(doc.casefold()) and not collision.search(norm(doc)), path
            assert not collision.search(norm(re.sub(r"</?word>", "", doc))), path
            seen_hashes.add(digest)
        archive_rows.append(dict(source=path, sha256=digest, collision_hits=0))
    assert len(archive_rows) == 675 and len(seen_hashes) == 165

    docs, calls = [], []
    with tempfile.TemporaryDirectory() as temp:
        tok, template = load_tokenizer(root, cfg, Path(temp))
        streams = {s: tuple(digit_stream(s, side, max(LENGTHS)) for side in ("left", "right")) for s in SEEDS}
        decoding = cfg["recognition_decoding"]
        assert len(tok.encode("NOT FOUND", add_special_tokens=False).ids) < decoding["max_tokens"]
        for length, position, seed in itertools.product(LENGTHS, POSITIONS, SEEDS):
            present, absent = controls[2*(seed-1):2*seed]
            target = length * position // 100
            doc, metadata = build(tok, length, target, *streams[seed], present)
            assert collision.findall(norm(doc)) == [norm(present["label"]), norm(present["code"])]
            docid = f"rc-{length}-p{position}-s{seed}"
            docs.append(dict(document_id=docid, status="proposed", position_percent=position,
                             target_token_offset=target, filler_seed=seed, **metadata,
                             present_label=present["label"], present_code=present["code"],
                             absent_label=absent["label"], withheld_code=absent["code"]))
            if args.save_documents:
                folder = out / "documents"
                folder.mkdir(exist_ok=True)
                (folder / f"{docid}.txt").write_bytes(doc.encode())
            for role, control in (("present", present), ("absent", absent)):
                label = control["label"]
                messages = [{"role": "system", "content": SYSTEM},
                            {"role": "user", "content": USER.format(document=doc, label=label)}]
                assert not collision.search(norm(SYSTEM))
                assert collision.findall(norm(messages[1]["content"].replace(doc, "", 1))) == [norm(label)]
                payload = {**decoding, "model": MODEL, "messages": messages}
                rendered = template.render(messages=messages, add_generation_prompt=True,
                                           enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
                enc = tok.encode(rendered, add_special_tokens=False)
                prompt_start = rendered.index(doc) + metadata["record_character_start"]
                answer = present["code"] if role == "present" else "NOT FOUND"
                assert len(tok.encode(answer, add_special_tokens=False).ids) < decoding["max_tokens"]
                calls.append(dict(call_id=f"{docid}-{role}", document_id=docid, status="proposed",
                                  model=MODEL, document_tokens=length, position_percent=position,
                                  filler_seed=seed, control=role, query_label=label, expected=answer,
                                  document_sha256=metadata["document_sha256"],
                                  document_record_token_start=target,
                                  prompt_record_token_start=offset(enc, prompt_start),
                                  prompt_tokens=len(enc.ids), output_reserve=decoding["max_tokens"],
                                  payload_sha256=sha(json.dumps(payload, sort_keys=True)),
                                  rendered_sha256=sha(rendered)))
        for doc, (positive, negative) in zip(docs, zip(calls[::2], calls[1::2]), strict=True):
            assert positive["prompt_tokens"] == negative["prompt_tokens"], doc["document_id"]
        assert len({r["prompt_tokens"] - r["document_tokens"] for r in calls}) == 1
    assert len(docs) == len({r["document_sha256"] for r in docs}) == 30
    assert len(calls) == len({r["payload_sha256"] for r in calls}) == 60
    random.Random(ORDER_SEED).shuffle(calls)
    for order, call in enumerate(calls, start=1):
        call["proposed_order"] = order
    jsonout(out / "offline_audit.json", dict(
        status="OFFLINE PASS / PROPOSED", candidate_seed=CANDIDATE_SEED, order_seed=ORDER_SEED,
        model=MODEL, tokenizer=cfg["tokenizer"], decoding=decoding, source_commit=PIN,
        normalized_vocabulary_count=len({norm(w) for w in words}), vocabulary_sources=sources,
        candidate_rows=len(controls), rejected_draws=rejected, accepted_strings=len(tokens),
        archived_document_references=len(archive_rows), unique_archived_documents=len(seen_hashes),
        archived_collisions=0, proposed_documents=len(docs), proposed_calls=len(calls),
        planned_prompt_tokens=sum(r["prompt_tokens"] for r in calls),
        maximum_prompt_plus_output=max(r["prompt_tokens"] + r["output_reserve"] for r in calls),
        model_calls_run=0))
    csvout(out / "candidates.csv", controls)
    csvout(out / "archived_documents_audit.csv", archive_rows)
    csvout(out / "document_manifest.csv", docs)
    csvout(out / "proposed_trials.csv", calls)


if __name__ == "__main__":
    main()
