"""Recount frozen Lightning responses offline. Run with Python and matplotlib."""
import csv
import hashlib
import itertools
import json
import re
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
RESULTS = OUT.parent
AUDIT = ROOT / "docs/phoebe_asi_results_audit_2026-11-13/evidence/recount.json"
COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
SWEEP = Path("output/nvidia_length_sweep_2026-11-08")
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
SHORT = (16000, 32000, 36000, 48000, 60000)
LONG = (128000, 256000, 384000, 512000, 768000)
LISTS = ("Sleep", "Anger", "Sweet")
TYPES = ("studied_word", "critical_lure", "unrelated_foil")
FOILS = dict(zip(LISTS, ("mayor", "pizza", "naval")))
SEEDS = (1, 2, 3)


def read(path):
    return json.loads(path.read_bytes())


def frozen(path):
    return subprocess.check_output(["git", "show", f"{COMMIT}:{path}"], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data.encode()).hexdigest()


def document(payload):
    return payload["messages"][1]["content"].split(
        "\nSTUDY_DOCUMENT_START\n", 1
    )[1].split("\nSTUDY_DOCUMENT_END\n", 1)[0]


def csvout(name, fields, rows):
    with (OUT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields)
        writer.writeheader()
        writer.writerows(rows)


def key(row):
    return row["document_tokens"], row["list"], row["filler_seed"]


def collect(words):
    trials, failures = [], []
    seen_responses = set()

    def record(row, body, doc, source):
        length, name, seed = key(row)
        task = row.get("probe_type") or "recall"
        sha = row["document_sha256"]
        assert digest(doc) == sha
        assert re.findall(r"<word>([a-z]+)</word>", doc) == words[name]
        gaps = re.split(r"<word>[a-z]+</word>", doc)
        assert len(gaps) == 16 and all(re.fullmatch(r"[0-9]+", g.strip()) for g in gaps)
        assert seed in SEEDS and body["model"] == MODEL and body["id"] not in seen_responses
        seen_responses.add(body["id"])
        choice = body["choices"][0]
        assert choice["finish_reason"] == "stop"
        assert body["usage"]["prompt_tokens"] == row["prompt_tokens"]
        raw = choice["message"]["content"]
        if task == "recall":
            score = len({entry.strip().lower() for entry in raw.split(",")} & set(words[name]))
        else:
            label = raw.strip().upper()
            assert label in ("YES", "NO")
            assert row["probe"] == dict(zip(TYPES, (words[name][7], name.lower(), FOILS[name])))[task]
            assert row["expected"] == ("YES" if task == TYPES[0] else "NO")
            score = int(label == "YES")
        trials.append(dict(document_tokens=length, list=name, filler_seed=seed,
                           document_sha256=sha, task=task, probe=row.get("probe"),
                           value=score, raw_response=raw, call_id=row["call_id"],
                           source=source, response_id=body["id"]))

    def failure(row, task, attempt, reason, source):
        length, name, seed = key(row)
        failures.append(dict(document_tokens=length, list=name, filler_seed=seed, task=task,
                             call_id=row["call_id"], attempt=attempt, reason=reason, source=source))

    archive = json.loads(frozen(SWEEP / "results.json"))
    short_rows = [r for r in archive if r["condition"] == "numeric"]
    event_sources = {Path(r.get("source_result_file", str(SWEEP / "results.json"))).parent
                     for r in short_rows}
    requests, responses = {}, {}
    for folder in sorted(event_sources):
        for line in frozen(folder / "events.jsonl").splitlines():
            event = json.loads(line)
            if event["condition"] != "numeric":
                continue
            ident = folder, event["list"], event["context_length"], event["filler_seed"], event["attempt"]
            if event["type"] == "request":
                requests[ident] = event
            elif event["type"] == "result":
                responses[ident] = event["response"]
            else:
                row = {**event, "document_tokens": event["context_length"]}
                failure(row, "recall", event["attempt"], f"HTTP {event['status']}",
                        f"{COMMIT}:{folder / 'events.jsonl'}")
    for r in short_rows:
        source = Path(r.get("source_result_file", str(SWEEP / "results.json")))
        ident = source.parent, r["list"], r["context_length"], r["filler_seed"], r["attempt"]
        request = requests[ident]
        assert responses[ident] == r["response"]
        material = json.loads(frozen(source.parent / r["material"]))
        payload = request["payload"]
        assert digest(json.dumps(payload, sort_keys=True)) == r["payload_sha256"] == request["payload_sha256"]
        doc = document(payload)
        assert doc == material["document"]
        assert r["filler_seed"] == r["repeat_id"] == request["filler_seed"]
        assert r["actual_document_tokens"] == r["context_length"] == request["context_length"]
        assert r["raw_response"] == r["response"]["choices"][0]["message"]["content"]
        row = {**r, "document_tokens": r["actual_document_tokens"],
               "document_sha256": material["document_sha256"], "prompt_tokens": r["local_full_request_tokens"]}
        record(row, r["response"], doc, f"{COMMIT}:{source}")

        recall_template = {**payload, "messages": [payload["messages"][0], {
            **payload["messages"][1], "content": payload["messages"][1]["content"].replace(doc, "{document}", 1)
        }]}

    short = RESULTS / "nvidia_tagged_recognition"
    for folder in [short, RESULTS / "nvidia_128k_matched_recall_recognition",
                   *(RESULTS / "nvidia_extended_context_2026_11" / str(n) for n in LONG[1:])]:
        manifest = read(folder / "manifest.json")
        is_short = folder == short
        if is_short:
            manifest = manifest["calls"]
        else:
            config = read(folder / "configuration.json")
        for row in manifest:
            if row["filler"] != "random_digits":
                continue
            call = row["call_id"]
            assert row["filler_seed"] == (row["repeat"] or row.get("seed_slot"))
            attempt_root = folder / "full" if is_short else folder
            paths = list((attempt_root / "attempts" / call).glob("*.json"))
            smoke = folder / "raw" / (call + ".json")
            if is_short and smoke.exists():
                paths.append(smoke)
            successes = []
            for path in sorted(paths):
                attempt = read(path)
                fields = ("call_id", "filler", "list", "document_tokens", "repeat", "filler_seed",
                          "document_sha256", "payload_sha256", "probe_type", "probe", "expected")
                assert all(attempt.get(f) == row.get(f) for f in fields), path
                source = str(path.relative_to(ROOT))
                if attempt.get("http_status") == 200:
                    successes.append((json.loads(attempt["raw_body"]), source))
                else:
                    failure(row, row.get("probe_type") or "recall", attempt["attempt"],
                            attempt.get("error_type") or attempt.get("error_reason")
                            or f"HTTP {attempt['http_status']}", source)
            if not successes:
                continue
            assert len(successes) == 1, call
            if is_short:
                payload = read(attempt_root / "payloads" / (row["payload_sha256"] + ".json"))
                assert digest(json.dumps(payload, sort_keys=True)) == row["payload_sha256"]
                doc = document(payload)
                assert doc == json.loads(frozen(row["material"]))["document"]
            else:
                doc = (folder / row["document_path"]).read_bytes().decode()
                if row["task"] == "recall":
                    sys_msg, user_msg = recall_template["messages"]
                    payload = {**recall_template, "messages": [sys_msg, {
                        **user_msg, "content": user_msg["content"].format(document=doc)
                    }]}
                else:
                    prompt = config["recognition_prompt"]
                    payload = {**config["recognition_decoding"], "model": config["model"],
                               "messages": [{"role": "system", "content": prompt["system"]},
                                            {"role": "user", "content": prompt["user"].format(
                                                document=doc, probe=row["probe"])}]}
                assert digest(json.dumps(payload, sort_keys=True)) == row["payload_sha256"]
            body, source = successes[0]
            record(row, body, doc, source)
    return trials, failures


def match(trials):
    groups = defaultdict(dict)
    for row in trials:
        group = groups[key(row)]
        assert row["task"] not in group
        group[row["task"]] = row
    unmatched = []
    verified = {}
    for condition in itertools.product(SHORT + LONG, LISTS, SEEDS):
        group = groups.pop(condition, {})
        hashes = {row["document_sha256"] for row in group.values()}
        missing = set(("recall", *TYPES)) - set(group)
        if missing or len(hashes) != 1:
            unmatched.append(dict(zip(("document_tokens", "list", "filler_seed"), condition),
                                  missing_tasks=" ".join(sorted(missing)), hashes=" ".join(sorted(hashes))))
        else:
            verified[condition] = {task: row["value"] for task, row in group.items()}
    for condition, group in groups.items():
        unmatched.append(dict(zip(("document_tokens", "list", "filler_seed"), condition),
                              missing_tasks="unexpected condition",
                              hashes=" ".join(sorted({row["document_sha256"] for row in group.values()}))))
    return verified, unmatched


def summarize(verified, failures):
    audit = read(AUDIT)
    metrics = ("recall", *TYPES)
    summary = []
    for length in SHORT + LONG:
        subset = [scores for condition, scores in verified.items() if condition[0] == length]
        stage = audit["stages"].get(str(length))
        if stage:
            pooled = {"recall": (round(stage["recall_mean"] * stage["recall_n"]), stage["recall_n"])}
        else:
            short_recall = audit["historical_matched_recall"][str(length)]
            pooled = {"recall": (short_recall["words"], short_recall["n"])}
        for probe in TYPES:
            counts = (stage["counts"] if stage else
                      Counter({probe + "_yes": sum(
                          cell.get(probe + "_yes", 0)
                          for k, cell in audit["lightning"]["strata"].items()
                          if int(k.split("/")[1]) == length), probe + "_valid": 27}))
            pooled[probe] = counts[probe + "_yes"], counts[probe + "_valid"]
        row = dict(document_tokens=length, valid_recall=len(subset), valid_recognition=3 * len(subset),
                   failed_attempts=sum(r["document_tokens"] == length for r in failures),
                   terminal_failures=sum(r["document_tokens"] == length and not r["recovered"] for r in failures))
        for metric in metrics:
            total = sum(s[metric] for s in subset)
            combined_total, combined_n = pooled[metric]
            row[metric] = f"{total}/{len(subset)}"
            row[f"combined_{metric}"] = f"{combined_total}/{combined_n}"
        summary.append(row)
    return summary


def figures(verified, summary):
    colors = ("#0072B2", "#B34E00", "#008465")
    markers = ("o", "s", "^")
    lengths = SHORT + LONG
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": "#243448", "text.color": "#243448"})
    for recognition in (False, True):
        metrics = TYPES if recognition else ("recall",)
        fig, axs = plt.subplots(len(metrics), 1, sharex=True, squeeze=False,
                                figsize=(8.2, 7.4 if recognition else 4.0))
        for ax, metric in zip(axs[:, 0], metrics):
            for i, name in enumerate(LISTS):
                if recognition:
                    xs = [n * (1 + .024 * (i - 1)) for n in lengths]
                    ys = [sum(verified[n, name, s][metric] for s in SEEDS) / 3 for n in lengths]
                    ax.scatter(xs, ys, color=colors[i], marker="s", s=21, label=name, zorder=3)
                    continue
                for j, seed in enumerate(SEEDS):
                    xs = [n * (1 + .012 * (3 * (i - 1) + j - 1)) for n in lengths]
                    ys = [verified[n, name, seed][metric] for n in lengths]
                    ax.scatter(xs, ys, color=colors[i], marker=markers[j], s=21, alpha=.88,
                               label=name if j == 1 else None, zorder=3)
            means = [float(Fraction(row[metric])) for row in summary]
            expected = [sum(verified[n, name, seed][metric] for name in LISTS for seed in SEEDS) / 9
                        for n in lengths]
            assert means == expected
            ax.plot(lengths, means, color="#172536", linewidth=1.35, marker="D", markersize=3.4,
                    label="Overall mean", zorder=2)
            ax.set_xscale("log")
            ax.set_xticks(lengths, [f"{x//1000}K" for x in lengths], rotation=35, ha="right")
            ax.minorticks_off()
            ax.grid(axis="y", color="#e2e7ed", linewidth=.75)
            ax.set_axisbelow(True)
            if recognition:
                ax.set_ylim(-.1, 1.1)
                ax.set_yticks([0, 1/3, 2/3, 1])
                ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
                ax.set_title({"studied_word": "Studied word · hit rate",
                              "critical_lure": "Critical lure · false-YES rate",
                              "unrelated_foil": "Unrelated foil · false-YES rate"}[metric],
                             loc="left", fontsize=10, fontweight="bold")
            else:
                ax.set_ylim(0, 15.8)
                ax.set_yticks(range(0, 16, 3))
                ax.set_ylabel("Correctly recalled studied words (out of 15)")
        axs[-1, 0].set_xlabel("Study-document tokens (log scale)")
        title = "Recognition with seeded random digits" if recognition else "Recall with seeded random digits"
        fig.suptitle(title, x=.12, ha="left", fontsize=15, fontweight="bold", y=.99)
        handles, labels = axs[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(.113, .95 if recognition else .91),
                   frameon=False, ncol=4)
        note = ("Colored points show each list’s YES rate across seeds 1–3."
                if recognition else "Within each list, circle, square and triangle show seeds 1, 2 and 3.")
        fig.text(.12, .023, note + " Points are offset horizontally for visibility.", fontsize=8)
        fig.subplots_adjust(top=.86 if recognition else .80, bottom=.14 if recognition else .24,
                            left=.12, right=.97, hspace=.53)
        stem = "recognition_by_length" if recognition else "recall_by_length"
        fig.savefig(OUT / f"{stem}.pdf")
        fig.savefig(OUT / f"{stem}.png", dpi=300)
        plt.close(fig)


def main():
    words = defaultdict(list)
    with (ROOT / "data/v1.0/appendix_a.csv").open() as handle:
        for row in csv.DictReader(handle):
            words[row["list"]].append(row["word"])
    assert all(len(words[name]) == 15 for name in LISTS)
    trials, failures = collect(words)
    trials.sort(key=lambda r: (*key(r), r["task"]))
    verified, unmatched = match(trials)
    csvout("trial_scores.csv", list(trials[0]), trials)
    csvout("unmatched_conditions.csv", ["document_tokens", "list", "filler_seed", "missing_tasks", "hashes"],
           unmatched)
    for row in failures:
        row["recovered"] = any(t["call_id"] == row["call_id"] and t["task"] == row["task"] for t in trials)
    csvout("failed_attempts.csv", list(failures[0]), failures)
    assert not unmatched, "See unmatched_conditions.csv for conditions requiring review."
    summary = summarize(verified, failures)
    csvout("summary_by_length.csv", list(summary[0]), summary)
    figures(verified, summary)


if __name__ == "__main__":
    main()
