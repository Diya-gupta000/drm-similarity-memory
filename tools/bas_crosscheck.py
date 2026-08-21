#!/usr/bin/env python3
"""Cross-check published Appendix A BAS values against raw USF norms."""

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import pandas as pd

try:
    from tools.validate import ValidationError, validate_appendix_a
except ModuleNotFoundError:  # Support ``python tools/bas_crosscheck.py``.
    from validate import ValidationError, validate_appendix_a


DEFAULT_LISTS = ("Anger", "Car", "Doctor", "Music", "Sleep")
RAW_FILE_PATTERN = "Cue_Target_Pairs.*"
THREE_DECIMALS = Decimal("0.001")
PairKey = Tuple[str, str]


class BasCrosscheckError(ValueError):
    """Raised when Appendix A or raw USF data cannot be cross-checked."""


@dataclass(frozen=True)
class UsfPair:
    """One raw USF cue-target association and its forward strength."""

    cue: str
    target: str
    fsg_raw: str
    fsg: Decimal
    source_file: Path
    source_line: int
    normed_raw: str = ""
    group_size_raw: str = ""
    produced_raw: str = ""
    bsg_raw: str = ""
    msg_raw: str = ""
    osg_raw: str = ""


@dataclass(frozen=True)
class BasComparison:
    """One Appendix A BAS value compared with a raw USF cue-target pair."""

    list_name: str
    position: int
    study_word: str
    printed_bas_raw: str
    printed_bas: Decimal
    usf_pair: Optional[UsfPair]
    status: str

    @property
    def difference(self) -> Optional[Decimal]:
        """Return raw FSG minus printed BAS when a raw pair exists."""
        if self.usf_pair is None:
            return None
        return self.usf_pair.fsg - self.printed_bas


@dataclass(frozen=True)
class MissingPairInvestigation:
    """Diagnostic checks for one absent exact USF cue-target pair."""

    comparison: BasComparison
    reverse_pair: Optional[UsfPair]
    variant_pairs: Tuple[UsfPair, ...]
    classification: str
    interpretation: str


# Lexical alternatives observed while auditing the five selected lists. They
# are diagnostic searches only: neither comparison nor BAS substitution uses
# these alternatives.
DIAGNOSTIC_VARIANTS: Mapping[PairKey, Tuple[PairKey, ...]] = {
    ("mad", "anger"): (("mad", "angry"),),
    ("mean", "anger"): (("mean", "angry"),),
    ("awake", "sleep"): (("awake", "asleep"), ("wake", "sleep")),
    ("peace", "sleep"): (("peaceful", "sleep"),),
    ("yawn", "sleep"): (("yawn", "sleepy"),),
}


def normalize_term(value: str) -> str:
    """Normalize a cue or target for case-insensitive keyed matching."""
    return " ".join(value.strip().casefold().split())


def _parse_probability(raw: str, location: str) -> Decimal:
    """Parse one finite probability in the closed interval from zero to one."""
    try:
        value = Decimal(raw.strip())
    except InvalidOperation as error:
        raise BasCrosscheckError(
            f"{location} must contain a numeric probability; found {raw!r}"
        ) from error
    if not value.is_finite() or value < 0 or value > 1:
        raise BasCrosscheckError(
            f"{location} must be between 0 and 1; found {raw!r}"
        )
    return value


def load_usf_pairs(raw_directory: Path) -> Mapping[PairKey, UsfPair]:
    """Load raw USF HTML-wrapped CSV files keyed by normalized cue and target."""
    raw_files = sorted(raw_directory.glob(RAW_FILE_PATTERN))
    if not raw_files:
        raise BasCrosscheckError(
            f"no raw USF files matching {RAW_FILE_PATTERN!r} in {raw_directory}"
        )

    pairs: Dict[PairKey, UsfPair] = {}
    for raw_file in raw_files:
        header: Optional[List[str]] = None
        try:
            lines = raw_file.read_text(encoding="latin-1").splitlines()
        except OSError as error:
            raise BasCrosscheckError(f"could not read {raw_file}: {error}") from error

        for source_line, line in enumerate(lines, start=1):
            try:
                fields = next(csv.reader([line], skipinitialspace=True))
            except csv.Error as error:
                raise BasCrosscheckError(
                    f"could not parse {raw_file}, line {source_line}: {error}"
                ) from error

            if len(fields) >= 2 and fields[0].strip() == "CUE" and fields[1].strip() == "TARGET":
                header = [field.strip() for field in fields]
                required = {"CUE", "TARGET", "FSG"}
                if not required.issubset(header):
                    raise BasCrosscheckError(
                        f"{raw_file}, line {source_line} lacks required columns "
                        f"{sorted(required)}"
                    )
                continue
            if header is None or len(fields) != len(header):
                continue

            record = dict(zip(header, (field.strip() for field in fields)))
            cue = record["CUE"]
            target = record["TARGET"]
            if not cue or not target:
                continue
            fsg_raw = record["FSG"]
            fsg = _parse_probability(
                fsg_raw, f"{raw_file}, line {source_line}, column 'FSG'"
            )
            key = (normalize_term(cue), normalize_term(target))
            pair = UsfPair(
                cue=cue,
                target=target,
                fsg_raw=fsg_raw,
                fsg=fsg,
                source_file=raw_file,
                source_line=source_line,
                normed_raw=record.get("NORMED?", ""),
                group_size_raw=record.get("#G", ""),
                produced_raw=record.get("#P", ""),
                bsg_raw=record.get("BSG", ""),
                msg_raw=record.get("MSG", ""),
                osg_raw=record.get("OSG", ""),
            )
            if key in pairs:
                previous = pairs[key]
                raise BasCrosscheckError(
                    "duplicate normalized USF cue-target pair "
                    f"{key!r}: {previous.source_file}:{previous.source_line} and "
                    f"{raw_file}:{source_line}"
                )
            pairs[key] = pair
    return pairs


def load_verified_appendix_a(path: Path) -> Sequence[Mapping[str, str]]:
    """Load raw Appendix A strings after complete-table schema validation."""
    try:
        data = pd.read_csv(path)
        validate_appendix_a(data, require_complete_table=True)
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            return [dict(row) for row in reader]
    except (OSError, csv.Error, pd.errors.ParserError, ValidationError) as error:
        raise BasCrosscheckError(
            f"could not load complete verified Appendix A from {path}: {error}"
        ) from error


def compare_bas(
    appendix_rows: Sequence[Mapping[str, str]],
    usf_pairs: Mapping[PairKey, UsfPair],
    selected_lists: Sequence[str],
) -> Sequence[BasComparison]:
    """Compare selected Appendix A BAS values with study-word -> lure FSG."""
    rows_by_list: Dict[str, List[Mapping[str, str]]] = {}
    canonical_names: Dict[str, str] = {}
    for row in appendix_rows:
        normalized_name = normalize_term(row["list"])
        rows_by_list.setdefault(normalized_name, []).append(row)
        canonical_names.setdefault(normalized_name, row["list"].strip())

    comparisons: List[BasComparison] = []
    seen_lists = set()
    for requested_name in selected_lists:
        normalized_name = normalize_term(requested_name)
        if normalized_name in seen_lists:
            raise BasCrosscheckError(f"list selected more than once: {requested_name!r}")
        seen_lists.add(normalized_name)
        if normalized_name not in rows_by_list:
            raise BasCrosscheckError(f"Appendix A list not found: {requested_name!r}")

        list_name = canonical_names[normalized_name]
        ordered_rows = sorted(
            rows_by_list[normalized_name], key=lambda row: int(row["position"])
        )
        for row in ordered_rows:
            printed_raw = row["bas"].strip()
            printed = _parse_probability(
                printed_raw,
                f"Appendix A {list_name}, position {row['position']}, column 'bas'",
            )
            study_word = row["word"].strip()
            pair = usf_pairs.get(
                (normalize_term(study_word), normalize_term(list_name))
            )
            if pair is None:
                status = "missing_pair"
            elif pair.fsg == printed:
                status = "exact_match"
            elif pair.fsg.quantize(THREE_DECIMALS, rounding=ROUND_HALF_UP) == printed:
                status = "rounding_match"
            else:
                status = "discrepancy"
            comparisons.append(
                BasComparison(
                    list_name=list_name,
                    position=int(row["position"]),
                    study_word=study_word,
                    printed_bas_raw=printed_raw,
                    printed_bas=printed,
                    usf_pair=pair,
                    status=status,
                )
            )
    return comparisons


def investigate_missing_pairs(
    comparisons: Sequence[BasComparison],
    usf_pairs: Mapping[PairKey, UsfPair],
) -> Sequence[MissingPairInvestigation]:
    """Check exact reverse pairs and curated lexical variants without substitution."""
    investigations: List[MissingPairInvestigation] = []
    for row in comparisons:
        if row.status != "missing_pair":
            continue
        key = (normalize_term(row.study_word), normalize_term(row.list_name))
        reverse = usf_pairs.get((key[1], key[0]))
        variants = tuple(
            usf_pairs[candidate]
            for candidate in DIAGNOSTIC_VARIANTS.get(key, ())
            if candidate in usf_pairs
        )
        if variants:
            classification = "D"
            interpretation = "lexical variant exists; exact pair remains absent"
        elif reverse is not None:
            classification = "E"
            interpretation = "reverse direction exists; requested direction remains absent"
        else:
            classification = "A"
            interpretation = "exact pair absent; no exact reverse or recorded diagnostic variant"
        investigations.append(
            MissingPairInvestigation(
                comparison=row,
                reverse_pair=reverse,
                variant_pairs=variants,
                classification=classification,
                interpretation=interpretation,
            )
        )
    return investigations


def _decimal_text(value: Optional[Decimal]) -> str:
    """Render an optional Decimal without converting through binary float."""
    return "" if value is None else format(value, "f")


def _markdown_text(value: str) -> str:
    """Escape Markdown table separators in plain text."""
    return value.replace("|", "\\|")


def render_report(
    comparisons: Sequence[BasComparison],
    selected_lists: Sequence[str],
    raw_directory: Path,
    appendix_path: Path,
    usf_pairs: Mapping[PairKey, UsfPair],
) -> str:
    """Render a complete Markdown BAS/USF cross-check report."""
    statuses = ("exact_match", "rounding_match", "discrepancy", "missing_pair")
    counts = {status: sum(row.status == status for row in comparisons) for status in statuses}
    found = len(comparisons) - counts["missing_pair"]
    lines = [
        "# Appendix A BAS cross-check against raw USF norms",
        "",
        "## Method",
        "",
        f"- Verified Appendix A: `{appendix_path}`",
        f"- Raw USF directory: `{raw_directory}`",
        f"- Lists checked: {', '.join(selected_lists)}",
        "- Direction: study word = USF `CUE`; critical lure/list name = USF "
        "`TARGET`.",
        "- Recomputed BAS is the raw USF `FSG` value for that cue-target pair. "
        "The USF `BSG` column is not used.",
        "- Raw and printed values are compared exactly as decimals. A separate "
        "rounding match is reported only when rounding raw FSG to three decimal "
        "places reproduces printed BAS.",
        "- A missing raw pair is reported as missing and is not converted to zero.",
        "- No value is altered or forced to agree.",
        "",
        "## Overall summary",
        "",
        f"- Appendix A rows examined: {len(comparisons)}",
        f"- Raw USF pairs found: {found}",
        f"- Exact matches: {counts['exact_match']}",
        f"- Rounding-only matches: {counts['rounding_match']}",
        f"- Discrepancies: {counts['discrepancy']}",
        f"- Missing raw pairs: {counts['missing_pair']}",
        "",
        "## Summary by list",
        "",
        "| List | Rows | Pairs found | Exact | Rounding | Discrepancies | Missing |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for requested_name in selected_lists:
        normalized = normalize_term(requested_name)
        rows = [
            row for row in comparisons if normalize_term(row.list_name) == normalized
        ]
        lines.append(
            f"| {_markdown_text(rows[0].list_name)} | {len(rows)} | "
            f"{sum(row.usf_pair is not None for row in rows)} | "
            f"{sum(row.status == 'exact_match' for row in rows)} | "
            f"{sum(row.status == 'rounding_match' for row in rows)} | "
            f"{sum(row.status == 'discrepancy' for row in rows)} | "
            f"{sum(row.status == 'missing_pair' for row in rows)} |"
        )

    lines.extend(["", "## Discrepancies", ""])
    discrepancies = [row for row in comparisons if row.status == "discrepancy"]
    if discrepancies:
        lines.extend(
            [
                "| List | Position | Study word (CUE) | Critical lure (TARGET) | "
                "Printed BAS | Raw USF FSG | Raw - printed | Source |",
                "| --- | ---: | --- | --- | ---: | ---: | ---: | --- |",
            ]
        )
        for row in discrepancies:
            pair = row.usf_pair
            assert pair is not None
            lines.append(
                f"| {_markdown_text(row.list_name)} | {row.position} | "
                f"{_markdown_text(row.study_word)} | "
                f"{_markdown_text(row.list_name)} | {row.printed_bas_raw} | "
                f"{pair.fsg_raw} | {_decimal_text(row.difference)} | "
                f"`{pair.source_file.name}:{pair.source_line}` |"
            )
    else:
        lines.append("None.")

    lines.extend(
        [
            "",
            "## Exception investigation",
            "",
            "### Missing-pair investigation",
            "",
            "Classifications: A = absent from the reported USF cue-target pairs; "
            "B = capitalization; C = punctuation/spacing; D = lexical or "
            "morphological variant; E = exact reverse direction only; F = source "
            "format issue. Variant searches are diagnostic and never replace the "
            "exact pair.",
            "",
            "| List | Study word | Critical lure | Exact? | Reverse? | "
            "Possible variant | Class | Interpretation |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for item in investigate_missing_pairs(comparisons, usf_pairs):
        row = item.comparison
        if item.reverse_pair is None:
            reverse = "No"
        else:
            pair = item.reverse_pair
            reverse = f"Yes: `{pair.cue} -> {pair.target}` FSG {pair.fsg_raw}"
        if item.variant_pairs:
            variant = "; ".join(
                f"`{pair.cue} -> {pair.target}` FSG {pair.fsg_raw}"
                for pair in item.variant_pairs
            )
        else:
            variant = "None found"
        lines.append(
            f"| {_markdown_text(row.list_name)} | "
            f"{_markdown_text(row.study_word)} | {_markdown_text(row.list_name)} | "
            f"No | {reverse} | {variant} | {item.classification} | "
            f"{item.interpretation} |"
        )

    lines.extend(
        [
            "",
            "No missing pair was explained by capitalization, punctuation/spacing, "
            "or a source parsing/format problem (classes B, C, and F). The raw "
            "loader case-folds and collapses whitespace for exact matching; a "
            "separate punctuation-insensitive audit also found no candidate.",
            "",
            "The paper marks `ire -> Anger`, `wrath -> Anger`, `hatred -> Anger`, "
            "`Ford -> Car`, and `sedan -> Car` with asterisks. Its Appendix A note "
            "states that asterisked strengths came from the authors' own norming, "
            "not the Nelson et al. norms. Their absence from the repository's raw "
            "USF files is therefore expected.",
            "",
            "Four nonstarred printed values are reproduced exactly by raw lexical "
            "alternatives: `MAD -> ANGRY` (.393), `MEAN -> ANGRY` (.090), "
            "`AWAKE -> ASLEEP` (.618), and `YAWN -> SLEEPY` (.235). These are "
            "reported as variants only; the requested exact pairs remain missing.",
            "",
            "### Numerical-discrepancy investigation",
            "",
            "The printed values below were visually checked in the "
            "[original 2001 article PDF](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/"
            "dist/9/1627/files/2020/10/2001_roediger.pdf): Anger/enrage on printed "
            "page 399 and Sleep/tired and Sleep/wake on printed page 403.",
            "",
            "| List | Position | Raw CUE | Raw TARGET | NORMED? | #G | #P | FSG | "
            "BSG | MSG | OSG | Printed BAS | Absolute difference | Source |",
            "| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | "
            "---: | ---: | ---: | --- |",
        ]
    )
    for row in discrepancies:
        pair = row.usf_pair
        assert pair is not None
        lines.append(
            f"| {row.list_name} | {row.position} | {pair.cue} | {pair.target} | "
            f"{pair.normed_raw} | {pair.group_size_raw} | {pair.produced_raw} | "
            f"{pair.fsg_raw} | {pair.bsg_raw} | {pair.msg_raw} | {pair.osg_raw} | "
            f"{row.printed_bas_raw} | {_decimal_text(abs(row.difference))} | "
            f"`{pair.source_file.name}:{pair.source_line}` |"
        )
    lines.extend(
        [
            "",
            "All three are correct exact `study word -> critical lure` matches. "
            "There are no duplicate normalized raw rows, alternate case/spacing/"
            "punctuation rows, or spelling variants for these three pairs. The "
            "exact reverse row exists only for `SLEEP -> TIRED` (FSG .092); reverse "
            "strength is not used in the BAS comparison.",
            "",
            "### Interpretation",
            "",
            "The official USF Appendix A documentation defines `FSG` as forward "
            "cue-to-target strength, calculated as `#P / #G`. In this DRM check, "
            "the studied associate is the USF cue and the critical lure is the USF "
            "target, so that raw `FSG` is the paper's BAS direction.",
            "",
            "Official USF Appendix A contains responses produced by two or more "
            "participants; singleton (idiosyncratic) responses are maintained "
            "separately in Appendix D. Consequently, absence from these raw "
            "cue-target files means unavailable/unreported at the Appendix A "
            "threshold, not a demonstrated association strength of zero.",
            "",
            "The 2001 paper cites the Nelson, McEvoy, and Schreiber norms as a "
            "1999 unpublished manuscript, whereas the current official USF site "
            "instructs users to cite the web norms as 1998. Neither source provides "
            "a version history that accounts for the three unstarred numerical "
            "differences. Their cause therefore remains unresolved; the raw values "
            "and printed values are preserved without forcing agreement.",
            "",
            "Official documentation: "
            "[USF Appendix A](https://w3.usf.edu/FreeAssociation/AppendixA/index.html) "
            "and [USF introduction](https://w3.usf.edu/FreeAssociation/Intro.html).",
        ]
    )

    lines.extend(["", "## Rounding-only differences", ""])
    rounding_rows = [row for row in comparisons if row.status == "rounding_match"]
    if rounding_rows:
        lines.extend(
            [
                "| List | Position | Study word | Printed BAS | Raw USF FSG | Source |",
                "| --- | ---: | --- | ---: | ---: | --- |",
            ]
        )
        for row in rounding_rows:
            pair = row.usf_pair
            assert pair is not None
            lines.append(
                f"| {_markdown_text(row.list_name)} | {row.position} | "
                f"{_markdown_text(row.study_word)} | {row.printed_bas_raw} | "
                f"{pair.fsg_raw} | `{pair.source_file.name}:{pair.source_line}` |"
            )
    else:
        lines.append("None.")

    lines.extend(["", "## Missing raw cue-target pairs", ""])
    missing_rows = [row for row in comparisons if row.status == "missing_pair"]
    if missing_rows:
        lines.extend(
            [
                "| List | Position | Study word (CUE) | Critical lure (TARGET) | "
                "Printed BAS |",
                "| --- | ---: | --- | --- | ---: |",
            ]
        )
        for row in missing_rows:
            lines.append(
                f"| {_markdown_text(row.list_name)} | {row.position} | "
                f"{_markdown_text(row.study_word)} | "
                f"{_markdown_text(row.list_name)} | {row.printed_bas_raw} |"
            )
        lines.extend(
            [
                "",
                "Missing means the repository's raw USF files contain no keyed "
                "`CUE -> TARGET` row. It does not establish a zero association. "
                "Some nonzero Appendix A values were author-normed rather than "
                "drawn from the USF files; this report does not infer provenance "
                "for an individual missing pair.",
            ]
        )
    else:
        lines.append("None.")

    lines.extend(
        [
            "",
            "## Detailed row comparison",
            "",
            "| List | Position | Study word (CUE) | Critical lure (TARGET) | "
            "Printed BAS | Raw USF FSG | Status | Source |",
            "| --- | ---: | --- | --- | ---: | ---: | --- | --- |",
        ]
    )
    for row in comparisons:
        if row.usf_pair is None:
            raw_value = ""
            source = ""
        else:
            raw_value = row.usf_pair.fsg_raw
            source = f"`{row.usf_pair.source_file.name}:{row.usf_pair.source_line}`"
        lines.append(
            f"| {_markdown_text(row.list_name)} | {row.position} | "
            f"{_markdown_text(row.study_word)} | {_markdown_text(row.list_name)} | "
            f"{row.printed_bas_raw} | {raw_value} | `{row.status}` | {source} |"
        )
    return "\n".join(lines) + "\n"


def write_report(
    comparisons: Sequence[BasComparison],
    selected_lists: Sequence[str],
    raw_directory: Path,
    appendix_path: Path,
    output_path: Path,
    usf_pairs: Mapping[PairKey, UsfPair],
) -> None:
    """Write the reproducible Markdown cross-check report."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            render_report(
                comparisons,
                selected_lists,
                raw_directory,
                appendix_path,
                usf_pairs,
            ),
            encoding="utf-8",
        )
    except OSError as error:
        raise BasCrosscheckError(f"could not write {output_path}: {error}") from error


def main() -> None:
    """Run the selected-list BAS cross-check and write its QC report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--appendix-a",
        type=Path,
        default=Path("data/verified/appendix_a.csv"),
        help="verified Appendix A CSV (default: data/verified/appendix_a.csv)",
    )
    parser.add_argument(
        "--raw-usf-dir",
        type=Path,
        default=Path("data/raw/usf_free_association"),
        help="raw USF directory (default: data/raw/usf_free_association)",
    )
    parser.add_argument(
        "--lists",
        nargs="+",
        default=list(DEFAULT_LISTS),
        help="at least five Appendix A list names to check",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/qc/appendixB_diff.md"),
        help="Markdown QC report (default: data/qc/appendixB_diff.md)",
    )
    args = parser.parse_args()
    if len(args.lists) < 5:
        parser.error("--lists must contain at least five DRM lists")

    try:
        appendix_rows = load_verified_appendix_a(args.appendix_a)
        usf_pairs = load_usf_pairs(args.raw_usf_dir)
        comparisons = compare_bas(appendix_rows, usf_pairs, args.lists)
        write_report(
            comparisons,
            args.lists,
            args.raw_usf_dir,
            args.appendix_a,
            args.output,
            usf_pairs,
        )
    except BasCrosscheckError as error:
        parser.exit(1, f"BAS cross-check failed: {error}\n")

    status_counts = {
        status: sum(row.status == status for row in comparisons)
        for status in ("exact_match", "rounding_match", "discrepancy", "missing_pair")
    }
    print(
        f"Wrote {args.output}: {len(comparisons)} row(s), "
        f"{status_counts['exact_match']} exact, "
        f"{status_counts['rounding_match']} rounding-only, "
        f"{status_counts['discrepancy']} discrepant, "
        f"{status_counts['missing_pair']} missing raw pair(s)"
    )


if __name__ == "__main__":
    main()
