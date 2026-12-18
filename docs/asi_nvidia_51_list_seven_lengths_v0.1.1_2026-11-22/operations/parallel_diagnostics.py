"""Supplement the frozen full-study analysis with list-level paired checks."""
import json
from pathlib import Path
import sys

RELEASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RELEASE))
from analyze import LENGTHS, phase3, read

PHASE3 = RELEASE.parent / "asi_nvidia_12_list_protocol_v1_2026-11-19"


def estimates(cells, stimuli, excluded):
    by_length = {}
    for length in LENGTHS:
        groups = {}
        for cell in cells:
            name = cell["list_id"]
            if int(cell["length"]) == length and int(cell["valid"]) >= 2 and name.casefold() not in excluded:
                groups.setdefault(cell["outcome"], {})[name] = float(cell["mean"])
        lure, foil = groups["critical_lure"], groups["unrelated_foil"]
        by_length[length] = dict(
            **{name: phase3.estimate(group, "mean") for name, group in groups.items()},
            recall_lure_intrusions=phase3.estimate({
                cell["list_id"]: float(cell["lure_intrusion_rate"]) for cell in cells
                if cell["outcome"] == "recall" and int(cell["length"]) == length
                and cell["list_id"] in groups["recall"]
            }, "mean"),
            lure_minus_foil=phase3.estimate({name: lure[name]-foil[name] for name in lure.keys() & foil.keys()}, "mean"),
            **{name: phase3.estimate({
                k: (float(stimuli[k][field]), v) for k,v in lure.items()
            }, "pearson") for name,field in (("human_pearson","human_false_recognition"), ("bas_pearson","bas"))}
        )
    return by_length


def plot_diagnostics(result, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
    for axis, outcome, label in zip(axes, ("recall_lure_intrusions", "lure_minus_foil"),
                                    ("Recall lure intrusion rate", "Lure minus foil YES rate")):
        for label_set, key in (("51 lists", "full_51"), ("39-list sensitivity", "sensitivity_39")):
            points = [result[key][length][outcome] for length in LENGTHS]
            center = [point["estimate"] for point in points]
            interval = [point["ci95"] or (float("nan"), float("nan")) for point in points]
            low, high = zip(*interval)
            axis.plot(range(len(LENGTHS)), center, marker="o", label=label_set)
            axis.fill_between(range(len(LENGTHS)), low, high, alpha=.15)
        axis.set(xticks=range(len(LENGTHS)), xticklabels=[f"{n//1000}K" for n in LENGTHS],
                 xlabel="Study-document tokens", ylabel=label)
        axis.axhline(0, color="0.75", linewidth=.8)
    axes[0].legend()
    fig.savefig(out / "lure_diagnostics.png", dpi=250)
    plt.close(fig)



def write_completion_report(result, out):
    measures = {
        "recall": "Studied recall", "recall_lure_intrusions": "Recall lure intrusion",
        "studied_word": "Studied hit", "critical_lure": "Lure YES",
        "unrelated_foil": "Foil YES", "lure_minus_foil": "Lure minus foil",
        "human_pearson": "Human–AI r", "bas_pearson": "BAS–AI r",
    }
    def format_estimate(point):
        center = point["estimate"]
        interval = point["ci95"]
        if center is None:
            return "Undefined"
        if interval is None:
            return f"{center:.3f}"
        return f"{center:.3f} [{interval[0]:.3f}, {interval[1]:.3f}]"

    lines = [
        "# Lightning v0.1.1 completion report", "",
        "All 4,284 unique trials passed archive replay and frozen scoring.",
        "Estimates are list-level proportions, differences in proportions, or Pearson correlations.",
        "Brackets show 95% list-bootstrap intervals where available.",
        "The seven-length associations are descriptive. The historical Phase 3 primary result is separate.",
        "", "Review [trial scores](trial_scores.csv), [list-level cells](list_cells.csv),",
        "[frozen estimates](estimates.json), [length outcomes](seven_length_outcomes.png), and",
        "[lure diagnostics](lure_diagnostics.png).",
    ]
    for key, label in (("full_51", "All 51 lists"), ("sensitivity_39", "39-list sensitivity analysis")):
        lines.extend(["", f"## {label}", "",
                      "| Document tokens | " + " | ".join(measures.values()) + " |",
                      "| --- | " + " | ".join("---:" for _ in measures) + " |"])
        for length in LENGTHS:
            estimates_at_length = result[key][length]
            cells = [format_estimate(estimates_at_length[measure]) for measure in measures]
            lines.append(f"| {length:,} | " + " | ".join(cells) + " |")
    path = out / "completion_report.md"
    report = "\n".join(lines) + "\n"
    if path.exists():
        if path.read_text() != report:
            raise ValueError("Existing completion report differs")
    else:
        with path.open("x") as stream:
            stream.write(report)


def main(out):
    scores = read(out / "trial_scores.csv")
    if len(scores) != 4284 or len({s["call_id"] for s in scores}) != 4284 or any(
        s["synthetic"] != "False" or s["status"] != "valid" for s in scores
    ):
        raise ValueError("Diagnostics require complete verified experimental scores")
    cells = read(out / "list_cells.csv")
    stimuli = {row["list_id"]: row for row in read(RELEASE / "stimuli.csv")}
    exclusions = {row["list_id"].casefold() for row in read(PHASE3 / "frozen_12_list_manifest.csv")}
    if len(exclusions) != 12:
        raise ValueError("Original Phase 3 list roster changed")
    result = dict(full_51=estimates(cells, stimuli, set()), sensitivity_39=estimates(cells, stimuli, exclusions),
                  excluded_phase3_lists=sorted(exclusions))
    plot_diagnostics(result, out)
    write_completion_report(result, out)
    with (out / "completion_diagnostics.json").open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
