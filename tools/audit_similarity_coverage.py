#!/usr/bin/env python3
"""Audit canonical DRM vocabulary coverage in available similarity spaces."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from similarity import BareTransformerSpace


EXPECTED_STUDIED_ROWS = 825
EXPECTED_LURES = 55
EXPECTED_UNIQUE_WORDS = 779


class CoverageAuditError(ValueError):
    """Raised when an input cannot support a reproducible coverage audit."""


@dataclass(frozen=True)
class CanonicalVocabulary:
    studied_rows: tuple[dict[str, str], ...]
    lure_rows: tuple[dict[str, str], ...]
    studied_words: frozenset[str]
    lure_words: frozenset[str]
    display_names: dict[str, str]

    @property
    def all_words(self) -> frozenset[str]:
        return self.studied_words | self.lure_words


def normalize_word(word: str) -> str:
    """Apply the repository's canonical conservative word normalization."""
    return " ".join(word.strip().casefold().split())


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def build_canonical_vocabulary(
    appendix_a: Path, appendix_b: Path
) -> CanonicalVocabulary:
    """Build the deterministic canonical vocabulary from frozen data."""
    studied_rows = _read_csv(appendix_a)
    lure_rows = _read_csv(appendix_b)
    if len(studied_rows) != EXPECTED_STUDIED_ROWS:
        raise CoverageAuditError(
            f"expected {EXPECTED_STUDIED_ROWS} studied rows; found {len(studied_rows)}"
        )
    if len(lure_rows) != EXPECTED_LURES:
        raise CoverageAuditError(
            f"expected {EXPECTED_LURES} lure rows; found {len(lure_rows)}"
        )

    studied_words = frozenset(normalize_word(row["word"]) for row in studied_rows)
    lure_words = frozenset(
        normalize_word(row["critical_item"]) for row in lure_rows
    )
    all_words = studied_words | lure_words
    if len(all_words) != EXPECTED_UNIQUE_WORDS:
        raise CoverageAuditError(
            f"expected {EXPECTED_UNIQUE_WORDS} unique words; found {len(all_words)}"
        )

    display_names: dict[str, str] = {}
    for row in studied_rows:
        display_names.setdefault(normalize_word(row["word"]), row["word"])
    for row in lure_rows:
        display_names.setdefault(
            normalize_word(row["critical_item"]), row["critical_item"]
        )
    return CanonicalVocabulary(
        studied_rows=tuple(studied_rows),
        lure_rows=tuple(lure_rows),
        studied_words=studied_words,
        lure_words=lure_words,
        display_names=display_names,
    )


def audit_bas(vocabulary: CanonicalVocabulary, cache_csv: Path) -> dict:
    """Audit cached USF study-word -> lure BAS without symmetrizing."""
    rows = _read_csv(cache_csv)
    if len(rows) != EXPECTED_STUDIED_ROWS:
        raise CoverageAuditError(f"expected 825 BAS rows; found {len(rows)}")
    expected_keys = {
        (normalize_word(row["list"]), row["position"], normalize_word(row["word"]))
        for row in vocabulary.studied_rows
    }
    observed_keys = {
        (normalize_word(row["list"]), row["position"], normalize_word(row["studied_word"]))
        for row in rows
    }
    if observed_keys != expected_keys or len(observed_keys) != len(rows):
        raise CoverageAuditError("BAS cache rows differ from frozen Appendix A")
    allowed = {"exact_pair", "implicit_zero", "unavailable_cue"}
    if {row["status"] for row in rows} - allowed:
        raise CoverageAuditError("BAS cache contains an unexpected status")
    missing = []
    pairs = []
    for row in rows:
        pair = (normalize_word(row["studied_word"]), normalize_word(row["critical_lure"]))
        if row["status"] == "unavailable_cue":
            missing.append(
                {
                    "list": row["list"],
                    "position": row["position"],
                    "source_token": row["studied_word"],
                    "pair_missing_reason": "studied word is not a normed USF cue",
                }
            )
        else:
            value = float(row["similarity"])
            if not 0 <= value <= 1:
                raise CoverageAuditError("BAS score outside [0,1]")
            pairs.append(pair)
    missing_words = frozenset(normalize_word(row["source_token"]) for row in missing)
    covered_studied_words = {
        normalize_word(row["studied_word"])
        for row in rows
        if row["status"] != "unavailable_cue"
    }
    lure_words = {normalize_word(row["critical_lure"]) for row in rows}
    if lure_words != set(vocabulary.lure_words):
        raise CoverageAuditError("BAS critical lures differ from frozen Appendix B")
    return {
        "required_pairs": len(rows),
        "covered_pairs": len(pairs),
        "missing_pairs": missing,
        "missing_words": missing_words,
        "required_words": len(vocabulary.all_words),
        "covered_words": len(covered_studied_words | lure_words),
        "required_studied_words": len(vocabulary.studied_words),
        "covered_studied_words": len(covered_studied_words),
        "word_missing_reason": "not a normed USF cue",
        "directed_pairs": frozenset(pairs),
    }


def audit_vector_space(
    vocabulary: CanonicalVocabulary,
    coverage_csv: Path,
    metadata_json: Path,
    resource_name_key: str,
) -> dict:
    """Audit committed vector-space coverage rows against frozen vocabulary."""
    rows = _read_csv(coverage_csv)
    metadata = json.loads(metadata_json.read_text(encoding="utf-8"))
    if len(rows) != EXPECTED_STUDIED_ROWS + EXPECTED_LURES:
        raise CoverageAuditError(f"expected 880 vector-space rows; found {len(rows)}")

    missing_rows = [row for row in rows if row["match_type"] == "oov"]
    unexpected = sorted(
        {row["match_type"] for row in rows} - {"exact", "normalized", "oov"}
    )
    if unexpected:
        raise CoverageAuditError(f"unexpected vector-space match types: {unexpected}")

    statuses: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        statuses[normalize_word(row["source_token"])].add(row["match_type"])
    if set(statuses) != set(vocabulary.all_words):
        raise CoverageAuditError("vector-space coverage vocabulary differs from frozen data")
    missing_words = frozenset(
        word for word, word_statuses in statuses.items() if word_statuses == {"oov"}
    )

    lure_status = {
        normalize_word(row["list"]): row["match_type"]
        for row in rows
        if row["row_type"] == "critical_lure"
    }
    missing_pair_rows = []
    for row in rows:
        if row["row_type"] != "studied_word":
            continue
        study_missing = row["match_type"] == "oov"
        lure_missing = lure_status[normalize_word(row["list"])] == "oov"
        if study_missing or lure_missing:
            reasons = []
            if study_missing:
                reasons.append("studied word is OOV")
            if lure_missing:
                reasons.append("critical lure is OOV")
            missing_pair_rows.append({**row, "pair_missing_reason": "; ".join(reasons)})
    covered_words = len(vocabulary.all_words) - len(missing_words)
    covered_pairs = EXPECTED_STUDIED_ROWS - len(missing_pair_rows)
    expected_metadata = metadata["coverage"]
    metadata_rows = expected_metadata.get("row_total", expected_metadata.get("rows"))
    metadata_oov = expected_metadata.get("row_oov", expected_metadata.get("oov"))
    if metadata_rows != len(rows) or metadata_oov != len(missing_rows):
        raise CoverageAuditError("vector-space metadata disagrees with coverage rows")
    if "unique_token_total" in expected_metadata and (
        expected_metadata["unique_token_total"] != len(vocabulary.all_words)
        or expected_metadata["unique_token_oov"] != len(missing_words)
    ):
        raise CoverageAuditError("vector-space unique metadata disagrees with rows")
    return {
        "resource": metadata[resource_name_key],
        "normalization_policy": metadata.get("normalization_policy")
        or metadata["normalization"],
        "required_words": len(vocabulary.all_words),
        "covered_words": covered_words,
        "missing_words": missing_words,
        "word_missing_reason": "out of vocabulary under the documented lookup policy",
        "required_rows": len(rows),
        "covered_rows": len(rows) - len(missing_rows),
        "missing_rows": missing_rows,
        "required_pairs": EXPECTED_STUDIED_ROWS,
        "covered_pairs": covered_pairs,
        "missing_pair_rows": missing_pair_rows,
    }


def audit_transformer_space(
    vocabulary: CanonicalVocabulary,
    cache_path: Path,
    metadata_path: Path,
    appendix_a: Path,
    appendix_b: Path,
) -> dict:
    """Reuse Space 4's verified two-variant coverage implementation."""
    space = BareTransformerSpace(cache_path, metadata_path=metadata_path)
    report = space.coverage_report(appendix_a, appendix_b)
    if set(space.vocabulary) != set(vocabulary.all_words):
        raise CoverageAuditError("transformer cache vocabulary differs from frozen data")
    if (
        report.bare.total_vocabulary_words != len(vocabulary.all_words)
        or report.carrier.total_vocabulary_words != len(vocabulary.all_words)
        or report.bare.study_rows != EXPECTED_STUDIED_ROWS
        or report.carrier.study_rows != EXPECTED_STUDIED_ROWS
        or report.bare.critical_lures != EXPECTED_LURES
        or report.carrier.critical_lures != EXPECTED_LURES
    ):
        raise CoverageAuditError("transformer coverage totals differ from frozen data")
    failures = set(report.bare.failures) | set(report.carrier.failures)
    missing_pair_rows = []
    for row in vocabulary.studied_rows:
        studied_word = normalize_word(row["word"])
        critical_lure = normalize_word(row["list"])
        if studied_word in failures or critical_lure in failures:
            missing_pair_rows.append(
                {
                    "list": row["list"],
                    "position": row["position"],
                    "source_token": row["word"],
                    "pair_missing_reason": "unavailable in at least one transformer variant",
                }
            )
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    return {
        "resource": (
            f"{metadata['model']['identifier']} at revision "
            f"{metadata['model']['revision']}"
        ),
        "bare": report.bare,
        "carrier": report.carrier,
        "required_words": len(vocabulary.all_words),
        "covered_words": len(vocabulary.all_words) - len(failures),
        "missing_words": frozenset(failures),
        "word_missing_reason": "unavailable in at least one transformer variant",
        "required_pairs": EXPECTED_STUDIED_ROWS,
        "covered_pairs": EXPECTED_STUDIED_ROWS - len(missing_pair_rows),
        "missing_pair_rows": missing_pair_rows,
    }


def audit_phonemes(vocabulary: CanonicalVocabulary, phoneme_csv: Path) -> dict:
    """Audit the prepared one-row-per-word pronunciation dataset."""
    rows = _read_csv(phoneme_csv)
    observed = {normalize_word(row["word"]): row for row in rows}
    if len(rows) != len(observed) or set(observed) != set(vocabulary.all_words):
        raise CoverageAuditError("phoneme rows differ from the canonical vocabulary")
    allowed = {"exact", "multiple_pronunciations", "normalization_required", "missing"}
    if {row["status"] for row in rows} - allowed:
        raise CoverageAuditError("phoneme data contains an unexpected status")
    missing_words = frozenset(
        word for word, row in observed.items() if row["status"] == "missing"
    )
    for word, row in observed.items():
        if word not in missing_words and not row["pronunciation"]:
            raise CoverageAuditError("scoreable phoneme row has no pronunciation")
    return {
        "resource": "CMUdict via cmudict 1.1.1",
        "required_words": len(vocabulary.all_words),
        "covered_words": len(vocabulary.all_words) - len(missing_words),
        "missing_words": missing_words,
        "word_missing_reason": "no exact CMUdict entry under the documented lookup policy",
        "multiple_words": frozenset(
            word for word, row in observed.items()
            if row["status"] == "multiple_pronunciations"
        ),
        "normalized_words": frozenset(
            word for word, row in observed.items()
            if row["status"] == "normalization_required"
        ),
    }


def role_for(word: str, vocabulary: CanonicalVocabulary) -> str:
    in_studied = word in vocabulary.studied_words
    in_lures = word in vocabulary.lure_words
    if in_studied and in_lures:
        return "both"
    return "studied_word" if in_studied else "critical_lure"


def _percent(covered: int, required: int) -> str:
    return f"{100 * covered / required:.2f}%"


def build_missing_rows(vocabulary: CanonicalVocabulary, spaces: dict[str, dict]) -> list[dict[str, str]]:
    rows = []
    for space_name, result in spaces.items():
        for word in sorted(result["missing_words"]):
            rows.append(
                {
                    "space": space_name,
                    "item_kind": "unique_word",
                    "critical_lure": "",
                    "position": "",
                    "word": vocabulary.display_names[word],
                    "role": role_for(word, vocabulary),
                    "reason": result["word_missing_reason"],
                }
            )
        pair_rows = result.get("missing_pair_rows", result.get("missing_pairs", []))
        for row in pair_rows:
            word = normalize_word(row["source_token"])
            rows.append(
                {
                    "space": space_name,
                    "item_kind": "directed_pair",
                    "critical_lure": row["list"],
                    "position": row["position"],
                    "word": row["source_token"],
                    "role": role_for(word, vocabulary),
                    "reason": row["pair_missing_reason"],
                }
            )
    keys = [
        (row["space"], row["item_kind"], row["critical_lure"], row["position"], row["word"])
        for row in rows
    ]
    if len(keys) != len(set(keys)):
        raise CoverageAuditError("duplicate missing-item rows found")
    return rows


def render_report(
    vocabulary: CanonicalVocabulary,
    bas: dict,
    lsa: dict,
    static: dict,
    transformer: dict,
    phonological: dict,
) -> str:
    missing_by_space = {
        "BAS": set(bas["missing_words"]),
        "LSA": set(lsa["missing_words"]),
        "Static embeddings": set(static["missing_words"]),
        "Transformer embeddings": set(transformer["missing_words"]),
        "Phonological": set(phonological["missing_words"]),
    }
    frequency = Counter(word for words in missing_by_space.values() for word in words)
    exactly_one = sorted(word for word, count in frequency.items() if count == 1)
    multiple = sorted(word for word, count in frequency.items() if count > 1)
    all_available = sorted(
        set.intersection(*missing_by_space.values()) if missing_by_space else set()
    )

    def names(words: list[str]) -> str:
        return ", ".join(f"`{vocabulary.display_names[word]}`" for word in words) or "None"

    def pair_lines(result: dict) -> str:
        pair_rows = result.get("missing_pair_rows", result.get("missing_pairs", []))
        return "\n".join(
        f"- `{row['list']}` Position {row['position']}: `{row['source_token']}` "
        f"({row['pair_missing_reason']})"
            for row in pair_rows
        ) or "- None"

    def vector_details(result: dict, cache_path: str) -> str:
        return f"""- Resource: `{result['resource']}` (`{cache_path}`)
- Lookup policy: {result['normalization_policy']}
- Required unique words: {result['required_words']}
- Covered unique words: {result['covered_words']}
- Missing unique words: {len(result['missing_words'])}
- Unique-word coverage: {_percent(result['covered_words'], result['required_words'])}
- Required source rows: {result['required_rows']}
- Covered source rows: {result['covered_rows']}
- Missing source rows: {len(result['missing_rows'])}
- Required lure/list pairs: {result['required_pairs']}
- Covered lure/list pairs: {result['covered_pairs']}
- Missing lure/list pairs: {len(result['missing_pair_rows'])}
- Pair coverage: {_percent(result['covered_pairs'], result['required_pairs'])}
- Missing unique words (all studied-word-only): {names(sorted(result['missing_words']))}

Missing pair occurrences:

{pair_lines(result)}"""
    return f"""# Similarity-Space Coverage Audit

This audit reports availability only. It does not calculate similarities,
alter a similarity definition, or implement a missing-value policy.

## Canonical vocabulary

- Sources: `data/v1.0/appendix_a.csv` and `data/v1.0/appendix_b.csv`
- Studied-word rows: {len(vocabulary.studied_rows)}
- Unique studied words: {len(vocabulary.studied_words)}
- Unique critical lures: {len(vocabulary.lure_words)}
- Words occurring as both studied word and lure: {len(vocabulary.studied_words & vocabulary.lure_words)}
- Total unique vocabulary: {len(vocabulary.all_words)}
- Canonical identity normalization: trim, Unicode case-fold, and collapse
  whitespace; no stemming, phrase splitting, synonym substitution, spelling
  repair, or imputation. Each resource's lookup policy is reported separately.

## BAS

The committed USF BAS cache is audited for exact **studied word -> critical
lure** pairs. Reverse lure-to-word pairs are not created or assumed.

- Required unique canonical words: {bas['required_words']}
- Words usable in at least one required role: {bas['covered_words']}
- Missing as required studied-word cues: {len(bas['missing_words'])}
- Unique studied-word cues covered: {bas['covered_studied_words']}/{bas['required_studied_words']} ({_percent(bas['covered_studied_words'], bas['required_studied_words'])})
- Critical lures covered as targets: 55/55 (100.00%)
- Required directed pairs: {bas['required_pairs']}
- Covered directed pairs: {bas['covered_pairs']}
- Missing directed pairs: {len(bas['missing_pairs'])}
- Pair coverage: {_percent(bas['covered_pairs'], bas['required_pairs'])}
- Missing unique studied-word cues: {names(sorted(bas['missing_words']))}

Missing directed pair occurrences:

{pair_lines(bas)}

A cache status of `implicit_zero` is scoreable because the studied word is a
normed USF cue that did not produce the lure; `unavailable_cue` is not treated
as zero. BAS missingness is directional and pair-specific: appearing elsewhere
in the norms does not establish the required cue -> target direction.

## LSA / documented count-based fallback

{vector_details(lsa, 'data/lsa/required_vectors.npz')}

The implemented resource is pretrained TASA LSA, not a reconstructed fallback.
No missing multiword expression was split or composed.

## Static embeddings

{vector_details(static, 'data/embeddings/required_vectors.npz')}

Multiword expressions remain OOV because the frozen lookup policy neither
splits nor composes them. No spelling or phrase repair was attempted.

## Transformer embeddings

Space 4 uses `{transformer['resource']}`. Bare-word embeddings are primary;
target-token embeddings from the single fixed neutral carrier phrase are a
prespecified robustness check. Both use final-hidden-layer target tokens only,
with arithmetic-mean pooling across multiple subtokens.

- Required unique vocabulary words: {transformer['bare'].total_vocabulary_words}
- Bare represented words: {transformer['bare'].represented_words}
- Carrier represented words: {transformer['carrier'].represented_words}
- Bare study rows: {transformer['bare'].represented_study_rows}/{transformer['bare'].study_rows}
- Carrier study rows: {transformer['carrier'].represented_study_rows}/{transformer['carrier'].study_rows}
- Bare critical lures: {transformer['bare'].represented_critical_lures}/{transformer['bare'].critical_lures}
- Carrier critical lures: {transformer['carrier'].represented_critical_lures}/{transformer['carrier'].critical_lures}
- Bare DRM pairs: {transformer['bare'].represented_drm_pairs}/{transformer['bare'].drm_pairs}
- Carrier DRM pairs: {transformer['carrier'].represented_drm_pairs}/{transformer['carrier'].drm_pairs}
- Bare tokenization failures: {len(transformer['bare'].failures)}
- Carrier tokenization failures: {len(transformer['carrier'].failures)}

## Phonological

- Resource: {phonological['resource']} (`data/phonemes.csv`)
- Required unique words: {phonological['required_words']}
- Covered unique words: {phonological['covered_words']}
- Missing unique words: {len(phonological['missing_words'])}
- Coverage: {_percent(phonological['covered_words'], phonological['required_words'])}
- Multiple-pronunciation words (all variants retained): {len(phonological['multiple_words'])}
- Lookup-normalized words: {len(phonological['normalized_words'])}
- Missing unique words: {names(sorted(phonological['missing_words']))}

This section audits transcription availability for the implemented normalized
phoneme edit-distance space; no pronunciation is guessed.

## Cross-space summary

| Space | Unit | Required | Covered | Missing | Coverage |
| --- | --- | ---: | ---: | ---: | ---: |
| BAS | directed pairs | {bas['required_pairs']} | {bas['covered_pairs']} | {len(bas['missing_pairs'])} | {_percent(bas['covered_pairs'], bas['required_pairs'])} |
| TASA LSA | unique words | {lsa['required_words']} | {lsa['covered_words']} | {len(lsa['missing_words'])} | {_percent(lsa['covered_words'], lsa['required_words'])} |
| TASA LSA | lure/list pairs | {lsa['required_pairs']} | {lsa['covered_pairs']} | {len(lsa['missing_pair_rows'])} | {_percent(lsa['covered_pairs'], lsa['required_pairs'])} |
| Static GloVe | unique words | {static['required_words']} | {static['covered_words']} | {len(static['missing_words'])} | {_percent(static['covered_words'], static['required_words'])} |
| Static GloVe | lure/list pairs | {static['required_pairs']} | {static['covered_pairs']} | {len(static['missing_pair_rows'])} | {_percent(static['covered_pairs'], static['required_pairs'])} |
| Transformer bare (primary) | unique words | {transformer['bare'].total_vocabulary_words} | {transformer['bare'].represented_words} | {len(transformer['bare'].failures)} | {_percent(transformer['bare'].represented_words, transformer['bare'].total_vocabulary_words)} |
| Transformer bare (primary) | lure/list pairs | {transformer['bare'].drm_pairs} | {transformer['bare'].represented_drm_pairs} | {transformer['bare'].drm_pairs - transformer['bare'].represented_drm_pairs} | {_percent(transformer['bare'].represented_drm_pairs, transformer['bare'].drm_pairs)} |
| Transformer carrier (robustness) | unique words | {transformer['carrier'].total_vocabulary_words} | {transformer['carrier'].represented_words} | {len(transformer['carrier'].failures)} | {_percent(transformer['carrier'].represented_words, transformer['carrier'].total_vocabulary_words)} |
| Transformer carrier (robustness) | lure/list pairs | {transformer['carrier'].drm_pairs} | {transformer['carrier'].represented_drm_pairs} | {transformer['carrier'].drm_pairs - transformer['carrier'].represented_drm_pairs} | {_percent(transformer['carrier'].represented_drm_pairs, transformer['carrier'].drm_pairs)} |
| Phonological | unique words | {phonological['required_words']} | {phonological['covered_words']} | {len(phonological['missing_words'])} | {_percent(phonological['covered_words'], phonological['required_words'])} |

Across the five auditable spaces only:

- Missing in exactly one available space: {names(exactly_one)}
- Missing in multiple available spaces: {names(multiple)}
- Missing in all available spaces: {names(all_available)}

These categories cover all five currently audited spaces and must be
regenerated if another representation is added.

## Missing-word policy analysis

### A. Exclude pair

Omitting an unavailable pair would give low-coverage lists fewer terms in a
summed-familiarity calculation. Without an approved normalization for the
number of available comparisons, this can artificially lower echo intensity
and confound resource coverage with predicted false-memory strength. Adding
such a normalization would itself change the unresolved model specification.

### B. Impute floor

Assigning a space's minimum similarity keeps the number of contributions fixed,
but asserts that an unknown similarity is minimally similar. That is not
supported by an OOV lookup failure and can systematically penalize multiword
or otherwise out-of-vocabulary items. No floor is currently defined for all
five spaces.

### C. Exclude incomplete list/lure from that space

Complete-case evaluation avoids inventing pair values. Applied independently
by space, however, it creates different evaluation samples and weakens fair
head-to-head comparison. A shared complete-list intersection across all five
spaces would preserve a common sample, but may discard substantially more data
after the unavailable spaces are audited.

## Proposed policy — REQUIRES STUDENT/MENTOR APPROVAL

Do not adopt a final policy until the remaining prespecified resources are
selected and audited. On current evidence, pair exclusion is the
most directly confounded with the proposed summed model, and floor imputation
makes the strongest unsupported semantic assumption. The least biasing
provisional choice is a **shared complete-list evaluation set across all five
spaces**, formed from the union of lists with any unavailable required pair,
with both the retained sample and excluded lists reported.

LSA and GloVe each miss only 4/825 pairs ({_percent(4, 825)}) across the same
3/55 lists (`Army`, `Citizen`, and `City`; 5.45%). BAS misses
{len(bas['missing_pairs'])}/825 pairs
({_percent(len(bas['missing_pairs']), bas['required_pairs'])}) across
{len({row['list'] for row in bas['missing_pairs']})}/55 lists
({_percent(len({row['list'] for row in bas['missing_pairs']}), 55)}), so BAS
missingness is consequential rather than negligible. Approval is required
after the remaining spaces are auditable; no policy is implemented by
this audit.
"""


def write_missing_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = (
        "space",
        "item_kind",
        "critical_lure",
        "position",
        "word",
        "role",
        "reason",
    )
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix-a", type=Path, default=Path("data/v1.0/appendix_a.csv"))
    parser.add_argument("--appendix-b", type=Path, default=Path("data/v1.0/appendix_b.csv"))
    parser.add_argument(
        "--bas-cache", type=Path, default=Path("data/bas/required_associations.csv")
    )
    parser.add_argument("--lsa-coverage", type=Path, default=Path("data/lsa/coverage.csv"))
    parser.add_argument("--lsa-metadata", type=Path, default=Path("data/lsa/metadata.json"))
    parser.add_argument(
        "--embedding-coverage",
        type=Path,
        default=Path("data/embeddings/coverage.csv"),
    )
    parser.add_argument(
        "--embedding-metadata",
        type=Path,
        default=Path("data/embeddings/metadata.json"),
    )
    parser.add_argument(
        "--transformer-cache",
        type=Path,
        default=Path("data/transformer/required_vectors.npz"),
    )
    parser.add_argument(
        "--transformer-metadata",
        type=Path,
        default=Path("data/transformer/metadata.json"),
    )
    parser.add_argument("--phonemes", type=Path, default=Path("data/phonemes.csv"))
    parser.add_argument("--report", type=Path, default=Path("data/qc/coverage.md"))
    parser.add_argument(
        "--missing-csv", type=Path, default=Path("data/qc/coverage_missing.csv")
    )
    args = parser.parse_args()

    vocabulary = build_canonical_vocabulary(args.appendix_a, args.appendix_b)
    bas = audit_bas(vocabulary, args.bas_cache)
    lsa = audit_vector_space(
        vocabulary, args.lsa_coverage, args.lsa_metadata, "space"
    )
    static = audit_vector_space(
        vocabulary, args.embedding_coverage, args.embedding_metadata, "model"
    )
    transformer = audit_transformer_space(
        vocabulary,
        args.transformer_cache,
        args.transformer_metadata,
        args.appendix_a,
        args.appendix_b,
    )
    phonological = audit_phonemes(vocabulary, args.phonemes)
    missing_rows = build_missing_rows(
        vocabulary,
        {
            "bas_usf": bas,
            "lsa_tasa": lsa,
            "static_glove": static,
            "transformer": transformer,
            "phonological_cmudict": phonological,
        },
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        render_report(vocabulary, bas, lsa, static, transformer, phonological),
        encoding="utf-8",
    )
    write_missing_csv(args.missing_csv, missing_rows)
    print(
        f"Coverage audit written: {args.report}, {args.missing_csv}; "
        f"{len(missing_rows)} missing row occurrences"
    )


if __name__ == "__main__":
    main()
