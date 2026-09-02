#!/usr/bin/env python3
"""Build the compact DRM BAS cache from the acquired raw USF norms."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.bas_crosscheck import load_usf_pairs, normalize_term
from tools.validate import validate_appendices


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_cache(
    appendix_a: Path,
    appendix_b: Path,
    raw_directory: Path,
    output_directory: Path,
) -> dict[str, object]:
    data_a = pd.read_csv(appendix_a, dtype=str, keep_default_na=False)
    data_b = pd.read_csv(appendix_b, dtype=str, keep_default_na=False)
    validate_appendices(data_a, data_b, require_complete_tables=True)
    pairs = load_usf_pairs(raw_directory)
    normed_cues = {cue for cue, _ in pairs}
    targets = {target for _, target in pairs}

    rows: list[dict[str, object]] = []
    for row in data_a.to_dict("records"):
        lure = normalize_term(row["list"])
        studied = normalize_term(row["word"])
        pair = pairs.get((studied, lure))
        if studied not in normed_cues:
            status, similarity = "unavailable_cue", ""
        elif pair is None:
            status, similarity = "implicit_zero", "0"
        else:
            status, similarity = "exact_pair", pair.fsg_raw
        rows.append(
            {
                "list": row["list"],
                "position": row["position"],
                "critical_lure": lure,
                "studied_word": studied,
                "status": status,
                "similarity": similarity,
                "usf_source_file": pair.source_file.name if pair else "",
                "usf_source_line": pair.source_line if pair else "",
            }
        )

    output_directory.mkdir(parents=True, exist_ok=True)
    cache_path = output_directory / "required_associations.csv"
    with cache_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    raw_files = sorted(raw_directory.glob("Cue_Target_Pairs.*"))
    status = Counter(row["status"] for row in rows)
    lure_values = {normalize_term(value) for value in data_b["critical_item"]}
    metadata: dict[str, object] = {
        "space": "usf_bas",
        "source": "University of South Florida Free Association Norms, Appendix A",
        "direction": "studied_word cue -> critical_lure target",
        "missing_pair_policy": (
            "zero only when the studied word is a normed USF cue; unnormed cues are unavailable"
        ),
        "normalization": "strip, Unicode casefold, collapse whitespace; no substitutions",
        "creation_date": date.today().isoformat(),
        "source_data": {
            str(appendix_a): sha256_file(appendix_a),
            str(appendix_b): sha256_file(appendix_b),
            **{str(path): sha256_file(path) for path in raw_files},
        },
        "coverage": {
            "studied_rows": len(rows),
            "exact_pairs": status["exact_pair"],
            "implicit_zeros": status["implicit_zero"],
            "unavailable_cues": status["unavailable_cue"],
            "critical_lures": len(lure_values),
            "critical_lures_present_as_usf_targets": len(lure_values & targets),
        },
        "cache": {
            "file": cache_path.name,
            "sha256": sha256_file(cache_path),
        },
    }
    (output_directory / "metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix-a", type=Path, default=Path("data/v1.0/appendix_a.csv"))
    parser.add_argument("--appendix-b", type=Path, default=Path("data/v1.0/appendix_b.csv"))
    parser.add_argument(
        "--raw-directory", type=Path, default=Path("data/raw/usf_free_association")
    )
    parser.add_argument("--output-directory", type=Path, default=Path("data/bas"))
    args = parser.parse_args()
    metadata = build_cache(
        args.appendix_a, args.appendix_b, args.raw_directory, args.output_directory
    )
    print(json.dumps(metadata["coverage"], sort_keys=True))


if __name__ == "__main__":
    main()
