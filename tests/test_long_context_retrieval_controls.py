"""Offline tests for the synthetic long-context retrieval controls."""
import copy
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools/prepare_long_context_retrieval_controls.py"
SPEC = importlib.util.spec_from_file_location("long_context_controls", MODULE_PATH)
controls = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(controls)


@pytest.fixture(scope="module")
def assets():
    config = controls.load_config()
    tokenizer, template = controls.load_tokenizer(config)
    return config, tokenizer, template


def tiny_config(config):
    result = copy.deepcopy(config)
    result["model"]["context_window_tokens"] = 4096
    result["documents"].update(
        target_positions=[128, 256], total_document_tokens=2048,
        minimum_tokens_after_target_span=100,
    )
    return result


def test_default_configuration_pins_existing_retrieval_stack(assets):
    config, _, _ = assets
    assert config["model"]["identifier"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert config["model"]["endpoint"] == "https://integrate.api.nvidia.com/v1/chat/completions"
    assert config["documents"]["target_positions"] == [128000, 256000, 512000, 768000]
    assert config["documents"]["total_document_tokens"] == 900000
    assert config["documents"]["position_unit"] == "decimal tokens"
    assert config["protocol_target_audit"]["model_identifier"] == "Qwen/Qwen2.5-0.5B-Instruct"
    assert config["protocol_target_audit"]["api_endpoint"] is None
    assert config["protocol_target_audit"]["official_context_window_tokens"] == 32768
    assert controls.verify_tokenizer_assets(config) == config["tokenizer"]["files"]


def test_pair_is_exact_matched_and_repeatable(assets):
    original, tokenizer, template = assets
    config = tiny_config(original)
    filler = controls.deterministic_filler(2048 - 16, config["documents"]["seed"], "0123456789")
    first = controls.build_pair(128, filler, config, tokenizer, template)
    second = controls.build_pair(128, filler, config, tokenizer, template)
    assert first == second
    positive = first["conditions"]["present"]
    negative = first["conditions"]["absent"]
    assert positive["metrics"]["document_tokens"] == negative["metrics"]["document_tokens"] == 2048
    assert positive["metrics"]["target_first_token"] == negative["metrics"]["target_first_token"] == 128
    assert positive["metrics"]["target_span_tokens"] == negative["metrics"]["target_span_tokens"] == 15
    assert positive["marker_occurrences_in_document"] == 1
    assert negative["marker_occurrences_in_document"] == 0
    assert positive["retrieval_query_sha256"] == negative["retrieval_query_sha256"]
    assert positive["full_request_input_tokens_local"] == negative["full_request_input_tokens_local"]
    assert positive["local_context_fit"] and negative["local_context_fit"]


def test_full_document_tokenization_catches_length_or_offset_changes(assets):
    original, tokenizer, template = assets
    config = tiny_config(original)
    filler = controls.deterministic_filler(2048 - 16, config["documents"]["seed"], "0123456789")
    with pytest.raises(ValueError, match="has 2049 tokens"):
        controls.build_pair(128, filler + "7", config, tokenizer, template)


def test_config_rejects_unmatched_literals_or_trailing_margin(assets):
    original, _, _ = assets
    config = copy.deepcopy(original)
    config["documents"]["absent_literal"] += "X"
    with pytest.raises(ValueError, match="equal UTF-8 byte length"):
        controls.validate_config(config)
    config = copy.deepcopy(original)
    config["documents"]["total_document_tokens"] = 800000
    with pytest.raises(ValueError, match="trailing margin"):
        controls.validate_config(config)


def test_module_has_no_network_or_inference_path():
    source = MODULE_PATH.read_text(encoding="utf-8")
    assert "import requests" not in source
    assert "import urllib" not in source
    assert "from openai" not in source.lower()
    assert "chat.completions.create" not in source
