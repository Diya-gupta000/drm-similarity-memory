#!/usr/bin/env python3
"""Print canonical DRM coverage reports for the implemented spaces."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from similarity import (
    BASSpace,
    BareTransformerSpace,
    GloVeSpace,
    LSASpace,
    PhonologicalSpace,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "space",
        choices=("bas", "lsa", "glove", "transformer", "phonological", "all"),
        nargs="?",
        default="all",
    )
    args = parser.parse_args()
    spaces = {
        "bas": BASSpace,
        "lsa": LSASpace,
        "glove": GloVeSpace,
        "transformer": BareTransformerSpace,
        "phonological": PhonologicalSpace,
    }
    selected = spaces if args.space == "all" else {args.space: spaces[args.space]}
    reports = {
        key: constructor().coverage_report().to_dict()
        for key, constructor in selected.items()
    }
    print(json.dumps(reports, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
