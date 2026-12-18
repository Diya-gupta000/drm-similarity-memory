"""Offline checks for the real-generation Qwen smoke runner."""

import json
import unittest

from tools.qwen_smoke_test import FIXTURE_PATH
from tools.run_qwen_smoke import (
    DEFAULT_CONFIG_PATH,
    _finish_information,
    _task_definitions,
    load_smoke_inputs,
    provenance_path,
    summarize_generation_records,
)


class RunQwenSmokeTests(unittest.TestCase):
    def test_config_is_pinned_and_explicitly_provisional(self) -> None:
        config, fixtures = load_smoke_inputs(DEFAULT_CONFIG_PATH, FIXTURE_PATH)
        self.assertEqual(
            config["status"],
            "provisional_technical_smoke_only_not_experimental_protocol",
        )
        self.assertEqual(config["model"]["identifier"], "Qwen/Qwen2.5-0.5B-Instruct")
        self.assertRegex(config["model"]["revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(
            config["model"]["revision"], config["model"]["tokenizer_revision"]
        )
        self.assertEqual(config["documents"]["token_budgets"], [512, 2048, 4096])
        self.assertEqual(len(fixtures), 2)

    def test_config_has_exact_saved_prompts_and_separate_output_limits(self) -> None:
        config = json.loads(DEFAULT_CONFIG_PATH.read_text())
        self.assertIn("{document}", config["messages"]["recall"][1]["content"])
        self.assertNotIn("{probe}", config["messages"]["recall"][1]["content"])
        self.assertIn("{document}", config["messages"]["recognition"][1]["content"])
        self.assertIn("{probe}", config["messages"]["recognition"][1]["content"])
        self.assertEqual(config["generation"]["recall"]["max_new_tokens"], 128)
        self.assertEqual(config["generation"]["recognition"]["max_new_tokens"], 8)
        self.assertFalse(config["generation"]["shared"]["do_sample"])

    def test_call_plan_has_four_full_and_two_zero_word_fresh_calls(self) -> None:
        _, fixtures = load_smoke_inputs(DEFAULT_CONFIG_PATH, FIXTURE_PATH)
        fixture = fixtures[0]
        full = _task_definitions(fixture, "full_list", 7)
        zero = _task_definitions(fixture, "zero_word", 7)
        self.assertEqual(len(full), 4)
        self.assertEqual(len(zero), 2)
        self.assertEqual([task["probe_type"] for task in full], [
            "recall", "studied_word", "critical_lure", "unrelated_foil"
        ])
        self.assertEqual([task["probe_type"] for task in zero], [
            "critical_lure", "unrelated_foil"
        ])

    def test_finish_information_distinguishes_eos_limit_and_unknown_stop(self) -> None:
        self.assertEqual(
            _finish_information([10, 20], {20}, 8)["finish_reason"], "eos_token"
        )
        limited = _finish_information(list(range(8)), {99}, 8)
        self.assertEqual(limited["finish_reason"], "max_new_tokens")
        self.assertTrue(limited["reached_output_limit"])
        self.assertEqual(
            _finish_information([10], {99}, 8)["finish_reason"],
            "stopped_without_exposed_reason",
        )

    def test_provenance_path_accepts_relative_cli_paths(self) -> None:
        self.assertEqual(
            provenance_path(DEFAULT_CONFIG_PATH.relative_to(DEFAULT_CONFIG_PATH.parents[1])),
            "experiments/qwen_smoke_config.json",
        )

    def test_generation_summary_separates_labels_format_and_limit_hits(self) -> None:
        base = {
            "fresh_message_history": True,
            "prior_messages_supplied": False,
            "fresh_generation_state": True,
            "past_key_values_supplied": False,
            "exact_request": [{"role": "system"}, {"role": "user"}],
            "document_budget": 512,
            "token_counts": {"document": 512},
            "input_integrity": {
                "tokenizer_truncation_requested": False,
                "runtime_truncation_observed": False,
            },
            "finish_information": {"reached_output_limit": False},
        }
        recognition = {
            **base,
            "task": "recognition",
            "parsed_response": "UNKNOWN",
            "parser_details": {"is_valid_under_smoke_policy": True},
        }
        recall = {
            **base,
            "task": "recall",
            "parsed_response": {"parsed_words": ["one"]},
            "parser_details": {"conforms_to_smoke_format": False},
            "finish_information": {"reached_output_limit": True},
        }
        summary = summarize_generation_records([recognition, recall])
        self.assertEqual(summary["recognition"]["labels"]["UNKNOWN"], 1)
        self.assertEqual(summary["recall"]["format_flagged_under_smoke_policy"], 1)
        self.assertEqual(summary["recall"]["output_limit_hits"], 1)


if __name__ == "__main__":
    unittest.main()
