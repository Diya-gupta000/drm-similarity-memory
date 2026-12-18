"""Mock-only tests. The runner never receives an NVIDIA key."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import collector_v1 as runner


def response(slot, text, finish="stop", delta=0):
    return 200, json.dumps(dict(model=runner.CONFIG["model"],
                                usage=dict(prompt_tokens=int(slot["prompt_tokens"]) + delta,
                                           completion_tokens=1),
                                choices=[dict(message=dict(content=text), finish_reason=finish)])).encode(), None, {}


class CollectorTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name)
        self.archive = self.scratch / "log"
        self.archive.mkdir(mode=0o700)
        mask = os.umask(0o077)
        self.addCleanup(os.umask, mask)
        self.clock = 100.
        self.intervals = []
        self.sent = []
        self.payload = b'{"mock": true}'
        self.slot = dict(call_id="test-slot", dispatch_index=1, payload_sha256=runner.sha(self.payload),
                         prompt_tokens=128135, max_output_tokens=8, task="recognition")

    def wait(self, seconds):
        self.intervals.append(seconds)
        self.clock += seconds

    def collect(self, generator, slots=None, payloads=None, gate=False):
        slots = slots or [self.slot]
        payloads = payloads or {self.slot["call_id"]: self.payload}

        def transport(payload):
            self.sent.append(payload)
            return next(generator)

        runner.collect(slots, payloads, self.archive, transport, gate=gate,
                       now=lambda: self.clock, wait=self.wait)

    def events(self):
        return [json.loads(line) for line in (self.archive / "attempts.jsonl").read_text().splitlines()]

    def test_exact_four_gates_and_idempotent_restart(self):
        import sys
        from prepare_gates import main
        materials = self.scratch / "materials"
        with patch.object(sys, "argv", ["prepare_gates", str(materials)]):
            main()
        slots, payloads = runner.gate_inputs(materials)
        self.collect(iter(response(slot, slot["expected"]) for slot in slots), slots, payloads, gate=True)
        self.collect(iter(()), slots, payloads, gate=True)
        self.assertEqual(self.sent, list(payloads.values()))
        self.assertEqual([row["classification"] for row in self.events()[1::2]], ["gate_pass"] * 4)
        self.assertTrue(all(interval >= 2.05 - 1e-9 for interval in self.intervals))

    def test_gate_never_retries(self):
        gate = {**self.slot, "expected": "YES"}
        with self.assertRaises(runner.Blocked):
            self.collect(iter([(503, b"", None, {})]), [gate], gate=True)
        with self.assertRaises(runner.Blocked):
            self.collect(iter(()), [gate], gate=True)
        self.assertEqual(len(self.sent), 1)

    def test_retry_and_terminal_malformed_replay(self):
        self.collect(iter([(429, b"", None, {"Retry-After": "11"}), response(self.slot, "YES.")]))
        self.collect(iter(()))
        self.assertEqual(len(self.sent), 2)
        self.assertEqual(self.intervals, [11])
        self.assertEqual(self.events()[-1]["classification"], "invalid_format")

    def test_ambiguous_restart_blocks(self):
        with self.assertRaises(StopIteration):
            self.collect(iter(()))
        with self.assertRaisesRegex(runner.Blocked, "uncertain delivery"):
            self.collect(iter(()))
        self.assertEqual(len(self.sent), 1)

    def test_restart_between_retriable_response_and_retry(self):
        with patch.object(self, "wait", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.collect(iter([(None, b"", "timeout", {})]))
        self.collect(iter([response(self.slot, "NO")]))
        self.assertEqual(self.intervals, [10])
        self.assertEqual(self.sent, [self.payload, self.payload])
        from archive import project
        with patch("archive.read_csv", return_value=[self.slot]):
            terminal, = project(self.archive)
        self.assertEqual(terminal["text"], "NO")
        self.assertTrue(terminal["integrity_ok"])

    def test_hash_mismatch_prevents_dispatch(self):
        with self.assertRaisesRegex(runner.Blocked, "digest mismatch"):
            self.collect(iter(()), payloads={self.slot["call_id"]: b"modified"})
        self.assertFalse(self.sent)
        self.assertFalse((self.archive / "attempts.jsonl").exists())

    def test_integrity_mismatch_blocks(self):
        with self.assertRaisesRegex(runner.Blocked, "response_integrity"):
            self.collect(iter([response(self.slot, "YES", delta=1)]))
        self.assertEqual(len(self.sent), 1)

    def test_retry_wait_cap_and_restart(self):
        with self.assertRaisesRegex(runner.Blocked, "retry pause"):
            self.collect(iter([(503, b"", None, {"retry-after": "121"})]))
        with self.assertRaisesRegex(runner.Blocked, "retry pause"):
            self.collect(iter(()))
        self.assertEqual(len(self.sent), 1)

    def test_quota_signal_blocks_without_retry(self):
        with self.assertRaisesRegex(runner.Blocked, "quota"):
            self.collect(iter([(429, b'{"error":"quota exceeded"}', None, {})]))
        self.assertEqual(len(self.sent), 1)

    def test_capped_is_terminal(self):
        self.collect(iter([response(self.slot, "YES", finish="length")]))
        self.collect(iter(()))
        self.assertEqual(self.events()[-1]["classification"], "output_limited")


if __name__ == "__main__":
    unittest.main()
