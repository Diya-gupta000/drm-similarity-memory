#!/usr/bin/env python3
"""Observe the Lightning collector without opening its credential or response files."""
import argparse
import json
import os
import re
from pathlib import Path
import shlex
import subprocess
import time

COLLECTOR = Path(__file__).resolve().with_name("parallel_collection.py")
STATUS = (COLLECTOR.parents[3] /
          "results/asi_nvidia_12_list_v1/raw_responses/51-v011-parallel/status.json")
POLL_SECONDS = 10


def running_collector(collector=COLLECTOR):
    result = subprocess.run(
        ["/bin/ps", "-axo", "pid=,lstart=,args="], capture_output=True, text=True,
        check=True, timeout=5)
    for line in result.stdout.splitlines():
        fields = line.split(maxsplit=6)
        if len(fields) != 7 or "parallel_collection.py" not in fields[6]:
            continue
        try:
            args = shlex.split(fields[6])
        except ValueError:
            continue
        if (len(args) > 1 and "python" in Path(args[0]).name.lower()
                and Path(args[1]).name == COLLECTOR.name and "--authorization" in args):
            if Path(args[1]).is_absolute() and Path(args[1]).resolve() != collector:
                continue
            return " ".join(fields[:6])
    return None


def notification(status, process, missing_samples, archive=None):
    state = status.get("state")
    stopped = status.get("stopped")
    power = status.get("power_wait_reason")
    if state == "complete" or status.get("completed") == status.get("total") == 4284:
        return "validated", "All 4,284 trials validated", "No collection restart needed."
    if state == "first-pass-finished":
        return "first-pass", "First pass finished", "Any unresolved trials require separate review."
    if stopped:
        reason = stopped
        attempt = re.match(r"^([a-zA-Z0-9_.-]+\.[12]): ", stopped)
        if archive and attempt:
            metadata = archive / (attempt[1] + ".transport.json")
            try:
                code = json.loads(metadata.read_text()).get("http_status")
                if type(code) is int:
                    reason = f"NVIDIA HTTP {code} ({stopped})"
            except (OSError, ValueError):
                pass
        return "stop:" + stopped, reason, "Manual review and restart required."
    if process and power:
        return "power:" + power, power, "Automatically resumes when power is safe and telemetry is available."
    attempt = status.get("provider_cooldown_attempt")
    if process and attempt and status.get("provider_cooldown_until_unix"):
        return ("cooldown:" + attempt, "NVIDIA HTTP 429 cooldown started",
                "Unattempted-only collection can resume automatically after the wait.")
    resumed = status.get("provider_cooldown_resumed_attempt")
    if process and resumed:
        return ("resumed:" + resumed, "Collection resumed after NVIDIA HTTP 429 cooldown",
                "Collection is continuing with unattempted trials.")
    if missing_samples >= 2 and state in {"running", "paused", "validated"}:
        return "exit", "Collector process exited without a final stop record", "Manual review and restart required."
    return None


def notify_local(title, message):
    subprocess.run([
        "/usr/bin/osascript", "-e", "on run argv",
        "-e", "display notification (item 2 of argv) with title (item 1 of argv)",
        "-e", "end run", title, message,
    ], check=True, timeout=10)


def save_state(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data))
    temporary.replace(path)


def message_for(status, reason, action):
    unresolved = status.get("unresolved", [])
    return (f"{status.get('completed', '?')}/4284 valid, "
            f"{status.get('unattempted', '?')} unattempted, {len(unresolved)} unresolved. "
            f"{reason}. {action}")


def watch(status_path, state_path, deliver, collector=COLLECTOR):
    os.umask(0o077)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    saved = json.loads(state_path.read_text()) if state_path.exists() else {}
    missing_samples = 0
    last_error = None
    while True:
        try:
            status = json.loads(status_path.read_text())
            process = running_collector(collector)
            missing_samples = 0 if process else missing_samples + 1
            event = notification(status, process, missing_samples, status_path.parent)
            if event:
                key, reason, action = event
                identity = [key, process or saved.get("process"),
                            status.get("first_pass_attempted"), status.get("network_probes")]
                if key in {"validated", "first-pass"} or key.startswith(("cooldown:", "resumed:")):
                    identity = [key]
                if key.startswith("stop:"):
                    identity[1] = None
                transitions = saved.get("provider_transitions", [])
                provider_transition = key.startswith(("cooldown:", "resumed:"))
                if identity != saved.get("delivered") and (not provider_transition or key not in transitions):
                    deliver("ASI Lightning collector", message_for(status, reason, action))
                    saved["delivered"] = identity
                    if provider_transition:
                        saved["provider_transitions"] = transitions + [key]
                    save_state(state_path, saved)
            elif process:
                if saved.get("process") != process or saved.get("delivered", [""])[0].startswith("power:"):
                    saved.update(process=process)
                    if saved.get("delivered", [""])[0].startswith("power:"):
                        saved.pop("delivered", None)
                    save_state(state_path, saved)
            last_error = None
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            error = (type(exc).__name__, getattr(exc, "errno", None))
            if error != last_error:
                print(f"Watcher will retry after {error[0]} (errno {error[1]})", flush=True)
            last_error = error
        time.sleep(POLL_SECONDS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path)
    parser.add_argument("--status", type=Path, default=STATUS)
    parser.add_argument("--collector", type=Path, default=COLLECTOR)
    parser.add_argument("--test-local", action="store_true")
    args = parser.parse_args()
    if args.test_local:
        notify_local("ASI Lightning notification test", "Test only. No experiment action was taken.")
    elif args.state:
        watch(args.status, args.state, notify_local, args.collector)
    else:
        parser.error("Provide --state or --test-local")


if __name__ == "__main__":
    main()
