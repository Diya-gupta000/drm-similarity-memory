"""Offline tokenizer and stimulus replay, using a detached source archive."""
import importlib.util
import json
import random
import sys
from pathlib import Path

from jinja2.sandbox import ImmutableSandboxedEnvironment
from tokenizers import Tokenizer

from recount import RESULTS, digest, load

source = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source))
from tools import run_nvidia_filler_pilot as pilot
from tools.run_nvidia_length_sweep import material_check

long_root = (RESULTS / "nvidia_128k_matched_recall_recognition").resolve()
spec = importlib.util.spec_from_file_location("frozen_runner", long_root / "run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
runner.references(source)
tok, template = pilot.load_tokenizer()
light = RESULTS / "nvidia_tagged_recognition"
nano = RESULTS / "nvidia_nano_omni_recognition"
checks = load(light / "document_checks.json")
for model, folder in (("lightning", light), ("nano", nano)):
    rows = load(folder / "manifest.json")["calls"]
    seen, materials = set(), set()
    if model == "nano":
        tok_dir = folder / "tokenizer"
        for name, expected in load(tok_dir / "source.json")["files"].items():
            assert digest((tok_dir / name).read_bytes()) == expected
        settings = load(tok_dir / "tokenizer_config.json")
        t = Tokenizer.from_file(str(tok_dir / "tokenizer.json"))
        j = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True).from_string(
            (tok_dir / "chat_template.jinja").read_text())
    else:
        t, j, settings = tok, template, {"bos_token": "<s>", "eos_token": "<|im_end|>"}
    for row in rows:
        length = row["document_tokens"]
        path = row["material"]
        if path not in materials:
            raw = (source / path).read_bytes()
            assert digest(raw) == checks[path]["file_sha256"]
            m = json.loads(raw)
            base = load(pilot.OUT / "materials" / (row["list"].lower() + "-constant-1.json"))
            condition = dict(lowercase_a="constant", random_digits="numeric", at_sign="at")[row["filler"]]
            material_check(m, base, tok, template, length, condition)
            rng = random.Random(row["filler_seed"])
            gaps = [
                "".join(rng.choice("0123456789") for _ in range(72000))[:size]
                if condition == "numeric" else ("@" if condition == "at" else "a") * size
                for size in m["gap_character_lengths"]
            ]
            replay = " ".join(p for i, gap in enumerate(gaps)
                              for p in ([gap, f'<word>{m["items"][i]}</word>'] if i < 15 else [gap]))
            assert replay == m["document"], path
            doc_count = len(t.encode(replay, add_special_tokens=False).ids)
            assert doc_count == (row["nano_document_tokens"] if model == "nano" else length)
            materials.add(path)
        h = row["payload_sha256"]
        if h not in seen:
            payload = load((folder if model == "nano" else folder / "full") / "payloads" / (h + ".json"))
            rendered = j.render(messages=payload["messages"], add_generation_prompt=True,
                                enable_thinking=False, bos_token=settings["bos_token"], eos_token=settings["eos_token"])
            count = len(t.encode(rendered, add_special_tokens=False).ids)
            assert count == row["prompt_tokens"]
            seen.add(h)
    print(f"{model}: PASS {len(materials)} material replays, {len(seen)} rendered payload recounts", flush=True)

for length in (128000, 256000, 384000, 512000, 768000):
    runner.OUT = long_root if length == 128000 else long_root.parent / "nvidia_extended_context_2026_11" / str(length)
    runner.LENGTH = length
    # The archived validator can update a pending preflight; only pass completed stages.
    assert load(runner.OUT / "preflight.json")["status"] in ("analysis_complete", "smoke_passed")
    _, calls, docs, _ = runner.verified_inputs(source, pilot)
    print(f"{length}: PASS {len(docs)} byte replays, {len(calls)} payloads "
          f"({len({r['payload_sha256'] for r in calls})} distinct)", flush=True)
