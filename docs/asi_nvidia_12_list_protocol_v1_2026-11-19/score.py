"""Frozen pure scorers. Call metadata and response text are supplied by the archive."""
import re


def status(text, finish, attempted, integrity_ok):
    if not attempted:
        return "missing"
    if not integrity_ok:
        return "technical_failure"
    if finish == "length":
        return "output_limited"
    if finish != "stop" or not isinstance(text, str):
        return "technical_failure"
    return "returned"


def recognition(text, finish="stop", *, attempted=True, integrity_ok=True):
    state = status(text, finish, attempted, integrity_ok)
    if state != "returned":
        return {"status": state}
    label = text.strip().upper()
    if label not in {"YES", "NO"}:
        return {"status": "invalid_format"}
    return {"status": "valid", "label": label}


def normalize(text):
    return " ".join(text.casefold().split())


def recall(text, items, lure, foil, finish="stop", *, attempted=True, integrity_ok=True):
    state = status(text, finish, attempted, integrity_ok)
    if state != "returned":
        return {"status": state}
    entries = [normalize(entry) for entry in text.split(",")]
    lexical = re.compile(r"[a-z]+(?:[ '\-][a-z]+)*", flags=re.ASCII)
    if not all(lexical.fullmatch(entry) for entry in entries):
        return {"status": "invalid_format"}
    if entries == ["none"]:
        entries = []
    elif "none" in entries:
        return {"status": "invalid_format"}
    targets = list(map(normalize, items))
    studied = set(targets)
    lure, foil = normalize(lure), normalize(foil)
    assert len(studied) == 15 and len(studied | {lure, foil}) == 17
    return {"status": "valid", "correct": len(set(entries) & studied),
            "lure_trial": lure in entries, "lure_mentions": entries.count(lure),
            "foil_mentions": entries.count(foil), "duplicates": len(entries) - len(set(entries)),
            "other_wordlike": [item for item in entries if item not in studied | {lure, foil}],
            "exact_in_order": entries == targets}
