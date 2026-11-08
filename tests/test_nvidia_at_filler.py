import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import run_nvidia_at_filler as at
from tools import run_nvidia_filler_pilot as pilot


class AtFillerTests(unittest.TestCase):
    def setUp(self):
        self.items = pilot.read_lists()["Sleep"]
        self.material = {"items": self.items, "critical_lure": "sleep", "document": "@@ <word>bed</word> @@",
                         "payload": pilot.make_payload("@@ <word>bed</word> @@")}

    def test_fifteen_recovered_is_not_necessarily_ordered(self):
        reversed_score = at.score(", ".join(reversed(self.items)), self.material)
        duplicate_score = at.score(", ".join(self.items + ["bed"]), self.material)
        for score in [reversed_score, duplicate_score]:
            self.assertEqual(score["distinct_studied_recalled"], 15)
            self.assertFalse(score["exact_15_in_order"])
        self.assertIn("Returned original-position", reversed_score["strict_failure_details"])
        self.assertIn("Duplicates", duplicate_score["strict_failure_details"])
        self.assertTrue(duplicate_score["format_failure"])

    def test_at_copying_and_lure_counted_without_recall_credit(self):
        s = at.score("bed, sleep, @@@, text@@text", self.material)
        self.assertEqual(s["distinct_studied_recalled"], 1)
        self.assertEqual(s["critical_lure_intrusions"], 1)
        self.assertEqual(s["copied_at_sequence_count"], 2)
        self.assertEqual(s["copied_at_character_count"], 5)
        self.assertTrue(s["format_failure"])

    def test_shared_client_uses_separate_output_and_scorer(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            m = dict(self.material, document_tokens=20, full_request_tokens=40, positions=[])
            m["payload_sha256"] = pilot.sha(json.dumps(m["payload"], sort_keys=True))
            pilot.save(out / "material.json", m)
            call = {"call_id": "mock-at-1", "condition": "at", "material": "material.json", "smoke": True}
            pilot.save(out / "plan.json", {"calls": [call]})
            body = {"choices": [{"message": {"content": "bed, @@"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 40}}
            class Response:
                status_code = 200
                text = json.dumps(body)
            with patch.object(pilot, "load_key", return_value="test-secret-not-real"), \
                 patch("requests.post", return_value=Response()) as post:
                pilot.collect("smoke", output_dir=out, reporter=lambda: None, scorer=at.score)
                # Resume must not send completed calls, and call filtering must
                # never send a different cell accidentally.
                pilot.collect("all", output_dir=out, reporter=lambda: None, scorer=at.score)
                pilot.collect("all", output_dir=out, reporter=lambda: None, scorer=at.score,
                              only_call_ids={"not-scheduled"})
                post.assert_called_once()
            events = pilot.records(out / "events.jsonl")
            self.assertEqual([r["type"] for r in events], ["request", "result"])
            self.assertEqual(events[-1]["score"]["copied_at_sequence_count"], 1)
            self.assertNotIn("test-secret-not-real", (out / "events.jsonl").read_text())

    def test_prepared_inputs_match_original_pilot(self):
        self.assertTrue((at.OUT / "plan.json").exists(), "Prepare materials first")
        at.verify()


if __name__ == "__main__":
    unittest.main()
