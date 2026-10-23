"""Focused offline checks for the synthetic Qwen smoke-test scaffold."""

import json
import tempfile
import unittest
from pathlib import Path

from tools.qwen_smoke_test import (
    BLOCKED_PROTOCOL_FIELDS,
    EXPECTED_DOCUMENT_BUDGETS,
    EXPECTED_MODEL_ID,
    base_log_record,
    build_audit_records,
    construct_fresh_messages,
    load_and_verify_fixtures,
    parse_recall_diagnostic,
    parse_recognition_diagnostic,
    verify_independent_construction,
    write_jsonl,
)


class QwenSmokeTestTests(unittest.TestCase):
    def test_synthetic_fixtures_have_15_words_and_no_lure_or_foil_leakage(self) -> None:
        verification = load_and_verify_fixtures()
        self.assertTrue(verification["verified"])
        self.assertEqual(verification["fixture_count"], 2)

    def test_recognition_accepts_only_one_bare_case_insensitive_label(self) -> None:
        for raw, expected in (("YES", "YES"), (" no ", "NO"), ("UnKnOwN", "UNKNOWN")):
            with self.subTest(raw=raw):
                parsed = parse_recognition_diagnostic(raw)
                self.assertTrue(parsed.is_valid_under_smoke_policy)
                self.assertEqual(parsed.parsed_response, expected)
                self.assertEqual(parsed.validity_flags, ())

    def test_recognition_keeps_unknown_distinct_from_invalid_and_empty(self) -> None:
        explicit = parse_recognition_diagnostic("unknown")
        invalid = parse_recognition_diagnostic("perhaps")
        empty = parse_recognition_diagnostic("")
        self.assertEqual(explicit.parsed_response, "UNKNOWN")
        self.assertTrue(explicit.is_valid_under_smoke_policy)
        self.assertIsNone(invalid.parsed_response)
        self.assertEqual(invalid.validity_flags, ("no_allowed_label",))
        self.assertIsNone(empty.parsed_response)
        self.assertEqual(empty.validity_flags, ("empty_output",))

    def test_recognition_rejects_punctuation_explanation_and_multiple_answers(self) -> None:
        cases = {
            "Yes.": "surrounding_punctuation",
            "Yes, because I saw it.": "explanatory_or_extra_text",
            "YES NO": "multiple_answers",
            "UNKNOWN UNKNOWN": "multiple_answers",
        }
        for raw, flag in cases.items():
            with self.subTest(raw=raw):
                parsed = parse_recognition_diagnostic(raw)
                self.assertFalse(parsed.is_valid_under_smoke_policy)
                self.assertIsNone(parsed.parsed_response)
                self.assertIn(flag, parsed.validity_flags)

    def test_recall_preserves_all_items_including_duplicates_and_empty_items(self) -> None:
        parsed = parse_recall_diagnostic(" copper, fern, fern,, moun- ")
        self.assertEqual(
            parsed.raw_items,
            (" copper", " fern", " fern", "", " moun- "),
        )
        self.assertEqual(
            parsed.parsed_words,
            ("copper", "fern", "fern", "", "moun-"),
        )
        self.assertIn("duplicate_item", parsed.validity_flags)
        self.assertIn("empty_item", parsed.validity_flags)
        self.assertIn("incomplete_or_nonword_item", parsed.validity_flags)
        self.assertIsNone(parsed.protocol_validity)

    def test_recall_flags_bullets_explanations_and_empty_output(self) -> None:
        bullets = parse_recall_diagnostic("- copper\n- fern")
        explanation = parse_recall_diagnostic("Words: copper, fern")
        empty = parse_recall_diagnostic("")
        self.assertIn("bullets", bullets.validity_flags)
        self.assertIn("extra_explanation_or_noncomma_structure", bullets.validity_flags)
        self.assertIn("extra_explanation_or_noncomma_structure", explanation.validity_flags)
        self.assertEqual(empty.validity_flags, ("empty_output",))

    def test_fresh_request_constructor_has_no_history_argument_or_shared_objects(self) -> None:
        template = (
            {"role": "system", "content": "synthetic"},
            {"role": "user", "content": "{document}: {probe}"},
        )
        first = construct_fresh_messages(template, {"document": "one", "probe": "a"})
        second = construct_fresh_messages(template, {"document": "two", "probe": "b"})
        self.assertIsNot(first, second)
        self.assertIsNot(first[0], second[0])
        first.append({"role": "assistant", "content": "prior answer"})
        self.assertEqual(len(second), 2)
        self.assertTrue(verify_independent_construction()["independent"])

    def test_audit_is_fail_closed_and_never_claims_generation_or_capacity(self) -> None:
        records = build_audit_records()
        audit = records[0]
        self.assertEqual(audit["status"], "BLOCKED")
        self.assertEqual(audit["specified_model_identifier"], EXPECTED_MODEL_ID)
        self.assertEqual(
            tuple(audit["specified_document_budgets"]), EXPECTED_DOCUMENT_BUDGETS
        )
        self.assertEqual(audit["blockers"], list(BLOCKED_PROTOCOL_FIELDS))
        self.assertFalse(audit["runtime"]["model_loaded"])
        self.assertIsNone(audit["resolved_model_revision"])
        capacity = [r for r in records if r["condition"].startswith("capacity_")]
        self.assertEqual(len(capacity), 3)
        self.assertTrue(all(r["status"] == "BLOCKED_NOT_RUN" for r in capacity))

    def test_every_jsonl_record_has_required_machine_readable_fields(self) -> None:
        required = set(base_log_record("run", "condition"))
        records = build_audit_records()
        self.assertTrue(records)
        for record in records:
            self.assertTrue(required.issubset(record), record["condition"])
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "smoke.jsonl"
            write_jsonl(records, path)
            decoded = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(len(decoded), len(records))
        self.assertTrue(all(record["synthetic_only"] for record in decoded))


if __name__ == "__main__":
    unittest.main()
