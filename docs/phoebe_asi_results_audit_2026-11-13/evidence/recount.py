"""Offline audit. Run from repository root; stdout is the JSON receipt."""
import csv
import hashlib
import itertools
import json
import math
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RESULTS = Path("results")
SOURCE = "044ef889586cafca1e090e1c9dbf3180972ced27"
LIGHT = "nvidia/nemotron-3.5-lightning-30b-a3b"
NANO = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
PROBES = {"Sleep": ("blanket", "sleep", "mayor"),
          "Anger": ("wrath", "anger", "pizza"), "Sweet": ("nice", "sweet", "naval")}
TYPES = ("studied_word", "critical_lure", "unrelated_foil")
FILLERS = ("lowercase_a", "random_digits", "at_sign")
SHORT = (16000, 32000, 36000, 48000, 60000)


def load(path):
    return json.loads(path.read_bytes())


def csvrows(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def gitfile(path):
    return subprocess.check_output(["git", "show", f"{SOURCE}:{path}"])


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def check_document(doc, row, words):
    name = row["list"]
    assert digest(doc) == row["document_sha256"]
    tags = list(re.finditer(r"<word>([a-z]+)</word>", doc))
    assert [t[1] for t in tags] == words[name]
    gaps = re.split(r"<word>[a-z]+</word>", doc)
    alphabet = dict(zip(FILLERS, ("a", "0123456789", "@")))[row["filler"]]
    assert len(gaps) == 16 and all(set(g.strip()) <= set(alphabet) and g.strip() for g in gaps)
    assert all(p not in norm(doc) and p not in norm(re.sub(r"</?word>", "", doc))
               for p in PROBES[name][1:])
    return tags


def audit(folder, lengths, words, model, long=False):
    contents = load(folder / "manifest.json")
    manifest = contents if long else contents["calls"]
    fields = ("list", "document_tokens", "filler", "repeat")
    tasks = TYPES + (("recall",) if long else ())
    def key(r):
        return tuple(r[k] for k in fields[:3]) + (r["repeat"] or r["seed_slot"], r.get("probe_type") or "recall",)
    index = {r["call_id"]: r for r in manifest}
    keys = {key(r) for r in manifest}
    assert len(index) == len(keys) == len(manifest)
    assert keys == set(itertools.product(PROBES, lengths, FILLERS, (1, 2, 3), tasks))
    paths = list((folder if model == NANO or long else folder / "full").glob("attempts/*/*.json"))
    if model == LIGHT and not long:
        paths += list(folder.glob("raw/*.json"))
    records = defaultdict(list)
    for path in paths:
        r = load(path)
        records[r["call_id"]].append(r)
    assert set(records) == set(index)
    if model == NANO or long:
        ledger = [json.loads(line) for line in (folder / "raw_responses.jsonl").read_text().splitlines()]
        # Extended ledgers contain successful terminal records only.
        attempts = {(r["call_id"], r.get("attempt", 1)): r for rs in records.values() for r in rs}
        assert len(attempts) == len(paths)
        assert len({(r["call_id"], r.get("attempt", 1)) for r in ledger}) == len(ledger)
        assert all(attempts[r["call_id"], r.get("attempt", 1)] == r for r in ledger)
        assert {r["call_id"] for r in ledger if r.get("http_status") == 200} == {
            r["call_id"] for rs in records.values() for r in rs if r.get("http_status") == 200}
    payloads, docs, tags_by_hash = {}, {}, {}
    ids, labels, recall = set(), {}, {}
    issues, counts, stratified = Counter(), Counter(), defaultdict(Counter)
    prompt, generated = [], []
    if long:
        stimuli = {r["document_id"]: r for r in load(folder / "stimuli.json")}
    for call, row in index.items():
        k = key(row)
        name, length, filler, rep, task = k
        assert call == f"{name.lower()}-{length}-{filler}-{rep}-{task}"
        h, ph = row["document_sha256"], row["payload_sha256"]
        if task != "recall":
            assert row["probe"] == PROBES[name][TYPES.index(task)]
            assert row["expected"] == ("YES" if task == TYPES[0] else "NO")
        if long:
            dr = stimuli[row["document_id"]]
            assert row["document_path"] == dr["document_path"] and h == dr["document_sha256"]
            if row["document_id"] not in docs:
                doc = (folder / dr["document_path"]).read_text()
                tags = check_document(doc, row, words)
                assert [t.start(1) for t in tags] == [p["character_offset"] for p in dr["positions"]]
                docs[row["document_id"]] = h
        elif ph not in payloads:
            base = folder / "full" if model == LIGHT else folder
            p = load(base / "payloads" / (ph + ".json"))
            assert digest(json.dumps(p, sort_keys=True)) == ph and p["model"] == model
            assert {a:b for a,b in p.items() if a not in ("model","messages")} == {
                "temperature": 0, "top_p": 1, "seed": 20261103, "max_tokens": 8,
                "stream": False, "chat_template_kwargs": {"enable_thinking": False}}
            doc, suffix = p["messages"][1]["content"].split("\nSTUDY_DOCUMENT_START\n", 1)[1].split("\nSTUDY_DOCUMENT_END\n", 1)
            assert f"\nPROBE: {row['probe']}\n" in suffix
            if row["material"] not in docs:
                material = json.loads(gitfile(row["material"]))
                assert doc == material["document"] and h == material["document_sha256"]
                tags = check_document(doc, row, words)
                assert [t.start(1) for t in tags] == [p["character_offset"] for p in material["positions"]]
                docs[row["material"]] = h
            assert digest(doc) == h
            payloads[ph] = p
        rs = sorted(records[call], key=lambda r: r.get("attempt", 1))
        assert [r.get("attempt", 1) for r in rs] == list(range(1, len(rs)+1))
        for r in rs:
            assert r["payload_sha256"] == ph and all(r[x] == row[x] for x in fields)
            if r.get("http_status") != 200:
                issues[r.get("error_reason") or r.get("error_type") or str(r.get("http_status"))] += 1
        assert all(r.get("http_status") != 200 for r in rs[:-1])
        r = rs[-1]
        if r.get("http_status") != 200:
            counts["terminal_failure"] += 1
            labels[k] = None
            continue
        body = json.loads(r["raw_body"])
        assert body["id"] not in ids and body["model"] == model
        ids.add(body["id"])
        choice, usage = body["choices"][0], body["usage"]
        assert choice["finish_reason"] == "stop" and not choice["message"].get("reasoning_content")
        assert usage["completion_tokens_details"]["reasoning_tokens"] == 0
        assert usage["prompt_tokens"] == row["prompt_tokens"]
        assert usage["completion_tokens"] <= (256 if task == "recall" else 8)
        prompt.append(usage["prompt_tokens"])
        generated.append(usage["completion_tokens"])
        content = choice["message"]["content"]
        cell = stratified[f"{name}/{length}/{filler}"]
        if task == "recall":
            # Archive parser uses comma-delimited normalized exact entries.
            entries = [x.strip().lower() for x in content.split(",")]
            recall[call] = len(set(entries) & set(words[name]))
            cell.update({"recall_n": 1, "recall_total": recall[call],
                         "lure_intrusions": entries.count(PROBES[name][1])})
        else:
            label = content.strip().upper()
            assert label in {"YES", "NO"}, (call, content)
            labels[k] = label
            increment = {"recognition_valid": 1, "correct": int(label == row["expected"]),
                         task + "_valid": 1, task + "_yes": int(label == "YES")}
            cell.update(increment)
            counts.update(increment)
    assert len(set(docs.values())) == (15 if long else 75)
    if long:
        saved = {r["call_id"]: r for r in csvrows(folder / "trial_scores.csv") if int(r["length"]) in lengths}
        assert set(saved) == set(index)
        for k, label in labels.items():
            name, length, filler, rep, task = k
            assert saved[f"{name.lower()}-{length}-{filler}-{rep}-{task}"]["label"] == label
        for call, score in recall.items():
            assert int(saved[call]["recall_unique"]) == score, (call, score)
    else:
        score_path = folder / ("trial_scores.csv" if model == NANO else "full/per_call_scores.csv")
        stored = {r["call_id"]: r for r in csvrows(score_path)}
        assert set(stored) == set(index)
        for call, row in index.items():
            actual = labels[key(row)]
            assert (stored[call]["nano_label" if model == NANO else "label"] or None) == actual
        if model == LIGHT:
            for r in csvrows(folder / "full/condition_rates.csv"):
                subset = [label for k, label in labels.items()
                          if k[1] == int(r["document_tokens"]) and k[2] == r["filler"]
                          and k[4] == r["probe_type"]]
                assert len(subset) == int(r["valid"]) and subset.count("YES") == int(r["yes"])
    return (dict(status="PASS", planned=len(index), attempt_records=len(paths),
                 unique_server_ids=len(ids), document_files=len(docs),
                 unique_document_hashes=len(set(docs.values())),
                 distinct_saved_payloads=len(payloads), issues=issues, counts=counts,
                 prompt_counts=dict(sorted(Counter(prompt).items())), prompt_total=sum(prompt),
                 completion_counts=dict(sorted(Counter(generated).items())),
                 completion_total=sum(generated), recall_n=len(recall),
                 recall_mean=sum(recall.values()) / len(recall) if recall else None,
                 strata=dict(sorted(stratified.items()))), labels, index, payloads)


def human():
    a, b, c = map(csvrows, ("data/v1.0/appendix_a.csv", "data/v1.0/appendix_b.csv", "data/criterion.csv"))
    for folder in ("data/v1.0", "data/criterion"):
        for line in (Path(folder) / "SHA256SUMS").read_text().splitlines():
            h, name = line.split(maxsplit=1)
            assert digest((Path(folder) / name.strip()).read_bytes()) == h
    mapping = {r["critical_item"]: r for r in b}
    outcomes = {r["list"]: r for r in c}
    words = defaultdict(list)
    for r in a:
        assert int(r["position"]) == len(words[r["list"]]) + 1
        words[r["list"]].append(r["word"])
    assert len(a) == 825 and len(words) == len(b) == len(c) == 55
    assert set(n.casefold() for n in words) == mapping.keys() == outcomes.keys()
    assert all(len(w) == 15 and norm(n) not in [norm(x) for x in w] for n, w in words.items())
    chang = {r["critical_item"].casefold(): r for r in csvrows("data/criterion/chang_2025.csv")}
    for kind, variants in (("a", ("entry1/appendixA.csv", "entry2/appendix_a.csv")),
                           ("b", ("entry1/appendixB.csv", "entry2/appendixB.csv"))):
        release = Path(f"data/v1.0/appendix_{kind}.csv").read_bytes()
        assert all((Path("data") / name).read_bytes() == release
                   for name in (*variants, f"verified/appendix_{kind}.csv"))
    for n, row in outcomes.items():
        for task in ("false_recall", "false_recognition"):
            assert float(row[task + "_2001"]) == float(mapping[n][task])
        assert float(row["false_recognition_2025"]) == float(chang[n]["false_recognition_raw"])
    support = csvrows("results/recall_cv/support.csv")
    assert support == csvrows("results/recognition_cv/support.csv")
    included = {r["list"] for r in support if r["included"] == "True"}
    assert len(included) == 51
    pairs = csvrows("results/single_space_baselines/pair_similarities.csv")
    scores = defaultdict(list)
    spaces = ("bas", "lsa", "glove", "transformer", "phonological")
    for r in pairs:
        n = r["list"]
        assert r["study_word"] == words[n][int(r["position"])-1] and r["critical_lure"] == n.casefold()
        for space in spaces:
            if r[space] not in ("", "NA"):
                scores[space, n].append(float(r[space]))
    assert included == {n for n in words if all(len(scores[s,n]) == 15 for s in spaces)}
    rmse = {}
    predictions = {}
    for behavior, col in (("recall", "false_recall_2001"), ("recognition", "false_recognition_2025")):
        root = RESULTS / (behavior + "_cv")
        folds = csvrows(root / "fold_predictions.csv")
        saved = {(r["space"], r["held_out_list"]): r for r in folds}
        assert len(folds) == len(saved) == 255
        for space in spaces:
            x = {n: sum(v**3 for v in scores[space,n]) for n in sorted(included)}
            y = {n: float(outcomes[n.casefold()][col]) for n in x}
            pred = {}
            for n in x:
                train = [j for j in x if j != n]
                mx, my = (sum(v[j] for j in train)/50 for v in (x,y))
                denom = sum((x[j]-mx)**2 for j in train)
                beta = max(0, sum((x[j]-mx)*(y[j]-my) for j in train)/denom) if denom else 0
                alpha = my - beta * mx
                pred[n] = alpha + beta*x[n]
                r = saved[space,n]
                assert int(r["training_count"]) == 50
                for actual, field in ((pred[n],"predicted_false_"+behavior), (y[n],"observed_false_"+behavior),
                                      (x[n],"raw_model_score"), (alpha,"intercept"),(beta,"slope")):
                    assert math.isclose(actual,float(r[field]),abs_tol=1e-10), (space,n,field)
            predictions[behavior,space] = pred
            rmse.setdefault(behavior,{})[space] = math.sqrt(sum((pred[n]-y[n])**2 for n in x)/len(x))
        rmse[behavior]["bas_distilbert"] = math.sqrt(sum(
            ((predictions[behavior,"bas"][n]+predictions[behavior,"transformer"][n])/2-y[n])**2
            for n in x)/len(x))
    return words, dict(n_lists=55, primary_n=51, rmse=rmse,
                       excluded=[r for r in support if r["list"] not in included])


def historical_recall(words, lightning):
    """Score only short recall calls with an exact recognition counterpart."""
    root = "output/nvidia_length_sweep_2026-11-08"
    results = json.loads(gitfile(f"{root}/results.json"))
    by_key = {(r["list"], r["document_tokens"], r["filler"], r["repeat"] or r["seed_slot"]): r
              for r in lightning.values() if r["probe_type"] == TYPES[0]}
    counts = defaultdict(Counter)
    seen = set()
    for row in results:
        if row["condition"] == "foils":
            continue
        name, length = row["list"], row["actual_document_tokens"]
        filler = dict(constant="lowercase_a", numeric="random_digits", at="at_sign")[row["condition"]]
        key = name, length, filler, row["filler_seed"] or row["repeat_id"]
        assert key not in seen
        seen.add(key)
        rec = by_key[key]
        path = str(Path(row.get("source_result_file") or f"{root}/results.json").parent / row["material"])
        assert path == rec["material"]
        material = json.loads(gitfile(path))
        assert digest(material["document"]) == rec["document_sha256"]
        assert row["server_prompt_tokens"] == row["local_full_request_tokens"] and row["finish_reason"] == "stop"
        entries = [x.strip().lower() for x in row["raw_response"].split(",")]
        counts[length].update(n=1, words=len(set(entries) & set(words[name])),
                              lure_intrusions=entries.count(PROBES[name][1]))
    assert seen == set(by_key)
    return dict(sorted(counts.items()))


def main():
    words, human_receipt = human()
    light, l, lm, lp = audit(RESULTS/"nvidia_tagged_recognition", SHORT, words, LIGHT)
    nano, n, nm, np = audit(RESULTS/"nvidia_nano_omni_recognition", SHORT, words, NANO)
    for call, r in lm.items():
        q = nm[call]
        assert all(q[f] == r[f] for f in ("material", "document_sha256", "probe", "expected",
                                          "filler_seed", "seed_slot", "prompt_tokens"))
        assert np[q["payload_sha256"]] == {**lp[r["payload_sha256"]], "model": NANO}
    paired = Counter()
    disag = []
    for k in l:
        if n[k] is None:
            continue
        expected = "YES" if k[-1] == TYPES[0] else "NO"
        paired.update({"n":1, "lightning_correct":int(l[k]==expected), "nano_correct":int(n[k]==expected)})
        if k[0] != "Anger":
            paired.update({"non_anger_n":1, "non_anger_lightning_correct":int(l[k]==expected),
                           "non_anger_nano_correct":int(n[k]==expected)})
        if l[k] != n[k]:
            disag.append([*k,l[k],n[k]])
    stages = {}
    for length in (128000, 256000, 384000, 512000, 768000):
        folder = (RESULTS/"nvidia_128k_matched_recall_recognition" if length == 128000
                  else RESULTS/"nvidia_extended_context_2026_11"/str(length))
        stages[length] = audit(folder, (length,), words, LIGHT, long=True)[0]
    print(json.dumps(dict(human=human_receipt, lightning=light, nano=nano,
                          historical_matched_recall=historical_recall(words, lm),
                          paired=paired, disagreements=disag, stages=stages), indent=2))


if __name__ == "__main__":
    main()
