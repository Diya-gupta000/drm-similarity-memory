"""Summarize paired-seed recall JSONL files: per model x length, and per-seed trajectories."""
from __future__ import annotations

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def main(paths: list[str]) -> None:
    gens = {}
    errors = defaultdict(int)
    for p in paths:
        for line in Path(p).read_text().splitlines():
            r = json.loads(line)
            key = (r["model"].split("/", 1)[-1], r.get("reasoning_effort") or "default",
                   r["requested_document_tokens"], r["filler_seed"])
            if r["record_type"] == "generation":
                gens[key] = r
            else:
                errors[key[:2]] += 1
    arms = sorted({k[:2] for k in gens})
    for arm in arms:
        rows = {k[2:]: v for k, v in gens.items() if k[:2] == arm}
        lengths = sorted({k[0] for k in rows})
        seeds = sorted({k[1] for k in rows})
        print(f"\n== {arm[0]}  reasoning={arm[1]}  (technical errors logged: {errors[arm]})")
        print(f"{'length':>7} {'n':>3} {'perfect':>8} {'median':>7} {'range':>7} {'no_ans':>6} {'filler':>6}")
        for L in lengths:
            rs = [rows[(L, s)] for s in seeds if (L, s) in rows]
            sc = [r["studied_recalled"] for r in rs]
            print(f"{L:>7} {len(rs):>3} {sum(r['exact_15_in_order'] for r in rs):>4}/{len(rs):<3} "
                  f"{statistics.median(sc):>7} {min(sc):>3}-{max(sc):<3} "
                  f"{sum(r.get('answer_missing', False) for r in rs):>6} {sum(r['copies_filler'] for r in rs):>6}")
        print("per-seed trajectory (words recalled /15 by length):")
        print("seed " + " ".join(f"{L // 1000:>3}k" for L in lengths))
        for s in seeds:
            print(f"{s:>4} " + " ".join(f"{rows[(L, s)]['studied_recalled']:>4}" if (L, s) in rows else "   ." for L in lengths))


if __name__ == "__main__":
    main(sys.argv[1:])
