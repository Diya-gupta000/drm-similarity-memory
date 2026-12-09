"""Offline suffix tests for dispatch and archival boundaries."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from initial_batch import Blocked, RELEASE, replay, rows
from resume_experiment import FrozenPayloads, run_suffix, scoring_slots
from test_initial_batch import response

ROWS = rows(RELEASE / "trial_manifest.csv")
SLOTS = scoring_slots([ROWS[27], ROWS[35]])
PAYLOADS = FrozenPayloads(SLOTS)


class ResumeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        mask = os.umask(0o077)
        self.addCleanup(os.umask, mask)

    def events(self):
        return [json.loads(line) for line in (self.path / "attempts.jsonl").read_bytes().splitlines()]

    def run_mock(self, transport, slots=SLOTS):
        run_suffix(slots, PAYLOADS, self.path, transport, wait=lambda _: None)

    def test_normal_recognition_recall_and_duplicate_free_resume(self):
        dispatched = []
        def transport(body):
            slot = SLOTS[len(dispatched)]
            key = slot["call_id"]
            self.assertEqual(body, PAYLOADS[key])
            self.assertEqual(self.events()[-1]["event"], "start")
            self.assertEqual(self.events()[-1]["call_id"], key)
            dispatched.append(key)
            return response(slot)
        self.run_mock(transport)
        self.run_mock(lambda _: self.fail("Archived trial resent"))
        self.assertEqual(len(dispatched), 2)
        self.assertEqual(replay(SLOTS, self.path)["terminal"], 2)
        for start, finish in zip(self.events()[::2], self.events()[1::2]):
            stem = f"{start['call_id']}.1.received"
            self.assertEqual((self.path / stem).read_bytes(), (self.path / finish["response"]).read_bytes())
            self.assertEqual(json.loads((self.path / f"{stem}.json").read_text())["response_sha256"],
                             finish["response_sha256"])

    def test_missing_required_metadata_blocks_before_dispatch(self):
        for slot, field in ((SLOTS[0], "probe"), (SLOTS[1], "studied")):
            incomplete = dict(slot)
            del incomplete[field]
            with self.assertRaisesRegex(Blocked, "metadata"):
                self.run_mock(lambda _: self.fail("Incomplete trial dispatched"), [incomplete])
        self.assertFalse((self.path / "attempts.jsonl").exists())

    def assert_unverified_blocks_restart(self):
        self.assertEqual([e["event"] for e in self.events()], ["start"])
        with self.assertRaisesRegex(Blocked, "uncertain delivery"):
            self.run_mock(lambda _: self.fail("Unverified trial dispatched again"))

    def test_interrupt_during_request(self):
        def interrupt(_):
            raise InterruptedError("mock transport interruption")
        with self.assertRaises(InterruptedError):
            self.run_mock(interrupt)
        self.assert_unverified_blocks_restart()

    def test_interrupt_during_archive_write(self):
        with patch("resume_experiment.durable_file", side_effect=OSError("mock archive write failure")):
            with self.assertRaises(OSError):
                self.run_mock(lambda _: response(SLOTS[0]))
        self.assert_unverified_blocks_restart()

    def test_classifier_error_leaves_recoverable_received_reply(self):
        with patch("resume_experiment.classify_response", side_effect=ValueError("mock parser failure")):
            with self.assertRaises(ValueError):
                self.run_mock(lambda _: response(SLOTS[0]))
        stem = f"{SLOTS[0]['call_id']}.1.received"
        self.assertEqual((self.path / stem).read_bytes(), response(SLOTS[0])[1])
        self.assertTrue((self.path / f"{stem}.json").is_file())
        self.assert_unverified_blocks_restart()


if __name__ == "__main__":
    unittest.main()
