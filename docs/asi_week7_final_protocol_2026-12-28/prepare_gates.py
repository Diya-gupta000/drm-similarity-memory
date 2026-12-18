#!/usr/bin/env python3
"""Build the four invented-only gate requests and receipts offline."""
import argparse
import json
from pathlib import Path
import re
from types import SimpleNamespace
import sys

from analyze import RELEASE, items, read_csv

from build_offline import HISTORY, digest, render_request, token_at, tokenizer

sys.path.insert(0, str(HISTORY))
from stress import new_document

WORDS = ("brenvix caldoru darveth elvornik felnorim gadrivel helsovan jarnupek "
         "kelmorat lindoveq morvashi nespurik orvandis pelnukor quarveth").split()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=False)
    config = json.loads((RELEASE / "frozen_configuration.json").read_text())
    assert not set(WORDS) & {word.casefold() for row in read_csv("frozen_12_list_manifest.csv")
                             for word in items(row) + [row["critical_lure"], row["approved_unrelated_foil"]]}
    tok, template = tokenizer(out / "_tokenizer", config)

    def encode(text):
        return tok.encode(text, add_special_tokens=False)

    pilot = SimpleNamespace(n_tokens=lambda _, text: len(encode(text).ids))
    baseline = [2250 * i for i in range(1, 16)]
    seed = 947
    initial, _ = new_document(tok, pilot, WORDS, "numeric", seed, 36000, baseline)
    offsets = encode(initial).offsets
    observed = [token_at(offsets, m.start(1)) for m in re.finditer(r"<word>(.*?)</word>", initial)]
    roster = []
    for length in config["document_lengths"]:
        targets = [token * length // 36000 for token in observed]
        anchors = [target - word + tag for target, word, tag in zip(targets, observed, baseline)]
        document, _ = new_document(tok, pilot, WORDS, "numeric", seed, length, anchors)
        tags = list(re.finditer(r"<word>(.*?)</word>", document))
        assert [tag[1] for tag in tags] == WORDS
        offsets = encode(document).offsets
        assert len(offsets) == length
        assert [token_at(offsets, tag.start(1)) for tag in tags] == targets
        (out / f"gate-{length}.txt").write_text(document)
        for kind, probe in (("recall", ""), ("studied_word", WORDS[7])):
            expected = "YES" if probe else ", ".join(WORDS)
            payload, rendered = render_request(config, template, document, kind, probe)
            wire = json.dumps(payload, sort_keys=True)
            prompt_tokens = len(encode(rendered).ids)
            answer_tokens = max(len(encode(rendered + expected + "<|im_end|>").ids) - prompt_tokens,
                                len(encode(expected + "<|im_end|>").ids))
            assert 0 < answer_tokens < payload["max_tokens"]
            call_id = f"gate-{length}-{kind}"
            (out / f"{call_id}.json").write_text(wire)
            roster.append(dict(call_id=call_id, synthetic=True, length=length, seed=seed,
                               document_sha256=digest(document), rendered_prompt_sha256=digest(rendered),
                               payload_sha256=digest(wire), expected=expected, prompt_tokens=prompt_tokens,
                               expected_output_tokens=answer_tokens, max_output_tokens=payload["max_tokens"]))
    (out / "gate_roster.json").write_text(json.dumps(roster, indent=2) + "\n")
    print(f"Prepared {len(roster)} invented-only gate requests offline.")


if __name__ == "__main__":
    main()
