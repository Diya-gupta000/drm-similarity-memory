import csv
import hashlib
import json
import shutil
from pathlib import Path

from tools import run_long_context_retrieval_controls as run


ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / "output/long_context_retrieval_controls_experiment_2026-11-16"


def load_rows(path=SAVED / "per_case.csv"):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_saved_run_has_the_approved_matrix_and_denominators():
    rows = load_rows()
    summary = json.loads((SAVED / "summary.json").read_text(encoding="utf-8"))
    run_manifest = json.loads((SAVED / "run_manifest.json").read_text(encoding="utf-8"))

    assert len(rows) == 8
    assert {int(row["document_tokens"]) for row in rows} == {900_000}
    assert {int(row["target_offset"]) for row in rows} == {128_000, 256_000, 512_000, 768_000}
    assert {row["condition"] for row in rows} == {"present", "absent"}
    assert {int(row["replicate"]) for row in rows} == {1}
    assert summary == {
        "planned_cases": 8,
        "scorable_responses": 6,
        "correct_responses": 4,
        "accuracy_scorable": 4 / 6,
        "correct_out_of_planned": 4 / 8,
        "false_positives": 2,
        "false_negatives": 0,
        "invalid_responses": 0,
        "failed_requests": 2,
        "incomplete_cases": 0,
    }
    assert run_manifest["replicates_per_case"] == 1
    assert run_manifest["prior_smoke_test"]["included_in_experiment"] is False
    assert run_manifest["retry_policy"]["automatic_retries"] == 0
    runner_path = ROOT / run_manifest["runner_path"]
    assert hashlib.sha256(runner_path.read_bytes()).hexdigest() == run_manifest["runner_sha256"]


def test_saved_provider_counts_and_timeouts_are_not_reclassified():
    rows = load_rows()
    returned = [row for row in rows if row["outcome"] == "response"]
    failed = [row for row in rows if row["failed_request"] == "True"]

    assert len(returned) == 6
    assert all(row["provider_input_tokens"] == "900099" for row in returned)
    assert all(row["input_token_discrepancy"] == "0" for row in returned)
    assert all(row["provider_output_tokens"] == "4" for row in returned)
    assert all(row["finish_reason"] == "stop" for row in returned)

    assert {row["case_id"] for row in failed} == {"128000-present-r1", "256000-absent-r1"}
    assert all(row["outcome"] == "transport_error" for row in failed)
    assert all(row["error_class"] == "ReadTimeout" for row in failed)
    assert all(float(row["elapsed_seconds"]) >= 1800 for row in failed)
    assert all(row["provider_input_tokens"] == "" for row in failed)


def test_offline_analysis_reproduces_committed_outputs(tmp_path):
    run_dir = tmp_path / "analysis"
    shutil.copytree(SAVED / "cases", run_dir / "cases")

    run.analyze(run_dir)

    assert (run_dir / "per_case.csv").read_bytes() == (SAVED / "per_case.csv").read_bytes()
    assert json.loads((run_dir / "summary.json").read_text(encoding="utf-8")) == json.loads(
        (SAVED / "summary.json").read_text(encoding="utf-8")
    )
    report = (run_dir / "report.md").read_text(encoding="utf-8")
    assert "4/6" in report
    assert "4/8" in report
    assert "900,000" in report
    assert "Document-length comparisons are pending" in report
    assert "1,800-second" in report
