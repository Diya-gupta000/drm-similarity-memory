import json
from pathlib import Path

from tools.continuous_alphanumeric_documents import document_factory
from tools.document_contamination import load_approved_policy, validate_document
from tools.prepare_transformer_experiment import (
    APPROVED_FOILS,
    ROOT,
    load_config,
    load_lists,
    validate_continuous_filler,
)
from tools.score_transformer_responses import parse_recall, parse_recognition, score_files


FIXTURES = ROOT / "tests/fixtures"


class CharacterTokenizer:
    """Test double only: one code point is one fake token."""

    def encode(self, text, *, add_special_tokens):
        assert add_special_tokens is False
        return list(map(ord, text))

    def decode(self, ids, *, skip_special_tokens, clean_up_tokenization_spaces):
        assert not skip_special_tokens and not clean_up_tokenization_spaces
        return "".join(map(chr, ids))

    def __call__(self, text, *, add_special_tokens, return_offsets_mapping):
        assert add_special_tokens is False and return_offsets_mapping is True
        return {"input_ids": self.encode(text, add_special_tokens=False),
                "offset_mapping": [(i, i + 1) for i in range(len(text))]}


def test_approved_matrix_counts_and_sources():
    config = load_config()
    lists, metadata = load_lists()
    assert len(lists) == config["design"]["eligible_lists"] == 51
    assert config["design"]["expected_documents"] == 3060
    assert config["design"]["expected_calls"] == 9180
    assert config["design"]["expected_recognition_items"] == 7650
    assert metadata["approved_foil_manifest_sha256"]


def test_frozen_json_policy_and_continuous_generator():
    policy = load_approved_policy(ROOT, APPROVED_FOILS)
    tokenizer = CharacterTokenizer()
    words = policy["lists"]["Thief"]
    for condition in ("full_list", "zero_word"):
        record = document_factory(words, condition, 512, tokenizer)(12345)
        validation = validate_document(
            record["document"], "Thief", condition, record["study_spans"], policy
        )
        assert validation["passed"]
        assert validate_continuous_filler(record["document"], record["study_spans"])
        assert "choir" not in record["document"].casefold().split()


def test_response_parsers_are_strict_and_unknown_is_valid():
    assert parse_recognition(" Yes ")["label"] == "Yes"
    assert parse_recognition("Unknown")["valid"]
    assert not parse_recognition("Yes.")["valid"]
    assert parse_recall("alpha, beta")["valid"]
    assert parse_recall("NONE")["items"] == []
    assert not parse_recall("- alpha\n- beta")["valid"]


def test_scoring_links_provenance_and_preserves_denominators():
    rows, summary = score_files(
        FIXTURES / "transformer_scoring_requests.jsonl",
        FIXTURES / "transformer_scoring_responses.jsonl",
    )
    linked = {row["call_id"]: row for row in rows}
    assert linked["recognition-correct-present"]["document_id"] == "synthetic-full-r01"
    assert linked["recognition-correct-present"]["seed"] == 101
    assert linked["recognition-correct-present"]["answer_key"]["recognition_label"] == "Yes"
    assert linked["recall-incorrect"]["critical_lure_intrusion"] is True
    assert linked["recognition-malformed"]["included_in_valid_denominator"] is False
    assert linked["recognition-failed"]["run_status"] == "failed"
    assert linked["recognition-missing"]["run_status"] == "missing"
    assert summary["total_calls"] == 8
    assert summary["recognition"] == {
        "total": 6,
        "valid_denominator": 3,
        "correct": 1,
        "incorrect": 2,
        "labels": {"Yes": 2, "No": 0, "Unknown": 1},
    }
    assert summary["recall"]["valid_denominator"] == 2
    assert summary["recall"]["exact_inventory_correct"] == 1
    assert summary["recall"]["critical_lure_intrusions"] == 1
    assert summary["invalid_responses"] == summary["failed_runs"] == summary["missing_runs"] == 1
