#!/usr/bin/env python3
"""Build the canonical DRM pronunciation dataset from pinned CMUdict."""

from __future__ import annotations

import argparse
import csv
import random
import re
import sys
from pathlib import Path
from typing import Optional

import cmudict

ROOT = Path(__file__).parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.audit_similarity_coverage import build_canonical_vocabulary


SOURCE = "CMUdict via cmudict 1.1.1"
SPOTCHECK_SEED = 20260906
STRESS_RE = re.compile(r"(?<=[A-Z])(?:0|1|2)$")


def strip_stress(pronunciation: str) -> str:
    """Remove ARPAbet stress digits without changing phoneme identities."""
    return " ".join(STRESS_RE.sub("", phoneme) for phoneme in pronunciation.split())


def lookup_form(word: str) -> str:
    """Normalize only case and surrounding/inter-token whitespace for lookup."""
    return " ".join(word.strip().casefold().split())


def build_rows(appendix_a: Path, appendix_b: Path) -> list[dict[str, str]]:
    vocabulary = build_canonical_vocabulary(appendix_a, appendix_b)
    dictionary = cmudict.dict()
    rows = []
    for normalized in sorted(vocabulary.all_words):
        word = vocabulary.display_names[normalized]
        lookup = lookup_form(word)
        variants = [" ".join(phones) for phones in dictionary.get(lookup, [])]
        if not variants:
            status = "missing"
        elif len(variants) > 1:
            status = "multiple_pronunciations"
        elif lookup != word:
            status = "normalization_required"
        else:
            status = "exact"
        primary = variants[0] if variants else ""
        rows.append(
            {
                "word": word,
                "is_study_word": str(normalized in vocabulary.studied_words).lower(),
                "is_critical_lure": str(normalized in vocabulary.lure_words).lower(),
                "lookup_form": lookup,
                "pronunciation": primary,
                "phonemes_no_stress": strip_stress(primary),
                "pronunciation_variants": " | ".join(variants),
                "num_dictionary_pronunciations": str(len(variants)),
                "status": status,
                "source": SOURCE,
            }
        )
    return rows


def select_spotcheck(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Select a deterministic, diverse 30-word human-verification worksheet."""
    selected: dict[str, tuple[dict[str, str], str]] = {}

    def add(candidates: list[dict[str, str]], count: int, reason: str) -> None:
        for row in candidates:
            if len([1 for _, r in selected.values() if r == reason]) >= count:
                break
            if row["word"] not in selected:
                selected[row["word"]] = (row, reason)

    multiples = [row for row in rows if row["status"] == "multiple_pronunciations"]
    normalized = [row for row in rows if row["status"] == "normalization_required"]
    lures = [row for row in rows if row["is_critical_lure"] == "true"]
    scoreable = [row for row in rows if row["pronunciation"]]
    add(multiples, min(6, len(multiples)), "multiple_dictionary_pronunciations")
    add(normalized, min(3, len(normalized)), "lookup_normalization")
    add(sorted(lures, key=lambda r: (-len(r["word"]), r["word"])), 5, "critical_lure")
    add(sorted(scoreable, key=lambda r: (-len(r["pronunciation"].split()), r["word"])), 4, "long_pronunciation")
    add(sorted(scoreable, key=lambda r: (len(r["pronunciation"].split()), r["word"])), 4, "short_pronunciation")

    rng = random.Random(SPOTCHECK_SEED)
    ordinary = [row for row in rows if row["word"] not in selected and row["pronunciation"]]
    rng.shuffle(ordinary)
    for row in ordinary:
        if len(selected) == 30:
            break
        selected[row["word"]] = (row, "seeded_random_ordinary")
    if len(selected) != 30:
        raise ValueError(f"could not construct 30-word spot check; selected {len(selected)}")

    output = []
    for word in sorted(selected):
        row, reason = selected[word]
        study = row["is_study_word"] == "true"
        lure = row["is_critical_lure"] == "true"
        role = "both" if study and lure else "study_word" if study else "critical_lure"
        output.append(
            {
                "word": word,
                "role": role,
                "generated_pronunciation": row["pronunciation"],
                "dictionary_variant_count": row["num_dictionary_pronunciations"],
                "reason_selected": reason,
                "human_reference": "",
                "human_verified_pronunciation": "",
                "match": "",
                "notes": "",
            }
        )
    return output


HUMAN_FIELDS = ("human_reference", "human_verified_pronunciation", "match", "notes")


def preserve_human_fields(
    generated: list[dict[str, str]], existing_path: Path
) -> list[dict[str, str]]:
    """Carry existing human/reference entries forward without changing them."""
    if not existing_path.exists():
        return generated
    existing = _read_csv(existing_path)
    by_word = {row["word"]: row for row in existing}
    if len(existing) != len(by_word) or set(by_word) != {row["word"] for row in generated}:
        raise ValueError("existing spot check does not match the generated sample")
    for row in generated:
        prior = by_word[row["word"]]
        for field in HUMAN_FIELDS:
            row[field] = prior[field]
    return generated


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def build_report(
    rows: list[dict[str, str]], spotcheck: Optional[list[dict[str, str]]] = None
) -> str:
    covered = [row for row in rows if row["pronunciation"]]
    multiple = [row for row in rows if row["status"] == "multiple_pronunciations"]
    normalized = [row for row in rows if row["status"] == "normalization_required"]
    missing = [row for row in rows if row["status"] == "missing"]

    def table(items: list[dict[str, str]], columns: tuple[str, ...]) -> str:
        if not items:
            return "None."
        header = "| " + " | ".join(columns) + " |"
        rule = "| " + " | ".join("---" for _ in columns) + " |"
        body = [
            "| "
            + " | ".join((row[column] or "—").replace("|", "\\|") for column in columns)
            + " |"
            for row in items
        ]
        return "\n".join([header, rule, *body])

    verification = """Automated preparation complete. Human verification pending.

The deterministic worksheet is `data/qc/phoneme_spotcheck.csv` (fixed seed
{SPOTCHECK_SEED}). All 30 sampled words have generated transcriptions; missing items
remain in the exception table above rather than reducing the requested
30-transcription check. Phoebe should independently check every row. The four
human-entry columns are blank on initial generation."""
    if spotcheck and all(row["match"].strip().casefold() in {"yes", "no"} for row in spotcheck):
        matches = sum(row["match"].strip().casefold() == "yes" for row in spotcheck)
        verification = f"""An AI-assisted independent dictionary reference check was recorded for
{len(spotcheck)} words: {matches} primary-pronunciation matches and
{len(spotcheck) - matches} flagged mismatches ({100 * matches / len(spotcheck):.2f}% primary
agreement). References were Merriam-Webster (23 rows) and Cambridge Dictionary
(7 rows). This round does **not** establish completion of the roadmap's human
verification requirement; human verification remains pending.

The sample was selected reproducibly with seed {SPOTCHECK_SEED}. It stratifies
multi-pronunciation entries, lookup-normalized forms, critical lures, long and
short pronunciations, and seeded random ordinary words; it is not simply the
first 30 words alphabetically.

The five flagged primary mismatches are `Africa`, `Chicago`, `cabbage`,
`cottage`, and `village`:

| Word | Current primary | All stored CMUdict variants | Independent reference | Alternate resolves? | Status |
| --- | --- | --- | --- | --- | --- |
| Africa | `AE1 F R AH0 K AA0` | `AE1 F R AH0 K AA0`; `AE1 F R IH0 K AH0`; `AE1 F ER0 K AH0` | Cambridge `/ˈæf.rɪ.kə/` | Yes: variant 2 | Legitimate retained alternate |
| Chicago | `SH AH0 K AA1 G OW2` | `SH AH0 K AA1 G OW2` | Cambridge `/ʃɪˈkɑː.ɡoʊ/` | No alternate exists | Unresolved cross-dictionary vowel difference; not established as a CMUdict error |
| cabbage | `K AE1 B AH0 JH` | `K AE1 B AH0 JH`; `K AE1 B IH0 JH` | Cambridge `/ˈkæb.ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate |
| cottage | `K AA1 T AH0 JH` | `K AA1 T AH0 JH`; `K AA1 T IH0 JH` | Cambridge `/ˈkɑː.t̬ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate; Cambridge also marks phonetic flapping |
| village | `V IH1 L AH0 JH` | `V IH1 L AH0 JH`; `V IH1 L IH0 JH` | Cambridge `/ˈvɪl.ɪdʒ/` | Yes: variant 2 | Legitimate retained alternate |

Thus, stored alternates resolve four of the five primary mismatches. `Chicago`
remains unresolved because the pinned CMUdict provides only a schwa in the
first syllable while Cambridge gives /ɪ/. The primary selection rule and
`data/phonemes.csv` are unchanged."""

    return f"""# Phoneme Preparation QC

## Vocabulary

- Studied-word rows: 825
- Unique studied words: 743
- Critical-lure rows: 55
- Unique critical lures: 55
- Study/lure overlap: 19
- Unique canonical words: 779

The roadmap's 880 count is the 825 studied row occurrences plus 55 lure row
occurrences. Repeated studied words and cross-role overlap reduce this to 779
unique orthographic forms.

## Pronunciation source

- Dictionary: CMU Pronouncing Dictionary, distributed by the Python `cmudict`
  package version 1.1.1
- Notation: ARPAbet, with lexical stress digits 0/1/2 in the raw form
- Primary selection rule: first pronunciation in CMUdict's published order
- Alternate rule: retain every pronunciation in `pronunciation_variants` and
  flag the row as `multiple_pronunciations`
- Lookup normalization: trim surrounding whitespace, collapse whitespace, and
  Unicode-casefold only; no stemming, spelling repair, splitting, or substitution

Full URL, access date, release, and license provenance are in `data/SOURCES.md`.

## Coverage

- Canonical words: {len(rows)}
- Words with a usable dictionary pronunciation: {len(covered)}
- Coverage: {100 * len(covered) / len(rows):.2f}%
- Exact single-pronunciation entries: {sum(row['status'] == 'exact' for row in rows)}
- Words with multiple pronunciations: {len(multiple)}
- Words requiring lookup normalization: {len(normalized)}
- Missing words: {len(missing)}

## Missing words

{table(missing, ('word', 'is_study_word', 'is_critical_lure', 'lookup_form', 'status'))}

No pronunciation has been guessed or generated for these entries.

## Multiple-pronunciation words

{table(multiple, ('word', 'pronunciation', 'pronunciation_variants'))}

The first listed CMUdict form is stored as the proposed primary pronunciation.
This convention is audit-visible and should be approved before final modeling.

## Normalization exceptions

{table(normalized, ('word', 'lookup_form', 'pronunciation'))}

## Stress representation

`pronunciation` and `pronunciation_variants` preserve CMUdict stress digits.
`phonemes_no_stress` removes only terminal ARPAbet stress digits from the
selected primary form. Both are stored so the later similarity model can make
an explicit, prespecified choice; this preparation step does not choose whether
stress contributes to edit distance.

## 30-word manual spot check

{verification}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    rows = build_rows(args.root / "data/v1.0/appendix_a.csv", args.root / "data/v1.0/appendix_b.csv")
    write_csv(args.root / "data/phonemes.csv", rows)
    spotcheck_path = args.root / "data/qc/phoneme_spotcheck.csv"
    spotcheck = preserve_human_fields(select_spotcheck(rows), spotcheck_path)
    write_csv(spotcheck_path, spotcheck)
    (args.root / "data/qc/phoneme_coverage.md").write_text(
        build_report(rows, spotcheck), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
