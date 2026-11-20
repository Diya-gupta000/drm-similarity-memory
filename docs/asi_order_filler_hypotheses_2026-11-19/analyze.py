"""Recount archived DRM responses offline and export derived scores and plots."""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from statistics import mean
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMIT = "044ef889586cafca1e090e1c9dbf3180972ced27"
SWEEP = Path("output/nvidia_length_sweep_2026-11-08")
HIST = Path("results/nvidia_tagged_recognition")
EXT = Path("results/nvidia_extended_context_2026_11")
STAGES = [Path("results/nvidia_128k_matched_recall_recognition"),
          *(EXT / str(n) for n in (256000, 384000, 512000, 768000))]
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"
ENDPOINT = "https://integrate.api.nvidia.com/v1/chat/completions"
FILLERS = dict(constant="lowercase_a", numeric="random_digits", at="at_sign", foils="foil_words")
PROBES = ("studied_word", "critical_lure", "unrelated_foil")
FOILS = dict(Sleep="mayor", Anger="pizza", Sweet="naval")
ORDER = ("identity", "position_exact", "relative_order", "kendall_tau", "retained")
DOC = r"<word>([a-z]+)</word>"


@lru_cache(maxsize=None)
def frozen(path):
    return json.loads(subprocess.check_output(["git", "show", f"{COMMIT}:{path}"], cwd=ROOT))


def load(path):
    return json.loads((ROOT / path).read_bytes())


def rows(path):
    with (ROOT / path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def digest(text):
    return sha256(text.encode()).hexdigest()


def payload_digest(payload):
    return digest(json.dumps(payload, sort_keys=True))


def verify_document(doc, material, filler):
    assert digest(doc) == material["document_sha256"]
    matches = list(re.finditer(DOC, doc))
    words = [match[1] for match in matches]
    assert words == material["items"] and len(set(words)) == 15
    assert [(match[1], match.start(1)) for match in matches] == [
        (pos["word"], pos["character_offset"]) for pos in material["positions"]
    ]
    gaps = re.split(r"<word>[a-z]+</word>", doc)
    patterns = {"lowercase_a": "a+", "random_digits": "[0-9]+", "at_sign": "@+"}
    if filler == "foil_words":
        assert all(gap.split() == (["choir", "edition"] * ((len(gap.split()) + 1) // 2))[
            :len(gap.split())] for gap in gaps)
    else:
        assert all(re.fullmatch(patterns[filler], gap.strip()) for gap in gaps)
    return words


def output_scores(raw, words, lure):
    entries = [value.strip().lower() for value in raw.split(",") if value.strip()]
    positions = {word: i for i, word in enumerate(words)}
    kept = list(dict.fromkeys(entry for entry in entries if entry in positions))
    ranks = [positions[entry] for entry in kept]
    pairs = list(combinations(ranks, 2))
    inversions = sum(left > right for left, right in pairs)
    relative = 1 - inversions / len(pairs) if pairs else None
    counts = Counter(entries)
    return dict(retained=len(kept), identity=len(kept) / 15,
                position_exact=sum(a == b for a, b in zip(entries, words)) / 15,
                relative_order=relative, kendall_tau=2 * relative - 1 if pairs else None,
                comparable_pairs=len(pairs), inversions=inversions,
                duplicates={entry: n for entry, n in counts.items() if n > 1},
                omitted=[word for word in words if word not in kept],
                lure_intrusions=counts[lure],
                other_entries=[entry for entry in entries if entry not in positions and entry != lure],
                recalled_entries=entries, retained_sequence=kept,
                ordered_exact_15=entries == words)


def collect():
    study = defaultdict(dict)
    recall, recognition = [], []
    seen = set()
    configs = {}
    baseline = load(EXT / "original_stimuli.json")
    # Bind reference order to the canonical short documents and cross-check each stage.
    published = defaultdict(list)
    for row in sorted(rows(Path("data/v1.0/appendix_a.csv")), key=lambda r: int(r["position"])):
        published[row["list"]].append(row["word"].lower())
    archived_scores = {(int(r["length"]), r["call_id"]): r for r in rows(EXT / "trial_scores.csv")}

    def register(length, name, filler, slot, seed, material, doc):
        words = verify_document(doc, material, filler)
        lure = material["critical_lure"]
        assert lure == name.lower() and lure not in words
        assert published[name] == baseline["lists"][name]["published_order"] == words
        assert baseline["lists"][name]["critical_lure"] == lure
        assert seed == (slot if filler == "random_digits" else None)
        pos = [(p["opening_tag_token"], p["studied_word_token"]) for p in material["positions"]]
        study[length, name][filler, slot] = (pos, material["document_sha256"])
        return dict(document_tokens=length, list=name, filler=filler, slot=slot,
                    filler_seed=seed, document_sha256=material["document_sha256"],
                    study_words=words, lure=lure)

    def verify_response(obj, prompt_tokens):
        assert obj["model"] == MODEL and obj["id"] not in seen
        seen.add(obj["id"])
        assert obj["usage"]["prompt_tokens"] == prompt_tokens
        choice, = obj["choices"]
        assert choice["finish_reason"] in ("stop", "length")
        content = choice["message"]["content"]
        assert isinstance(content, str) and content.strip()
        return content, choice["finish_reason"]

    def add_recall(base, obj, tokens, call, source, payload_sha, scorer, started):
        raw, finish = verify_response(obj, tokens)
        metrics = output_scores(raw, base["study_words"], base["lure"])
        assert metrics["retained"] == scorer["distinct_studied_recalled"]
        assert metrics["recalled_entries"] == scorer["parsed_outputs"]
        assert metrics["ordered_exact_15"] == scorer["exact_15_in_order"]
        assert metrics["lure_intrusions"] == scorer["critical_lure_intrusions"]
        fillers = set(scorer["filler_copy_outputs"]) | set(scorer["filler_intrusion_items"])
        intrusions = [entry for entry in metrics["other_entries"] if entry not in fillers
                      and re.fullmatch(r"[^\W\d_]+(?:[ '-][^\W\d_]+)*", entry)]
        recall.append(dict(**base, call_id=call, source=source, response_id=obj["id"],
                           timestamp=started, payload_sha256=payload_sha, prompt_tokens=tokens,
                           response_text_sha256=digest(raw), finish_reason=finish,
                           format_failure=scorer["format_failure"],
                           filler_copy=bool(scorer["copies_filler"] or scorer["filler_intrusions"]),
                           other_wordlike_intrusions=intrusions, **metrics))

    def add_recognition(base, obj, row, source, label, started):
        raw, finish = verify_response(obj, int(row["prompt_tokens"]))
        assert finish == "stop" and raw.strip().upper() in ("YES", "NO")
        probe = row["probe_type"]
        assert raw.strip().upper() == label
        assert row["expected"] == ("YES" if probe == PROBES[0] else "NO")
        assert row["probe"] == dict(zip(PROBES, (base["study_words"][7], base["lure"],
                                                FOILS[base["list"]])))[probe]
        recognition.append(dict(**base, call_id=row["call_id"], source=source,
                                response_id=obj["id"], timestamp=started,
                                payload_sha256=row["payload_sha256"],
                                prompt_tokens=int(row["prompt_tokens"]),
                                response_text_sha256=digest(raw), finish_reason=finish,
                                probe_type=probe, probe=row["probe"], expected=row["expected"], yes=int(label == "YES")))

    def template(payload, doc):
        system, user = payload["messages"]
        assert user["content"].count(doc) == 1
        return {**payload, "messages": [system, {**user, "content": user["content"].replace(doc, "{document}")}]}

    short = frozen(SWEEP / "results.json")
    plan = frozen(SWEEP / "plan.json")
    assert plan["model"] == MODEL and plan["endpoint"] == ENDPOINT
    assert plan["tokenizer"]["revision"] == "bee7596271d1495f6992ae224aefde4410e816b8"
    documents = {}
    for row in short:
        source = Path(row.get("source_result_file") or SWEEP / "results.json")
        material = frozen(source.parent / row["material"])
        doc = material["document"]
        length, name, slot = row["context_length"], row["list"], row["repeat_id"]
        filler = FILLERS[row["condition"]]
        base = register(length, name, filler, slot, row["filler_seed"], material, doc)
        assert row["positions"] == material["positions"]
        assert row["actual_document_tokens"] == length == material["document_tokens"]
        assert row["token_count_matches"]
        payload = material["payload"]
        assert payload_digest(payload) == row["payload_sha256"] == material["payload_sha256"]
        assert {k: v for k, v in payload.items() if k not in ("model", "messages")} == plan["decoding"]
        if source != SWEEP / "results.json":
            original, = [r for r in frozen(source) if r["payload_sha256"] == row["payload_sha256"] and r["response"]["id"] == row["response"]["id"]]
            assert original["response"] == row["response"] and original["payload_sha256"] == row["payload_sha256"]
        recall_template = template(payload, doc)
        assert configs.setdefault("recall", recall_template) == recall_template
        assert row["raw_response"] == row["response"]["choices"][0]["message"]["content"]
        assert row["finish_reason"] == row["response"]["choices"][0]["finish_reason"]
        if filler != "foil_words":
            assert int(archived_scores[length, row["call_id"]]["recall_unique"]) == row["score"]["distinct_studied_recalled"]
        add_recall(base, row["response"], material["full_request_tokens"], row["call_id"],
                   f"{COMMIT}:{source}", row["payload_sha256"], row["score"], row["timestamp"])
        documents[length, name, filler, slot] = (base, doc)

    manifest = {r["call_id"]: r for r in load(HIST / "manifest.json")["calls"]}
    for score in rows(HIST / "full/per_call_scores.csv"):
        row = manifest.pop(score["call_id"])
        slot = row["repeat"] or row["seed_slot"]
        base, doc = documents[row["document_tokens"], row["list"], row["filler"], slot]
        assert row["document_sha256"] == base["document_sha256"] and row["filler_seed"] == base["filler_seed"]
        source = HIST / score["response_path"]
        attempt = load(source)
        assert attempt["http_status"] == 200 and attempt["endpoint"] == ENDPOINT
        path = HIST / "full/payloads" / (row["payload_sha256"] + ".json")
        payload = load(path)
        assert payload_digest(payload) == row["payload_sha256"] == attempt["payload_sha256"]
        system, user = template(payload, doc)["messages"]
        standardized = {**payload, "messages": [system, {**user, "content":
                        user["content"].replace(f"PROBE: {row['probe']}\n", "PROBE: {probe}\n")}]}
        assert configs.setdefault("recognition", standardized) == standardized
        add_recognition(base, json.loads(attempt["raw_body"]), row, str(source), score["label"], attempt["started_utc"])
    assert not manifest

    for folder in STAGES:
        config = load(folder / "configuration.json")
        assert config["model"] == MODEL and config["endpoint"] == ENDPOINT
        reference = config["recognition_prompt"]
        expected = {**config["recognition_decoding"], "model": MODEL,
                    "messages": [{"role": "system", "content": reference["system"]},
                                 {"role": "user", "content": reference["user"]}]}
        assert expected == configs["recognition"]
        assert config["recall_decoding"] == {k: v for k, v in configs["recall"].items()
                                              if k not in ("model", "messages")}
        assert config["tokenizer"]["revision"] == "bee7596271d1495f6992ae224aefde4410e816b8"
        ledger = defaultdict(list)
        with (ROOT / folder / "raw_responses.jsonl").open() as handle:
            for i, line in enumerate(handle, 1):
                attempt = json.loads(line)
                ledger[attempt["call_id"]].append((i, attempt))
        materials = {}
        for material in load(folder / "stimuli.json"):
            doc = (ROOT / folder / material["document_path"]).read_bytes().decode()
            base = register(material["document_tokens"], material["list"], material["filler"],
                            material["repeat"], material["filler_seed"], material, doc)
            materials[material["document_id"]] = (base, doc)
        ids = set()
        failures = 0
        for row in load(folder / "manifest.json"):
            call = row["call_id"]
            ids.add(call)
            attempts = ledger[call]
            verified = [(i, a) for i, a in attempts if a["outcome"] == "verified_response"]
            failures += len(attempts) - len(verified)
            (i, attempt), = verified
            assert all(attempt[k] == v for k, v in row.items())
            assert attempt["endpoint"] == ENDPOINT and attempt["http_status"] == 200
            base, doc = materials[row["document_id"]]
            assert all(row[k] == base[k] for k in ("list", "filler", "filler_seed",
                                                  "document_tokens", "document_sha256"))
            score = archived_scores[row["document_tokens"], call]
            assert score["payload_sha256"] == row["payload_sha256"]
            kind = row["task"]
            system, user = configs[kind]["messages"]
            payload = {**configs[kind], "messages": [system, {**user,
                       "content": user["content"].format(document=doc, probe=row["probe"])}]}
            assert payload_digest(payload) == row["payload_sha256"]
            obj = json.loads(attempt["raw_body"])
            source = f"{folder}/raw_responses.jsonl:{i}"
            if kind == "recall":
                add_recall(base, obj, row["prompt_tokens"], call, source, row["payload_sha256"],
                           json.loads(score["recall_score_json"]), attempt["started_utc"])
            else:
                add_recognition(base, obj, row, source, score["label"], attempt["started_utc"])
        assert ids == set(ledger) and len(ids) == 108 and failures == (2 if folder.name == "384000" else 0)

    for (length, name), materials in study.items():
        assert len(materials) == (12 if length < 128000 else 9)
        assert len({tuple(pos) for pos, _ in materials.values()}) == 1, (length, name)
        reference, _ = study[36000, name]["lowercase_a", 1]
        positions, _ = materials["lowercase_a", 1]
        assert positions == [(word * length // 36000 - (word - tag), word * length // 36000)
                             for tag, word in reference]
        for filler in {key[0] for key in materials}:
            assert len({materials[filler, slot][1] for slot in (1, 2, 3)}) == (
                3 if filler == "random_digits" else 1)
    assert len(recall) == 315 and len(recognition) == 810 and len(seen) == 1125
    assert Counter(r["finish_reason"] for r in recall) == {"stop": 312, "length": 3}
    return recall, recognition, configs


def export(out, name, records):
    fields = list(dict.fromkeys(field for row in records for field in row))
    with (out / f"{name}.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                             for k, v in row.items()})


def summarize(values):
    lists = defaultdict(list)
    for name, value in values:
        if value is not None:
            lists[name].append(value)
    averages = [mean(v) for v in lists.values()]
    draws = sorted(mean(draw) for draw in product(averages, repeat=len(averages))) if averages else []
    return dict(n=sum(map(len, lists.values())), lists=len(averages),
                mean=mean(averages) if averages else None,
                low=draws[int(.025 * (len(draws) - 1))] if len(averages) > 1 else None,
                high=draws[-1 - int(.025 * (len(draws) - 1))] if len(averages) > 1 else None)


def group(rows, *fields):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[field] for field in fields)].append(row)
    return result


def analyses(recall, recognition):
    order, filler = [], []
    core = [r for r in recall if r["filler"] != "foil_words"]
    for scope, dataset, keys in [
        ("shared_fillers", core, ("document_tokens",)),
        ("by_filler", recall, ("document_tokens", "filler")),
        ("by_list", core, ("document_tokens", "list")),
        ("by_list_filler", recall, ("document_tokens", "list", "filler")),
        ("by_digit_seed", [r for r in core if r["filler"] == "random_digits"],
         ("document_tokens", "filler_seed"))]:
        for key, cell in sorted(group(dataset, *keys).items()):
            for metric in ORDER:
                # A capped response still has a strict observed identity score. Exclude
                # it from primary order metrics and report observed-prefix sensitivity.
                selected = [r for r in cell if metric in ("identity", "retained") or r["finish_reason"] == "stop"]
                order.append(dict(comparison="cell", scope=scope, **dict(zip(keys, key)), metric=metric,
                                  **summarize([(r["list"], r[metric]) for r in selected]),
                                  total=len(cell), truncated=sum(r["finish_reason"] == "length" for r in cell),
                                  observed_prefix_mean=mean([r[metric] for r in cell if r[metric] is not None])
                                  if any(r[metric] is not None for r in cell) else None))
    for (length,), cell in sorted(group(core, "document_tokens").items()):
        if length == 16000:
            continue
        for metric in ORDER:
            baseline = {(r["list"], r["filler"], r["slot"]): r[metric]
                        for r in core if r["document_tokens"] == 16000 and r[metric] is not None}
            changes = [(r["list"], r[metric] - baseline[r["list"], r["filler"], r["slot"]])
                       for r in cell if r[metric] is not None]
            order.append(dict(comparison="versus_16k", scope="shared_fillers",
                              document_tokens=length, metric=metric, **summarize(changes)))
    for (length, retained), cell in sorted(group(core, "document_tokens", "retained").items()):
        order.append(dict(comparison="cell", scope="by_retained", document_tokens=length,
                          retained_stratum=retained, metric="relative_order",
                          **summarize([(r["list"], r["relative_order"]) for r in cell])))
    for metric, dataset, field in [("identity", recall, "identity"),
                                    ("identity_stop_only", [r for r in recall if r["finish_reason"] == "stop"], "identity"),
                                    ("relative_order", [r for r in recall if r["finish_reason"] == "stop"], "relative_order"),
                                    *((p, [r for r in recognition if r["probe_type"] == p], "yes") for p in PROBES)]:
        lengths = group(dataset, "document_tokens")
        complete_cell = {key: cell for key, cell in group(dataset, "document_tokens", "filler").items()}
        for (length,), trials in sorted(lengths.items()):
            cells = group(trials, "filler")
            for (name,), cell in sorted(cells.items()):
                filler.append(dict(comparison="cell", document_tokens=length, filler=name, metric=metric,
                                   **summarize([(r["list"], r[field]) for r in cell]),
                                   numerator=sum(r[field] for r in cell if r[field] is not None)))
            for (left,), (right,) in combinations(sorted(cells), 2):
                append_difference(filler, "fixed_length", length, left, right, metric, field,
                                  cells[left,], cells[right,])
            if length != 16000:
                for (name,), cell in sorted(cells.items()):
                    append_difference(filler, "versus_16k", length, name, name, metric, field,
                                      cell, complete_cell[16000, name])
                for (left,), (right,) in combinations(sorted(cells), 2):
                    left_now = keyed(cells[left,], field)
                    right_now = keyed(cells[right,], field)
                    left_base = keyed(complete_cell[16000, left], field)
                    right_base = keyed(complete_cell[16000, right], field)
                    common = sorted(left_now.keys() & right_now.keys() & left_base.keys() & right_base.keys())
                    filler.append(dict(comparison="interaction_vs_16k", document_tokens=length,
                                       filler=left, reference_filler=right, metric=metric,
                                       **summarize([(k[0], (left_now[k] - right_now[k]) -
                                                    (left_base[k] - right_base[k])) for k in common])))
    return order, filler


def keyed(records, field):
    return {(r["list"], r["slot"]): r[field] for r in records if r[field] is not None}


def append_difference(out, comparison, length, left, right, metric, field, a, b):
    x, y = keyed(a, field), keyed(b, field)
    out.append(dict(comparison=comparison, document_tokens=length, filler=left, reference_filler=right,
                    metric=metric, **summarize([(k[0], x[k] - y[k]) for k in sorted(x.keys() & y.keys())])))


def figures(out, order, filler):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    def plot(ax, series, color, label):
        series = [r for r in series if r["mean"] is not None]
        if not series:
            return
        x = [r["document_tokens"] / 1000 for r in series]
        ax.plot(x, [r["mean"] for r in series], "o-", label=label, color=color, markersize=4)
        ax.fill_between(x, [r["low"] for r in series], [r["high"] for r in series], color=color, alpha=.10)

    def axis(ax):
        ax.set_xscale("log")
        ax.set_ylim(-.03, 1.04)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xticks([16, 32, 60, 128, 256, 512, 768], labels=[16, 32, 60, 128, 256, 512, 768])

    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    for metric, color, label in zip(ORDER[:3], ("#005F9E", "#B64500", "#007556"),
                                    ("Identity", "Position-exact", "Relative order among retained words")):
        plot(ax, [r for r in order if r["comparison"] == "cell" and r["scope"] == "shared_fillers" and r["metric"] == metric], color, label)
    axis(ax)
    ax.set(title="Recall identity and presentation order in the Lightning archive",
           xlabel="Document tokens (thousands)", ylabel="Mean accuracy")
    ax.legend(loc="lower left", frameon=False)
    fig.savefig(out / "identity_vs_order.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex=True, layout="constrained")
    for ax, metric, title in zip(axes.flat, ("identity", *PROBES),
                                 ("Recall identity", "Studied-word hits", "Critical-lure false alarms",
                                  "Unrelated-foil false alarms")):
        for (condition, name), color in zip(zip(FILLERS.values(), ("Repeated a", "Digits", "Repeated @",
                                                                  "Alternating foil words")),
                                             ("#005F9E", "#B64500", "#007556", "#90438D")):
            plot(ax, [r for r in filler if r["comparison"] == "cell" and r["filler"] == condition
                      and r["metric"] == metric], color, name)
        axis(ax)
        ax.set_title(title)
    axes[0, 0].legend(loc="lower left", frameon=False, fontsize=8)
    for ax in axes[1]:
        ax.set_xlabel("Document tokens (thousands)")
    fig.savefig(out / "retrieval_by_filler.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    recall, recognition, configs = collect()
    order, filler = analyses(recall, recognition)
    export(out, "order_accuracy_by_trial", recall)
    export(out, "order_accuracy_summary", order)
    metrics = ("identity", "relative_order", "retained")
    filler_recall = [{**{k: r[k] for k in ("document_tokens", "list", "filler", "slot", "filler_seed",
                                         "document_sha256", "call_id", "source", "finish_reason")},
                      **{k: r[k] for k in metrics}, "probe_type": "recall"} for r in recall]
    export(out, "filler_comparison_by_trial", filler_recall + recognition)
    export(out, "filler_comparison_summary", filler)
    (out / "verified_prompts.json").write_text(json.dumps(configs, indent=2) + "\n")
    figures(out, order, filler)


if __name__ == "__main__":
    main()
