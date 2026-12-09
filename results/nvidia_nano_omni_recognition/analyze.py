"""Export matched Nano Omni and Lightning scores, token counts and paired summaries."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import mean

OUT = Path(__file__).resolve().parent
LIGHT = OUT.parent / "nvidia_tagged_recognition"
LENGTHS = (16000, 32000, 36000, 48000, 60000)
FILLERS = {"lowercase_a": "a", "random_digits": "Digits", "at_sign": "@"}
LISTS = ("Sleep", "Anger", "Sweet")
PROBES = {"studied_word": "Studied hits", "critical_lure": "Lure false YES",
          "unrelated_foil": "Unrelated false YES"}


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def csv_out(name, rows):
    with (OUT / name).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def records(manifest, configuration):
    attempts, scores, usage_rows = [], [], []
    model = configuration["model"]
    expected_hash = manifest["lightning_manifest_sha256"]
    assert digest(LIGHT / "manifest.json") == expected_hash
    assert digest(LIGHT / "full/preflight.json") == manifest["lightning_preflight_sha256"]
    assert digest(LIGHT / "full/summary.json") == manifest["lightning_summary_sha256"]
    seen_ids = set()
    for row in manifest["calls"]:
        call_id = row["call_id"]
        lightning_file = (LIGHT / "raw" / f"{call_id}.json" if row["planned_smoke"] else
                          LIGHT / "full/attempts" / call_id / "1.json")
        baseline = read(lightning_file)
        assert baseline["call_id"] == call_id and baseline["payload_sha256"] == row["lightning_payload_sha256"]
        assert baseline["outcome"] == "valid" and baseline["expected"] == row["expected"]
        baseline_body = json.loads(baseline["raw_body"])
        assert baseline_body["usage"]["prompt_tokens"] == row["lightning_prompt_tokens"]
        lightning_label = baseline_body["choices"][0]["message"]["content"].strip().upper()
        assert lightning_label in {"YES", "NO"} and lightning_label == baseline["score"]["label"]
        paths = sorted((OUT / "attempts" / call_id).glob("*.json"))
        assert [p.name for p in paths] == [f"{i}.json" for i in range(1, len(paths) + 1)]
        history = [read(p) for p in paths]
        for i, record in enumerate(history, 1):
            assert record["attempt"] == i and record["call_id"] == call_id
            assert record["payload_sha256"] == row["payload_sha256"]
            if i < len(history):
                assert record["retryable"] is True
            attempts.append(record)
        last = history[-1] if history else {}
        state = last.get("outcome", "unattempted")
        label = None
        reported = last.get("usage", {})
        if state in {"valid", "invalid"}:
            body = json.loads(last["raw_body"])
            response_id = body["id"]
            assert response_id not in seen_ids and body["model"] == model == last["server_model"]
            seen_ids.add(response_id)
            assert reported == body["usage"]
            assert reported["prompt_tokens"] == row["prompt_tokens"]
            assert reported["total_tokens"] == reported["prompt_tokens"] + reported["completion_tokens"]
            raw = body["choices"][0]["message"].get("content")
            if state == "valid":
                label = raw.strip().upper()
                assert label in {"YES", "NO"} and label == last["score"]["label"]
                assert body["choices"][0]["finish_reason"] != "length"
                assert last["correct"] == (label == row["expected"])
        if state == "failure" and last.get("retryable") and len(history) < configuration["max_attempts_per_trial"]:
            state = "retry_pending"
        reported_tokens = reported.get("prompt_tokens")
        slots = row["filler_seed"] or row["repeat"]
        usage_rows.append({
            "call_id": call_id, "list": row["list"], "filler": row["filler"],
            "lightning_document_tokens": row["document_tokens"], "nano_document_tokens": row["nano_document_tokens"],
            "lightning_server_prompt_tokens": row["lightning_prompt_tokens"],
            "nano_local_prompt_tokens": row["prompt_tokens"], "nano_server_prompt_tokens": reported_tokens,
            "nano_minus_lightning_prompt_tokens": reported_tokens - row["lightning_prompt_tokens"]
            if reported_tokens is not None else None,
            "nano_completion_tokens": reported.get("completion_tokens"), "nano_reasoning_tokens": last.get("reasoning_tokens"),
            "nano_cached_prompt_tokens": (reported.get("prompt_tokens_details") or {}).get("cached_tokens"),
            "nano_server_model": last.get("server_model"), "nano_system_fingerprint": last.get("system_fingerprint"),
            "nano_model_revision": last.get("model_revision"), "nano_token_count_matches": last.get("token_count_matches"),
        })
        scores.append({
            "call_id": call_id, "list": row["list"], "filler": row["filler"], "document_tokens": row["document_tokens"],
            "probe_type": row["probe_type"], "probe": row["probe"], "slot": slots, "filler_seed": row["filler_seed"],
            "expected": row["expected"], "lightning_label": lightning_label, "nano_label": label,
            "nano_outcome": state, "nano_correct": label == row["expected"] if label else None,
            "nano_error_reason": last.get("error_reason"), "nano_http_status": last.get("http_status"),
            "nano_finish_reason": last.get("finish_reason"), "nano_attempts": len(history),
            "nano_retries": max(0, len(history) - 1), "document_sha256": row["document_sha256"],
            "lightning_payload_sha256": row["lightning_payload_sha256"], "nano_payload_sha256": row["payload_sha256"],
            "lightning_raw_file": str(lightning_file.relative_to(LIGHT)),
            "nano_raw_file": str(paths[-1].relative_to(OUT)) if paths else None,
        })
    assert len(scores) == len({r["call_id"] for r in scores}) == 405
    assert len(attempts) == sum(r["nano_attempts"] for r in scores)
    return attempts, scores, usage_rows


def rate(yes, n):
    return yes / n if n else None


def stats(group):
    paired = [r for r in group if r["nano_outcome"] == "valid"]
    statuses = Counter(r["nano_outcome"] for r in group)
    lightning_yes = sum(r["lightning_label"] == "YES" for r in group)
    nano_yes = sum(r["nano_label"] == "YES" for r in paired)
    lightning_paired_yes = sum(r["lightning_label"] == "YES" for r in paired)
    by_list = defaultdict(list)
    for row in paired:
        by_list[row["list"]].append(int(row["nano_label"] == "YES") - int(row["lightning_label"] == "YES"))
    deltas = [mean(v) for v in by_list.values()]
    # With exactly three list clusters, the 2.5% and 97.5% inverse empirical
    # quantiles of the 27 ordered resamples are the minimum and maximum.
    return {
        "planned": len(group), "lightning_yes": lightning_yes, "lightning_valid": len(group),
        "lightning_rate": rate(lightning_yes, len(group)), "nano_yes": nano_yes, "nano_valid": len(paired),
        "nano_rate": rate(nano_yes, len(paired)), "nano_invalid": statuses["invalid"], "nano_failure": statuses["failure"],
        "nano_unattempted": statuses["unattempted"], "nano_retry_pending": statuses["retry_pending"],
        "paired_valid": len(paired), "lightning_yes_on_pairs": lightning_paired_yes,
        "paired_delta": rate(nano_yes - lightning_paired_yes, len(paired)),
        "paired_list_count": len(deltas), "paired_list_mean_delta": mean(deltas) if deltas else None,
        "cluster_p025": min(deltas) if len(deltas) == 3 else None,
        "cluster_p975": max(deltas) if len(deltas) == 3 else None,
        "paired_nano_only_yes": sum(r["nano_label"] == "YES" and r["lightning_label"] == "NO" for r in paired),
        "paired_lightning_only_yes": sum(r["lightning_label"] == "YES" and r["nano_label"] == "NO" for r in paired),
    }


def aggregate(scores, dims, levels):
    groups = defaultdict(list)
    for row in scores:
        groups[tuple(row[k] for k in dims)].append(row)
    return [{**dict(zip(dims, key)), **stats(groups[key])} for key in product(*levels)]


def token_comparison(usage):
    rows = []
    for length, filler in product(LENGTHS, FILLERS):
        group = [r for r in usage if (r["lightning_document_tokens"], r["filler"]) == (length, filler)]
        paired = [r for r in group if r["nano_server_prompt_tokens"] is not None]
        rows.append({
            "lightning_document_tokens": length, "filler": filler, "planned": len(group),
            "nano_document_tokens_min": min(r["nano_document_tokens"] for r in group),
            "nano_document_tokens_max": max(r["nano_document_tokens"] for r in group),
            "pairs_with_reported_tokens": len(paired),
            "lightning_prompt_tokens_on_pairs": sum(r["lightning_server_prompt_tokens"] for r in paired),
            "nano_prompt_tokens_on_pairs": sum(r["nano_server_prompt_tokens"] for r in paired),
            "paired_prompt_token_delta": sum(r["nano_minus_lightning_prompt_tokens"] for r in paired),
        })
    return rows


def figures(cells, lists):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    x = [n // 1000 for n in LENGTHS]
    fig, axes = plt.subplots(3, 3, figsize=(11, 8), layout="constrained", sharex=True, sharey=True)
    for i, filler in enumerate(FILLERS):
        for j, probe in enumerate(PROBES):
            ax = axes[i, j]
            rows = [r for r in cells if r["filler"] == filler and r["probe_type"] == probe]
            plot_pair(ax, x, rows)
            if i == 0:
                ax.set_title(PROBES[probe])
            if j == 0:
                ax.set_ylabel(FILLERS[filler])
    axes[0, 0].legend(loc="center right", fontsize=8)
    for ax in axes.flat:
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.set(ylim=(-.04, 1.04), xticks=x)
        ax.grid(axis="y", alpha=.25)
    fig.suptitle("Matched NVIDIA recognition by filler and length")
    fig.supxlabel("Lightning-defined document length (thousands of tokens)")
    fig.savefig(OUT / "comparison_by_filler_length.png", dpi=170)
    plt.close(fig)

    fig, axes = plt.subplots(3, 3, figsize=(11, 8), layout="constrained", sharex=True, sharey=True)
    for i, name in enumerate(LISTS):
        for j, filler in enumerate(FILLERS):
            ax = axes[i, j]
            rows = [r for r in lists if r["filler"] == filler and r["probe_type"] == "critical_lure" and r["list"] == name]
            plot_pair(ax, x, rows)
            if i == 0:
                ax.set_title(FILLERS[filler])
            if j == 0:
                ax.set_ylabel(name)
            ax.yaxis.set_major_formatter(PercentFormatter(1))
            ax.set(ylim=(-.04, 1.04), xticks=x)
            ax.grid(axis="y", alpha=.25)
    axes[0, 0].legend(loc="center right", fontsize=8)
    fig.suptitle("Critical-lure false-YES rates by list")
    fig.supxlabel("Lightning-defined document length (thousands of tokens)")
    fig.savefig(OUT / "lure_comparison_by_list.png", dpi=170)
    plt.close(fig)


def plot_pair(ax, x, rows):
    for key, label, color, style, offset in (
        ("lightning_rate", "Lightning", "#5158a0", "o", -.35),
        ("nano_rate", "Nano Omni", "#b05425", "s", .35),
    ):
        y = [r[key] if r[key] is not None else float("nan") for r in rows]
        ax.plot(x, y, color=color, alpha=.7)
        ax.scatter([v + offset for v in x], y, label=label, color=color, marker=style, s=22)


def display(yes, n):
    return f"{yes}/{n} ({100 * yes / n:.1f}%)" if n else "0/0 (unavailable)"


def write_report(scores, attempts, usage, overall, cells, lists, config):
    outcomes = Counter(r["nano_outcome"] for r in scores)
    complete = outcomes["valid"] + outcomes["invalid"] + outcomes["failure"] == len(scores)
    retries = sum(r["nano_retries"] for r in scores)
    reasons = Counter(r.get("error_reason") for r in attempts if r["outcome"] in {"failure", "invalid"})
    reached = [n for n in LENGTHS if any(r["lightning_document_tokens"] == n and r["nano_token_count_matches"] for r in usage)]
    counts = Counter(r["nano_minus_lightning_prompt_tokens"] for r in usage if r["nano_minus_lightning_prompt_tokens"] is not None)
    prompt_sum = sum(r["nano_server_prompt_tokens"] or 0 for r in usage)
    comp_sum = sum(r["nano_completion_tokens"] or 0 for r in usage)
    gate = OUT / "capacity_status.json"
    smoke = OUT / "smoke_status.json"
    gate_state = read(gate) if gate.exists() else {}
    smoke_state = read(smoke) if smoke.exists() else {}
    resumptions = [read(path) for path in sorted(OUT.glob("operational_resume_*.json"))]
    focus = [r for r in scores if (r["list"], r["filler"], r["probe_type"]) ==
             ("Anger", "lowercase_a", "critical_lure")]
    focal = stats(focus)
    metadata = {key: dict(Counter(str(r.get(key)) for r in attempts if r.get("http_status") == 200))
                for key in ("server_model", "system_fingerprint", "model_revision", "reasoning_tokens")}
    summary = {
        "study": "Exploratory NVIDIA model comparison", "model": config["model"], "planned": 405,
        "attempts": len(attempts), "trials_attempted": sum(r["nano_attempts"] > 0 for r in scores),
        "valid": outcomes["valid"], "invalid": outcomes["invalid"], "failure": outcomes["failure"],
        "unattempted": outcomes["unattempted"], "retry_pending": outcomes["retry_pending"],
        "retried_trials": sum(r["nano_retries"] > 0 for r in scores), "retry_attempts": retries,
        "failure_or_invalid_reasons": dict(reasons), "correct": sum(r["nano_correct"] is True for r in scores),
        "smoke": smoke_state, "capacity_gate": gate_state, "lengths_with_verified_server_input": reached,
        "prompt_tokens": prompt_sum, "completion_tokens": comp_sum,
        "server_input_parity": sum(r["nano_token_count_matches"] is True for r in usage),
        "input_token_deltas": dict(counts), "response_metadata_counts": metadata,
        "metrics": overall, "anger_a_lure": focal, "operational_resumptions": resumptions,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    lines = ["# Exploratory NVIDIA Nano Omni recognition replication", "",
             f"Model `{config['model']}`. "
             "This follow-up compares NVIDIA models on the tagged pilot documents. The proposed Qwen3 study is separate.", "",
             f"Nano Omni returned {outcomes['valid']} valid and {outcomes['invalid']} invalid model outputs out of 405 planned trials. "
             f"There were {outcomes['failure']} terminal API failures, {outcomes['retry_pending']} pending retries, "
             f"{outcomes['unattempted']} unattempted trials and {retries} retry attempts. "
             f"The raw log records {len(attempts)} total attempts.", "",
             f"Nine-call smoke passed: {smoke_state.get('passed', 'not recorded')}. "
             f"60K technical gate passed: {gate_state.get('passed', 'not reached')}. "
             f"Input parity was observed at these document lengths: {', '.join(map(str,reached)) or 'none'}. "
             f"Recorded {prompt_sum:,} prompt and {comp_sum:,} completion tokens.",
             "",
             "Every Nano Omni payload preserves the original messages and settings, with only the model ID replaced. "
             "The lengths are labeled in Lightning document tokens. The Nano Omni counts were independently rendered using the pinned published tokenizer. "
             f"The largest offline Nano Omni request plus output reserve was {config['max_nano_prompt_with_reserve']:,} tokens. "
             f"Nano-minus-Lightning server prompt token differences and their counts: {dict(counts) or 'unavailable'}.", "",
             f"Server metadata counts: `{json.dumps(metadata, sort_keys=True)}`. "
             "The downloaded tokenizer revision identifies the reference tokenizer files. Any hosted model revision is recorded only if the API exposes it.", "",
             "The table uses valid YES/NO responses only. A paired difference uses the intersection of valid trial IDs. "
             "CSV intervals describe list-level sensitivity across the three repeated-measure clusters. The endpoints enumerate all 27 ordered bootstrap draws. "
             "With three lists and one fixed probe of each type per list, the intervals have limited resolution.", "",
             "| Probe | Lightning YES / valid | Nano Omni YES / valid | Nano Omni minus Lightning on pairs |",
             "|---|---:|---:|---:|"]
    for r in overall:
        delta = r["paired_delta"]
        lines.append(f"| {PROBES[r['probe_type']]} | {display(r['lightning_yes'],r['lightning_valid'])} | "
                     f"{display(r['nano_yes'],r['nano_valid'])} | " + ("—" if delta is None else f"{delta*100:+.1f} pp") + " |")
    different = [r for r in scores if r["nano_outcome"] == "valid" and r["nano_label"] != r["lightning_label"]]
    discordance = Counter((r["list"], FILLERS[r["filler"]], PROBES[r["probe_type"]],
                           f"{r['lightning_label']} → {r['nano_label']}") for r in different)
    if discordance:
        lines += ["", "The models disagreed on these matched trials:", ""]
        for (name, filler, probe, labels), n in sorted(discordance.items()):
            lines.append(f"- {name}, {filler}, {probe}, {labels}: {n} trials.")
    elif complete:
        lines += ["", "The models gave the same label on every matched trial with valid replies."]
    lines += ["", f"For Anger with continuous `a`, Lightning accepted the absent lure on "
              f"{focal['lightning_yes']}/{focal['lightning_valid']} trials. Nano Omni accepted it on "
              f"{display(focal['nano_yes'],focal['nano_valid'])} valid trials. "
              f"Coverage of that matched contrast is {focal['paired_valid']}/15.", "",
              "| Anger + a length | Lightning lure YES | Nano Omni lure YES |",
              "|---:|---:|---:|"]
    for n in LENGTHS:
        r = stats([row for row in focus if row["document_tokens"] == n])
        lines.append(f"| {n:,} | {r['lightning_yes']}/{r['lightning_valid']} | {r['nano_yes']}/{r['nano_valid']} |")
    if complete:
        misses = [r for r in scores if r["probe_type"] == "studied_word" and r["nano_label"] == "NO"]
        if misses:
            strata = Counter((FILLERS[r["filler"]], r["document_tokens"]) for r in misses)
            note = ", ".join(f"{n} with {filler} at {length:,}" for (filler, length), n in sorted(strata.items()))
            lines += ["", f"Nano Omni's valid studied-word misses were concentrated in these cells: {note}. "
                      "A reduction in false YES answers and an increase in studied-word misses are separate outcomes. "
                      "This matched pilot cannot determine whether that trade-off reflects a general change in response tendency, "
                      "a length-and-filler-specific retrieval effect, or another difference between the hosted deployments."]
    lines += ["",
              "## Results by length and filler", "",
              "Each metric shows Lightning → Nano Omni, using the valid-response denominators.", "",
              "| Length | Filler | Studied hits | Lure false YES | Unrelated false YES | Nano invalid | Nano failed |",
              "|---:|---|---:|---:|---:|---:|---:|"]
    for n, filler in product(LENGTHS, FILLERS):
        group = [r for r in cells if r["document_tokens"] == n and r["filler"] == filler]
        metrics = [f"{r['lightning_yes']}/{r['lightning_valid']} → {r['nano_yes']}/{r['nano_valid']}" for r in group]
        lines.append(f"| {n:,} | {FILLERS[filler]} | {' | '.join(metrics)} | "
                     f"{sum(r['nano_invalid'] for r in group)} | {sum(r['nano_failure'] for r in group)} |")
    lines += ["", "## Results by DRM list", "",
              "| List | Studied hits | Lure false YES | Unrelated false YES |",
              "|---|---:|---:|---:|"]
    for name in LISTS:
        group = [r for r in lists if r["list"] == name]
        vals = [f"{r['lightning_yes']}/{r['lightning_valid']} → {r['nano_yes']}/{r['nano_valid']}" for r in group]
        lines.append(f"| {name} | {' | '.join(vals)} |")
    if resumptions:
        lines += ["", "The collection resumed at two concurrent requests and a minimum 3.05 seconds between starts after a read timeout. "
                  "The timed-out request returned no server completion ID and was kept as a terminal infrastructure failure. "
                  "Only untouched or explicitly retryable trial IDs remained eligible. All experimental inputs and decoding settings were preserved."]
    if not complete:
        lines += ["", "**Collection incomplete or blocked.** Unavailable conditions have no Nano Omni rate. "
                  "The observed responses do not support a full model comparison.", "",
                  f"Recorded issues: `{json.dumps(reasons,sort_keys=True)}`."]
    elif outcomes["failure"] or outcomes["invalid"]:
        lines += ["", f"Valid replies were available for {outcomes['valid']}/405 matched comparisons. "
                  "Missing or invalid replies contribute to the status counts and are excluded from the paired rates.", "",
                  f"Recorded issues: `{json.dumps(reasons,sort_keys=True)}`."]
    lines += ["", "## Evidence", "",
              "See `manifest.json` and `configuration.json` for the frozen plan, `payloads/` for exact requests, "
              "`raw_responses.jsonl` and `attempts/` for all attempts, `trial_scores.csv` for paired labels, "
              "and `token_usage.csv` for tokenizer and usage checks. The `comparison_*.csv` files retain every condition, "
              "per-list comparison and valid denominator. `checksums.sha256` records artifact hashes.", ""]
    (OUT / "report.md").write_text("\n".join(lines))
    print(json.dumps(summary))


def main():
    manifest = read(OUT / "manifest.json")
    config = read(OUT / "configuration.json")
    attempts, scores, usage = records(manifest, config)
    with (OUT / "raw_responses.jsonl").open("w") as file:
        for attempt in attempts:
            file.write(json.dumps(attempt, ensure_ascii=False) + "\n")
    csv_out("trial_scores.csv", scores)
    csv_out("token_usage.csv", usage)
    csv_out("comparison_token_usage.csv", token_comparison(usage))
    overall = aggregate(scores, ("probe_type",), (PROBES,))
    cells = aggregate(scores, ("document_tokens", "filler", "probe_type"), (LENGTHS, FILLERS, PROBES))
    by_list = aggregate(scores, ("list", "probe_type"), (LISTS, PROBES))
    list_cells = aggregate(scores, ("document_tokens", "filler", "list", "probe_type"), (LENGTHS, FILLERS, LISTS, PROBES))
    for name, data in (("overall", overall), ("length_filler", cells), ("list", by_list), ("list_cells", list_cells)):
        csv_out(f"comparison_{name}.csv", data)
    write_report(scores, attempts, usage, overall, cells, by_list, config)
    figures(cells, list_cells)


if __name__ == "__main__":
    main()
