import json
from pathlib import Path

from tools import prepare_transformer_needle_stimuli as needle


def test_selection_is_complete_performance_blind_intersection():
    config = needle.load_config()
    manifest, selected = needle.load_selected_lists(config)
    assert manifest["selection_count"] == 51
    assert manifest["selection_seed"] is None
    assert manifest["performance_blind"] is True
    assert [row["list_id"] for row in manifest["exclusions"]] == ["Army", "Citizen", "City", "Rubber"]
    assert all(len(row["words"]) == 15 for row in selected)


def test_seed_pairing_and_separation():
    config = needle.load_config()
    first = needle.derive_numeric_seed(config["filler_master_seed"], "Anger", 1)
    assert first == needle.derive_numeric_seed(config["filler_master_seed"], "Anger", 1)
    assert first != needle.derive_numeric_seed(config["filler_master_seed"], "Anger", 2)
    assert first != config["later_inference_seed_reference_only"]
    assert needle.deterministic_digits(first, 0, 100) == needle.deterministic_digits(first, 0, 200)[:100]


def test_small_document_exact_offsets_and_contamination():
    config = needle.load_config()
    tokenizer, template = needle.load_tokenizer(config)
    _, selected = needle.load_selected_lists(config)
    list_record = selected[0]
    for filler_type in config["filler_conditions"]:
        seed = needle.derive_numeric_seed(config["filler_master_seed"], list_record["list_id"], 1) if filler_type == "numeric" else None
        record, document = needle.document_record(
            config, tokenizer, template, list_record, 32000, filler_type, 1, seed
        )
        assert record["document_tokens"] == 32000
        assert [row["realized_opening_tag_token"] for row in record["word_placement"]] == [
            32000 * position // 16 for position in range(1, 16)
        ]
        assert [match.group(1) for match in needle.re.finditer(r"<word>(.*?)</word>", document)] == list_record["words"]
        assert record["document_validation"]["critical_lure_occurrences"] == 0
        assert record["request_accounting"]["offline_arithmetic_fit"] is True


def test_frozen_output_if_present_is_internally_consistent():
    config = needle.load_config()
    out = needle.ROOT / config["output_directory"]
    summary_path = out / needle.OUTPUT_FILES["summary"]
    if not summary_path.exists():
        return
    summary = json.loads(summary_path.read_text())
    assert summary["planned_stimuli"] == 6120
    assert summary["selected_lists"] == 51
    assert summary["status"].endswith("no inference request sent")
