"""Continue the verified experiment through at most 500 further attempts."""
import argparse
import json
import os
from controlled_restart import (
    AUTH, Blocked, CONFIG, DEST, ENDPOINT, FrozenPayloads, PROTECTED, checked_prefix,
    configured_key, execute, inventory, scoring_slots, send, write,
)
from summarize_controlled_restart import summary

FIRST = 87
LIMIT = 500
BATCH = PROTECTED / "raw_responses/51-v011-next-500"
RECORD = AUTH.with_name("51-v011-next-500-authorization.json")


def prepare(*, additional_archives=()):
    slots, _, initial = inventory()
    checked_prefix(slots)
    previous = summary()
    if len(initial) != 27 or previous["attempts"] != 51 or previous["results"] != {"valid": 51}:
        raise Blocked("Prior checkpoint is not 86 verified trials")
    if previous["usage"] != {"prompt_tokens": 8198975, "completion_tokens": 483}:
        raise Blocked("Controlled restart usage mismatch")
    historical = slots[:FIRST-28]
    from initial_batch import ARCHIVE
    allowed = {ARCHIVE, DEST, BATCH, PROTECTED / "raw_responses/51-v011-suffix"}
    allowed.update(additional_archives)
    from initial_batch import sha
    phase3 = {
        "v1-initial-four-authorized": "c4a0eaf4c8b07c28f07cdab6434c39eebf3717d065390e12cd5834f80e3b0895",
        "v1-authorized-suffix": "29d386c6ee12c5535221b5db3c4f8af46ed01d2222aa961aa899ba7e89865ef3",
    }
    for name, digest in phase3.items():
        path = BATCH.parent / name
        if sha((path / "attempts.jsonl").read_bytes()) != digest:
            raise Blocked("Historical Phase 3 archive changed")
        allowed.add(path)
    prepared = BATCH.parent / "initial-prefix-prepared"
    if all(e.name.endswith(".request") or e.name == "preparation_receipt.json" for e in prepared.iterdir()):
        allowed.add(prepared)
    remaining = {s["call_id"] for s in slots[len(historical):]}
    for path in BATCH.parent.iterdir():
        if path in allowed or not path.is_dir():
            continue
        for entry in path.iterdir():
            if entry.name.split(".", 1)[0] in remaining and ".prepared" not in entry.name:
                raise Blocked("Potential newer archive requires reconciliation")
    slots = scoring_slots(slots[FIRST-28:FIRST-28+LIMIT])
    payloads = FrozenPayloads(slots)
    for slot in slots:
        payloads[slot["call_id"]]
    if CONFIG["endpoint"] != ENDPOINT:
        raise Blocked("Unexpected endpoint")
    return slots, payloads


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    slots, payloads = prepare()
    if args.summary:
        print(json.dumps(summary(BATCH, FIRST, LIMIT), indent=2))
    elif args.live:
        if json.loads(RECORD.read_bytes()) != {"first_slot": FIRST, "max_attempts": LIMIT, "endpoint": ENDPOINT}:
            raise Blocked("Authorization record does not match")
        key = configured_key()
        BATCH.mkdir(mode=0o700, exist_ok=True)
        if BATCH.is_symlink() or BATCH.stat().st_uid != os.getuid() or BATCH.stat().st_mode & 0o077:
            raise Blocked("Unsafe archive")
        execute(slots, payloads, BATCH, lambda body: send(body, key), first=FIRST, limit=LIMIT)
    else:
        print(f"Verified 86 historical trials. Next slot {FIRST}: {slots[0]['call_id']}. {len(slots)} payloads verified.")


if __name__ == "__main__":
    main()
