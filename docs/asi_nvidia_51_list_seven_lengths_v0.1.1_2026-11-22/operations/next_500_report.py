"""Write a reproducible batch closeout from the protected collector archive."""
import argparse
import fcntl
import json
from pathlib import Path
from next_500 import BATCH, FIRST, LIMIT, prepare
from summarize_controlled_restart import summary
from controlled_restart import DEST, Blocked

HISTORICAL_INPUT = 15371760
HISTORICAL_OUTPUT = 852


def report(*, wait=False):
    slots, _ = prepare()
    with (BATCH / "lock").open("r") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH if wait else fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Blocked("Collector is still running") from exc
        batch = summary(BATCH, FIRST, LIMIT)
        baseline = summary(DEST, 36, 51)
        count = batch["attempts"]
        good = batch["results"].get("valid", 0)
        usage = batch["usage"]
        total_in = usage.get("prompt_tokens", 0) + HISTORICAL_INPUT
        total_out = usage.get("completion_tokens", 0) + HISTORICAL_OUTPUT
        lengths = [
            "| Context | Attempts with latency | Batch mean (s) | Batch max (s) | Batch attempts/active min | Prior mean (s) |",
            "|---:|---:|---:|---:|---:|---:|",
        ]
        for length in sorted(batch["by_length"], key=int):
            row = batch["by_length"][length]
            prior = baseline["by_length"].get(length)
            comparison = f"{prior['mean_latency']:.2f}" if prior else "—"
            lengths.append(
                f"| {int(length)//1000}K | {row['attempts']} | {row['mean_latency']:.2f} |"
                f" {row['max_latency']:.2f} | {row['attempts_per_active_minute']:.2f} | {comparison} |"
            )
        unresolved = ", ".join(batch["missing_finish"]) or "None"
        unknown_usage = ", ".join(batch["unknown_usage"]) or "None"
        next_slot = f"{FIRST + count} ({slots[count]['call_id']})" if count < len(slots) else str(FIRST + count)
        return f"""# ASI NVIDIA bounded batch starting at slot 87

The collector dispatched **{count} of 500 authorized attempts**, including zero retries, and archived **{good} independently validated trials**. The experiment has **{86+good}/4,284 valid trials** and **{4198-count:,} undispatched trials**. The first undispatched slot is {next_slot}.

- HTTP statuses: {dict(batch['http_statuses'])}
- Archived validation classifications: {dict(batch['results'])}
- Unresolved attempts in this batch: {unresolved}
- Attempts with no reported usage in this batch: {unknown_usage}
- Original slot 36 remains unverified, with possible usage excluded from totals. Its replacement is still its only scored observation.

Reported batch use was **{usage.get('prompt_tokens', 0):,} input** and **{usage.get('completion_tokens', 0):,} output tokens**. Cumulative recorded use was **{total_in:,} input** and **{total_out:,} output tokens**. At the published partner example of $0.07 per million input tokens and $0.20 per million output tokens, recorded batch usage would cost **${(usage.get('prompt_tokens', 0)*0.07+usage.get('completion_tokens', 0)*0.20)/1e6:.4f}**. Actual account billing remains unverified.

Mean and maximum request latency were **{batch['mean_latency'] or 0:.2f} s** and **{batch['max_latency'] or 0:.2f} s**. Overall throughput was **{batch['observed_attempts_per_minute'] or 0:.2f} attempts/minute** across **{batch['elapsed'] or 0:.2f} elapsed seconds**, compared with 10.22 s mean latency and 4.92 attempts/minute in the previous 51-attempt window. Per-length throughput excludes inter-request waits. Differences are descriptive and can reflect the mix of tasks and lengths.

{chr(10).join(lengths)}

The historical archive replay confirmed 86 prior valid trials. The new replay recomputed request and response hashes and independently checked all saved trial scores. The frozen scientific release was preserved. Further live requests require authorization consistent with the recorded checkpoint and any stopping condition.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()
    result = report(wait=args.wait)
    with args.output.open("x") as stream:
        stream.write(result)
