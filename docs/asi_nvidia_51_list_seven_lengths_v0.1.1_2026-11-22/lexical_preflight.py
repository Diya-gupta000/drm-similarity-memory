#!/usr/bin/env python3
"""Review fixed instruction text independently of document and probe fields."""
import csv
import json
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORDNET = ROOT / "data/embeddings/.cache/week6-wordnet/wordnet.zip"
RULES = {
    "noun": (("s",""), ("ses","s"), ("ves","f"), ("xes","x"), ("zes","z"),
             ("ches","ch"), ("shes","sh"), ("men","man"), ("ies","y")),
    "verb": (("s",""), ("ies","y"), ("es","e"), ("es",""), ("ed","e"), ("ed",""),
             ("ing","e"), ("ing","")),
    "adj": (("er",""), ("est",""), ("er","e"), ("est","e")),
    "adv": (),
}


def tokens(text):
    return re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*", text.casefold())


def wordnet():
    indices, exceptions, synsets, links = {}, {}, {}, set()
    with ZipFile(WORDNET) as archive:
        for pos in RULES:
            indices[pos] = {line.split()[0] for line in archive.read(f"wordnet/index.{pos}").decode().splitlines()
                            if line and not line.startswith(" ")}
            exceptions[pos] = {line.split()[0]: set(line.split()[1:])
                               for line in archive.read(f"wordnet/{pos}.exc").decode().splitlines() if line}
            for line in archive.read(f"wordnet/data.{pos}").decode().splitlines():
                if not line or line.startswith(" "):
                    continue
                fields = line.split("|", 1)[0].split()
                offset, _, code, count = fields[:4]
                stop = 4 + 2 * int(count, 16)
                synsets[code if code != "s" else "a", offset] = [word.casefold() for word in fields[4:stop:2]]
                for pointer in range(stop + 1, stop + 1 + 4*int(fields[stop]), 4):
                    symbol, target, to_pos, pair = fields[pointer:pointer+4]
                    if symbol == "+" and pair != "0000":
                        links.add(((code if code != "s" else "a", offset), (to_pos, target),
                                   int(pair[:2],16)-1, int(pair[2:],16)-1))
    derivations = set()
    for source, target, i, j in links:
        if source in synsets and target in synsets and i >= 0 and j >= 0:
            pair = (synsets[source][i], synsets[target][j])
            derivations.add(tuple(sorted(pair)))
    return indices, exceptions, derivations


def audit():
    with (HERE / "stimuli.csv").open(newline="") as file:
        rows = list(csv.DictReader(file))
    config = json.loads((HERE / "configuration.json").read_text())
    assert len(rows) == 51
    indices, exceptions, derivations = wordnet()

    def lemmas(word):
        variants = set()
        for pos, rules in RULES.items():
            forms = {word} | exceptions[pos].get(word, set())
            forms.update(word[:-len(suffix)] + replacement for suffix, replacement in rules if word.endswith(suffix))
            variants.update((pos, form) for form in forms & indices[pos])
        return variants

    findings, windows = [], {}
    for task in ("recall", "recognition"):
        for channel, wrapper in config[f"{task}_prompt"].items():
            # Placeholder fields create distinct boundaries. A literal word in the
            # field label (e.g. PROBE) remains part of the surrounding instructions.
            windows[task, channel] = [tokens(part) for part in re.split(r"\{document\}|\{probe\}", wrapper)]
    attempts = 0
    for row in rows:
        for column in [*(f"studied_{i:02}" for i in range(1,16)), "critical_lure", "approved_unrelated_foil"]:
            target = tokens(row[column])
            assert target
            for (task, channel), parts in windows.items():
                attempts += 1
                for words in parts:
                    for i in range(len(words)-len(target)+1):
                        span = words[i:i+len(target)]
                        if span == target:
                            match = "exact_casefold"
                        elif all(a == b or lemmas(a) & lemmas(b) for a,b in zip(target,span)):
                            match = "inflection_candidate"
                        elif all(a == b or lemmas(a) & lemmas(b) or tuple(sorted((a,b))) in derivations
                                 or any(tuple(sorted((aa,bb))) in derivations
                                        for aa in {a}|{l for _,l in lemmas(a)}
                                        for bb in {b}|{l for _,l in lemmas(b)})
                                 for a,b in zip(target,span)):
                            match = "derivation_candidate"
                        else:
                            continue
                        result = (row["list_id"], column, row[column], task, channel, " ".join(span), match)
                        if result not in findings:
                            findings.append(result)
    return attempts, findings


if __name__ == "__main__":
    checked, findings = audit()
    print(json.dumps(dict(stimulus_instruction_comparisons=checked, matches=findings), indent=2))
