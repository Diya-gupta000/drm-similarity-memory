#!/usr/bin/env python3
"""Write the fixed 10-probe nearest-neighbor QC log for Space 5."""

from __future__ import annotations

import argparse
import random
from pathlib import Path

from similarity import PhonologicalSpace
from similarity.phonological import phoneme_edit_distance


PROBE_SEED = 20260907
PROBE_COUNT = 10


def select_probes(space: PhonologicalSpace) -> tuple[str, ...]:
    """Sample probes without replacement from the full scoreable vocabulary."""
    vocabulary = space.scoreable_words()
    return tuple(random.Random(PROBE_SEED).sample(vocabulary, PROBE_COUNT))


def render_report(space: PhonologicalSpace) -> str:
    lines = [
        "# Space 5 phonological nearest-neighbor QC",
        "",
        "This deterministic check uses the complete scoreable vocabulary in",
        "`data/phonemes.csv`. Exactly 10 probes are sampled without replacement from",
        "the case-folded alphabetical vocabulary using Python's local pseudorandom",
        f"generator with fixed seed `{PROBE_SEED}`. All sampled probes are retained",
        "regardless of their neighbor results; no probe is manually replaced or",
        "excluded. For each probe, the three highest-scoring other words are shown.",
        "Similarity ties are ordered by case-folded spelling.",
        "",
        "Similarity is `1 - d/max(n, m)`, where `d` is unit-cost Levenshtein",
        "distance over stress-stripped primary ARPAbet phoneme tokens and `n` and",
        "`m` are sequence lengths.",
        "",
        "| Probe | Probe phonemes | Three nearest neighbors: word, phonemes, similarity | QC interpretation |",
        "| --- | --- | --- | --- |",
    ]
    for probe in select_probes(space):
        phones = " ".join(space.phonemes(probe))
        nearest = space.nearest_neighbors(probe, limit=3)
        neighbors = "; ".join(
            f"{word} (`{' '.join(space.phonemes(word))}`, {score:.3f})"
            for word, score in nearest
        )
        distances = [
            phoneme_edit_distance(space.phonemes(probe), space.phonemes(word))
            for word, _ in nearest
        ]
        interpretation = (
            "Top-three phoneme edit distances: "
            + ", ".join(str(distance) for distance in distances)
            + "."
        )
        lines.append(f"| {probe} | `{phones}` | {neighbors} | {interpretation} |")
    lines.extend([
        "",
        "The table is the complete seeded sample; results are not filtered against a",
        "pass threshold. It supports inspection for rhymes, near-rhymes,",
        "near-homophones, and small phoneme-edit neighborhoods without requiring",
        "semantic relationships. This is a face-validity QC of the implemented",
        "geometry, not an outcome-based tuning or selection step.",
        "",
        "Regenerate from the repository root with:",
        "",
        "```bash",
        ".venv/bin/python -m tools.qc_phonological_space",
        "```",
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/qc/phonological_neighbors.md"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_report(PhonologicalSpace()), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
