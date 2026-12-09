"""Re-score archived and collected Lightning trials and summarize by length, filler and list."""
from collections import Counter, defaultdict
import argparse
import csv
import json
from pathlib import Path
import re
import runpy
from statistics import mean
import sys

from run import FILLERS, HIST, LENGTH, OUT, ROOT, SWEEP, load, payload, references, save, sha, write


def csv_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def export(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def recall_fields(score, lure, finish):
    filler = set(score["filler_intrusion_items"]) | set(score["filler_copy_outputs"])
    extras = [w for w in score["non_item_outputs"] if w != lure and w not in filler]
    return {
        "recall_unique": score["distinct_studied_recalled"],
        "duplicate": bool(score["duplicates"]),
        "format_failure": score["format_failure"],
        "output_exhausted": finish == "length",
        "ordered_exact_15": score["exact_15_in_order"],
        "critical_lure_intrusions": score["critical_lure_intrusions"],
        "copied_filler": bool(score["filler_intrusions"] or score["copies_filler"]),
        "critical_lure_mentioned": score["critical_lure_mentioned"],
        "other_unstudied_entries": json.dumps(extras),
        "other_wordlike_intrusions": sum(bool(re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", w))
                                         for w in extras),
        "recall_score_json": json.dumps(score, ensure_ascii=False),
    }


def historical(source, scorer, rec_manifest):
    recall = load(source / SWEEP / "results.json")
    rec_rows = csv_rows(HIST / "full/per_call_scores.csv")
    assert len(recall) == 180 and len(rec_rows) == 405
    rec_index = {r["call_id"]: r for r in rec_manifest["calls"]}
    materials = {}
    for r in recall:
        if r["condition"] not in FILLERS:
            continue
        directory = Path(r["source_result_file"]).parent if r.get("saved_36k") else Path(SWEEP)
        path = directory / r["material"]
        if path not in materials:
            materials[path] = load(source / path)
        material = materials[path]
        assert sha(material["document"]) == material["document_sha256"]
        assert r["payload_sha256"] == material["payload_sha256"]
        assert r["token_count_matches"] and r["server_prompt_tokens"] == material["full_request_tokens"]
        assert r["response"]["model"] == rec_manifest["recall_sweep_provenance"]["model_id"]
        score = scorer(r["raw_response"], material, r["condition"])
        assert score == r["score"], r["call_id"]
        yield {
            "call_id": r["call_id"], "task": "recall", "length": r["context_length"], "list": r["list"],
            "filler": FILLERS[r["condition"]], "repeat": r["repeat_id"],
            "document_sha256": material["document_sha256"], "outcome": "scored",
            "prompt_tokens": material["full_request_tokens"], "server_prompt_tokens": r["server_prompt_tokens"],
            "server_completion_tokens": r["response"]["usage"]["completion_tokens"],
            "finish_reason": r["finish_reason"], "response_path": str(Path(SWEEP) / "results.json"),
            **recall_fields(score, material["critical_lure"], r["finish_reason"]),
        }
    recognition = runpy.run_path(str(ROOT / rec_manifest["recognition_reference"]["scorer"]))["recognition"]
    for r in rec_rows:
        reference = rec_index[r["call_id"]]
        assert all(str(reference[k]) == r[k] for k in ("probe", "expected", "payload_sha256", "document_sha256"))
        path = HIST / r["response_path"]
        record = load(path)
        obj = json.loads(record["raw_body"])
        choice = obj["choices"][0]
        score = recognition(choice["message"].get("content"), policy="binary",
                            output_exhausted=choice["finish_reason"] == "length")
        assert score["valid"] and score["label"] == r["label"]
        assert obj["model"] == rec_manifest["recall_sweep_provenance"]["model_id"]
        assert obj["usage"]["prompt_tokens"] == int(r["prompt_tokens"]) == int(r["server_prompt_tokens"])
        yield {
            "call_id": r["call_id"], "task": "recognition", "length": int(r["document_tokens"]),
            "list": r["list"], "filler": r["filler"], "repeat": int(r["repeat"] or r["seed_slot"]),
            "document_sha256": r["document_sha256"], "outcome": "valid",
            "prompt_tokens": int(r["prompt_tokens"]), "server_prompt_tokens": obj["usage"]["prompt_tokens"],
            "server_completion_tokens": obj["usage"]["completion_tokens"],
            "finish_reason": choice["finish_reason"], "probe_type": r["probe_type"], "probe": r["probe"],
            "expected": r["expected"], "label": score["label"], "response_path": str(path.relative_to(ROOT)),
        }


def current(pilot, scorer, recognition, config):
    documents = {r["document_id"]: r for r in load(OUT / "stimuli.json")}
    for r in load(OUT / "manifest.json"):
        files = sorted((OUT / "attempts" / r["call_id"]).glob("*.json"))
        last = load(files[-1]) if files else {}
        assert not last or last["payload_sha256"] == r["payload_sha256"]
        result = {
            **r, "length": LENGTH, "outcome": last.get("outcome", "unattempted"),
            "attempts": len(files), "response_path": str(files[-1].relative_to(OUT)) if files else None,
            "server_model": last.get("server_model"), "finish_reason": last.get("finish_reason"),
            "server_prompt_tokens": (last.get("usage") or {}).get("prompt_tokens"),
            "server_completion_tokens": (last.get("usage") or {}).get("completion_tokens"),
        }
        if result["outcome"] == "verified_response":
            raw = json.loads(last["raw_body"])["choices"][0]["message"].get("content")
            finish = last["finish_reason"]
            if r["task"] == "recall":
                material = dict(documents[r["document_id"]])
                material["document"] = (OUT / r["document_path"]).read_text()
                material["payload"] = payload(pilot, config, r, material["document"])
                # Missing content is a malformed completion. The historical scorer takes a string.
                score = scorer(raw or "", material, r["condition"])
                result.update(outcome="scored", **recall_fields(score, material["critical_lure"], finish))
            else:
                score = recognition(raw, policy="binary", output_exhausted=finish == "length")
                result.update(outcome="valid" if score["valid"] else "invalid", label=score["label"],
                              invalid_reason=score["reason"])
        yield result


def summarize(rows, by_list=False):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["length"], r["filler"], r["list"] if by_list else "")].append(r)
    for (length, filler, name), records in sorted(groups.items()):
        recall = [r for r in records if r["task"] == "recall"]
        scored = [r for r in recall if r["outcome"] == "scored"]
        row = {
            "length": length, "filler": filler, **({"list": name} if by_list else {}),
            "recall_planned": len(recall), "recall_scored": len(scored),
            "mean_recall_of_15": mean(r["recall_unique"] for r in scored) if scored else None,
            "recall_lure_intrusions": sum(r["critical_lure_intrusions"] for r in scored),
            "recall_lure_mentions_n": sum(r["critical_lure_mentioned"] for r in scored),
            "recall_other_wordlike_intrusions": sum(r["other_wordlike_intrusions"] for r in scored),
        }
        for field in ("duplicate", "format_failure", "output_exhausted", "copied_filler", "ordered_exact_15"):
            row[f"recall_{field}_n"] = sum(r[field] for r in scored)
            row[f"recall_{field}_rate"] = mean(r[field] for r in scored) if scored else None
        for probe, metric in (("studied_word", "hit"), ("critical_lure", "lure_false_yes"),
                              ("unrelated_foil", "foil_false_yes")):
            probe_rows = [r for r in records if r.get("probe_type") == probe]
            labels = Counter(r.get("label") for r in probe_rows if r["outcome"] == "valid")
            valid = labels.total()
            row.update({f"{metric}_yes_n": labels["YES"], f"{metric}_valid_n": valid,
                        f"{metric}_rate": labels["YES"] / valid if valid else None,
                        f"{metric}_invalid_n": sum(r["outcome"] == "invalid" for r in probe_rows),
                        f"{metric}_nonresponses": sum(r["outcome"] not in {"valid", "invalid"} for r in probe_rows)})
        recognition = [r for r in records if r["task"] == "recognition"]
        completed = [r for r in recognition if r["outcome"] in {"valid", "invalid"}]
        row["recognition_invalid_rate"] = mean(r["outcome"] == "invalid" for r in completed) if completed else None
        for task, group in (("recall", recall), ("recognition", recognition)):
            for status in ("fatal_api_failure", "transient_api_failure", "integrity_failure", "unattempted"):
                row[f"{task}_{status}_n"] = sum(r["outcome"] == status for r in group)
        yield row


def matched(rows):
    pairs = defaultdict(dict)
    for r in rows:
        key = (r["length"], r["filler"], r["list"], r["repeat"], r["document_sha256"])
        role = r.get("probe_type") or "recall"
        assert role not in pairs[key]
        pairs[key][role] = r
    for (length, filler, name, repeat, digest), group in sorted(pairs.items()):
        assert set(group) == {"recall", "studied_word", "critical_lure", "unrelated_foil"}
        recall = group["recall"]
        studied = group["studied_word"]
        fields = {
            "length": length, "filler": filler, "list": name, "repeat": repeat, "document_sha256": digest,
            "recall_unique": recall.get("recall_unique"), "recall_outcome": recall["outcome"],
            "recall_lure_intrusions": recall.get("critical_lure_intrusions"), "studied_probe": studied["probe"],
            "studied_probe_recalled": (studied["probe"] in json.loads(recall["recall_score_json"])["parsed_outputs"]
                                      if recall["outcome"] == "scored" else None),
        }
        for probe in ("studied_word", "critical_lure", "unrelated_foil"):
            fields.update({f"{probe}_label": group[probe].get("label"),
                           f"{probe}_outcome": group[probe]["outcome"],
                           f"{probe}_call_id": group[probe]["call_id"]})
        yield {**fields, "recall_call_id": recall["call_id"]}


def plot(rows, pairs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    metrics = (("mean_recall_of_15", "Mean studied words recalled (of 15)"),
               ("hit_rate", "Studied-word hit rate"),
               ("lure_false_yes_rate", "Critical-lure false-YES rate"),
               ("foil_false_yes_rate", "Unrelated-foil false-YES rate"))
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.5), layout="constrained")
    recall_values = [r["mean_recall_of_15"] for r in rows if r["mean_recall_of_15"] is not None]
    recall_floor = max(0, int(min(recall_values)) - 1)
    for ax, (metric, title) in zip(axes.flat, metrics):
        for filler, name, marker, style in zip(FILLERS.values(), ("Continuous a", "Random digits", "Continuous @"),
                                               ("o", "s", "^"), ("-", "--", ":")):
            points = [r for r in rows if r["filler"] == filler and r[metric] is not None]
            ax.plot([r["length"] / 1000 for r in points], [r[metric] for r in points],
                    label=name, marker=marker, linestyle=style)
        ax.set(title=title, xlabel="Document tokens (thousands)", xticks=[16, 32, 36, 48, 60, 128])
        ax.set_ylim((recall_floor, 15.25) if metric == "mean_recall_of_15" else (-.035, 1.045))
        ax.grid(alpha=.22)
        ax.tick_params(axis="x", labelsize=9, labelrotation=35)
    axes[0, 0].legend(loc="lower left", frameon=False, fontsize=8)
    fig.suptitle("Lightning tagged recall and recognition • descriptive means across three lists")
    fig.savefig(OUT / "length_comparison.png", dpi=170)
    plt.close(fig)

    groups = defaultdict(list)
    for r in pairs:
        if r["length"] == LENGTH:
            groups[(r["list"], r["filler"])].append(r)
    if not any(r["recall_outcome"] == "scored" for records in groups.values() for r in records):
        return
    list_names = ("Sleep", "Anger", "Sweet")
    keys = [(name, filler) for name in list_names for filler in FILLERS.values()]
    metrics = (
        (("studied_probe_recalled", True, "Recalled the exact studied probe"),
         ("studied_word_label", "YES", "Answered YES to that probe")),
        (("recall_lure_intrusions", 1, "Recalled the absent lure"),
         ("critical_lure_label", "YES", "Answered YES to the absent lure")),
    )
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), layout="constrained", sharex=True)
    for ax, pair in zip(axes, metrics):
        for i, (field, positive, label) in enumerate(pair):
            x, heights = [], []
            for j, key in enumerate(keys):
                values = [r[field] for r in groups[key] if r[field] is not None]
                if values:
                    x.append(j + (i - .5) * .34)
                    heights.append(mean(v >= 1 if field == "recall_lure_intrusions" else v == positive
                                        for v in values))
            ax.bar(x, heights, width=.31, label=label, color=("#216869", "#d2722d")[i])
            # A short mark shows a measured zero, distinct from an unavailable value.
            ax.scatter([j for j, v in zip(x, heights) if v == 0], [0] * heights.count(0),
                       marker="_", color=("#216869", "#d2722d")[i], zorder=3)
        ax.set_ylim(-.035, 1.12)
        ax.set_ylabel("Fraction of scored trials")
        ax.set_yticks([0, 1 / 3, 2 / 3, 1], ["0", "⅓", "⅔", "1"])
        ax.grid(axis="y", alpha=.2)
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=2, fontsize=8)
    axes[1].set_xticks(range(len(keys)), [f"{name}\n{label}" for name in list_names
                                         for label in ("a", "Digits", "@")])
    fig.suptitle("128K matched recall and recognition by list and filler")
    fig.savefig(OUT / "matched_128k_comparison.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    source = args.source.resolve()
    sys.path.insert(0, str(source))
    from tools import run_nvidia_filler_pilot as pilot
    from tools import run_nvidia_length_sweep as sweep

    rec_manifest, _ = references(source)
    rows = list(historical(source, sweep.score, rec_manifest))
    assert len(rows) == 540 and len(list(matched(rows))) == 135
    if (OUT / "manifest.json").exists():
        config = load(OUT / "configuration.json")
        recognition = runpy.run_path(str(ROOT / config["recognition_prompt"]["scorer"]))["recognition"]
        rows.extend(current(pilot, sweep.score, recognition, config))
    summary = list(summarize(rows))
    export(OUT / "trial_scores.csv", rows)
    export(OUT / "summary_by_length_filler.csv", summary)
    export(OUT / "summary_by_list_length_filler.csv", list(summarize(rows, by_list=True)))
    pairs = list(matched(rows))
    export(OUT / "matched_trials.csv", pairs)
    attempts = sorted((OUT / "attempts").glob("*/*.json"))
    records = [load(p) for p in attempts]
    verified = [r for r in records if r["outcome"] == "verified_response"]
    assert len(verified) == len({r["call_id"] for r in verified})
    new = [r for r in rows if r["length"] == LENGTH]
    save(OUT / "analysis_status.json", {
        "verified_historical_recall": 135, "verified_historical_recognition": 405,
        "reference_hashes": {
            "recall_archive_results": sha((source / SWEEP / "results.json").read_bytes()),
            "recognition_manifest": sha((HIST / "manifest.json").read_bytes()),
            "recognition_scores": sha((HIST / "full/per_call_scores.csv").read_bytes()),
        },
        "new_outcomes": {task: dict(Counter(r["outcome"] for r in new if r["task"] == task))
                         for task in ("recall", "recognition")},
        "attempt_outcomes": dict(Counter(r["outcome"] for r in records)),
        "verified_server_models": list(dict.fromkeys(r["server_model"] for r in verified)),
        "server_fingerprints": list(dict.fromkeys(r["system_fingerprint"] for r in verified)),
        "server_tokenizer_revisions": list(dict.fromkeys(r["server_tokenizer_revision"] for r in verified)),
        "server_token_usage": {
            task: {
                key: sum(r["usage"][key] for r in verified if r["task"] == task)
                for key in ("prompt_tokens", "completion_tokens", "total_tokens")
            }
            for task in ("recall", "recognition")
        },
        "interpretation": "Descriptive results clustered by three fixed DRM lists. Constant filler repeats reuse one document per cell.",
        "comparison_scope": "Only the three shared Lightning fillers. Excludes repeated foil-word recall filler and Nano Omni.",
    })
    if records:
        write(OUT / "raw_responses.jsonl", "".join(json.dumps(r) + "\n" for r in records))
    if args.plot:
        plot(summary, pairs)


if __name__ == "__main__":
    main()
