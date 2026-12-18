#!/usr/bin/env python3
"""Append an exact Qwen prompt to the repository prompt log."""

from __future__ import annotations

import argparse
import fcntl
import re
import sys
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "docs/QWEN_PROMPT_LOG.md"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="unknown")
    parser.add_argument("--source", default="unspecified")
    parser.add_argument("--prompt-file", type=Path)
    parser.add_argument("--log-file", type=Path, default=DEFAULT_LOG)
    args = parser.parse_args()
    try:
        prompt = (
            args.prompt_file.read_text(encoding="utf-8")
            if args.prompt_file
            else sys.stdin.read()
        )
        if not prompt:
            raise ValueError("prompt is empty")
        longest = max((len(run) for run in re.findall(r"`+", prompt)), default=0)
        fence = "`" * max(3, longest + 1)
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        clean = lambda value: " ".join(value.replace("|", "\\|").splitlines()).strip()
        entry = (
            f"\n## {timestamp}\n\n- Model: {clean(args.model)}\n"
            f"- Source: {clean(args.source)}\n\n{fence}text\n{prompt}\n{fence}\n"
        )
        args.log_file.parent.mkdir(parents=True, exist_ok=True)
        with args.log_file.open("a", encoding="utf-8") as stream:
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
            stream.write(entry)
            stream.flush()
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Qwen prompt was not logged: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
