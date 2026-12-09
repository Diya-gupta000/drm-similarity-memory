"""Offline tests. All service behavior is supplied by test doubles."""
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from live_collector import (Blocked, archive, check_limits, credential, finish_attempt,
                            payload_hash, retry_deadline, run_collection, run_trial, send)
from collector import load_trials


class TransportTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name) / "private"
        self.payload = {"messages": [{"role": "user", "content": "synthetic only"}]}
        self.trial = replace(load_trials()[0], payload_hash=payload_hash(self.payload))
        self.config = dict(minimum_start_interval_seconds=2, timeout_seconds=30,
                           authorized_requests=124, authorized_input_tokens=39692524,
                           authorized_output_tokens=992)
        self.clock = 1000
        self.waits = []

    def now(self):
        return self.clock

    def wait(self, seconds):
        self.waits.append(seconds)
        self.clock += seconds

    def reply(self, prompt_tokens=None, headers=None):
        body = {"model": self.trial.model,
                "usage": {"prompt_tokens": self.trial.prompt_tokens if prompt_tokens is None else prompt_tokens,
                          "completion_tokens": 6},
                "choices": [{"finish_reason": "stop",
                             "message": {"role": "assistant", "content": self.trial.expected}}]}
        return 200, json.dumps(body).encode(), None, headers or {}

    def run_slot(self, db, transport, *, probe=False):
        return run_trial(db, self.trial, self.payload, self.config, transport,
                         probe=probe, now=self.now, wait=self.wait)

    def test_retry_wait_exact_payload_and_archives(self):
        requests = []

        def dispatch(request, timeout):
            self.assertEqual(timeout, 30)
            requests.append(request)
            return ((429, b'{"error":"slow down"}', None, {"retry-after": "7"})
                    if len(requests) == 1 else self.reply())

        with archive(self.path) as db:
            receipt = self.run_slot(db, dispatch, probe=True)
            rows = db.execute("SELECT request, status, response, metadata FROM attempts ORDER BY number").fetchall()
            self.assertEqual([row[1] for row in rows], [429, 200])
            self.assertEqual(rows[0][2], b'{"error":"slow down"}')
            self.assertEqual(json.loads(rows[0][3])["retry-after"], "7")
            self.assertEqual(receipt["attempts"], 2)
            self.assertTrue(receipt["probe_passed"])
        self.assertEqual(requests, [rows[0][0], rows[0][0]])
        self.assertEqual(self.waits, [0, 7])
        self.assertEqual((self.path / "collection.sqlite3").stat().st_mode & 0o077, 0)

    def test_resume_after_terminal_never_resends(self):
        with archive(self.path) as db:
            first = self.run_slot(db, lambda *_: self.reply())
        with archive(self.path) as db:
            second = self.run_slot(db, lambda *_: self.fail("unexpected dispatch"))
        self.assertEqual(first, second)

    def test_interrupted_dispatch_is_not_automatically_replayed(self):
        def interrupt(*_):
            raise KeyboardInterrupt
        with archive(self.path) as db, self.assertRaises(KeyboardInterrupt):
            self.run_slot(db, interrupt)
        with archive(self.path) as db, self.assertRaisesRegex(Blocked, "unknown delivery"):
            self.run_slot(db, lambda *_: self.fail("unexpected dispatch"))

    def test_duplicate_quarantine_never_overwrites(self):
        with archive(self.path) as db:
            self.run_slot(db, lambda *_: self.reply())
            original = db.execute("SELECT response FROM attempts").fetchone()[0]
            finish_attempt(db, self.trial.trial_id, 1, 200, b"duplicate", None, {}, self.now())
            self.assertEqual(db.execute("SELECT response FROM attempts").fetchone()[0], original)
            self.assertEqual(db.execute("SELECT response FROM quarantine").fetchone()[0], b"duplicate")

    def test_token_and_truncation_gates_stop(self):
        for n, response, expected in (
            (1, self.reply(1), "PROMPT TOKEN MISMATCH"),
            (2, self.reply(headers={"x-truncated": "true"}), "TRUNCATION INDICATOR"),
        ):
            with archive(self.path.with_name(f"private-{n}")) as db:
                with self.assertRaisesRegex(Blocked, expected):
                    self.run_slot(db, lambda *_: response, probe=True)
                receipt = json.loads(db.execute("SELECT receipt FROM outcomes").fetchone()[0])
                self.assertFalse(receipt["probe_passed"])

    def test_request_budget_prevents_retry_without_capacity(self):
        self.config["authorized_requests"] = 1
        calls = []
        with archive(self.path) as db, self.assertRaisesRegex(Blocked, "budget exhausted"):
            self.run_slot(db, lambda *_: (calls.append(1) or (429, b"", None, {})))
        self.assertEqual(len(calls), 1)

    def test_two_transient_failures_stop(self):
        with archive(self.path) as db, self.assertRaisesRegex(Blocked, "TIMEOUT"):
            self.run_slot(db, lambda *_: (None, b"", "timeout", {}))
        with archive(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 2)

    def test_credential_never_echoed_by_mock_transport(self):
        key = "nvapi-" + "A" * 30
        with patch("live_collector.http.client.HTTPSConnection") as factory:
            connection = factory.return_value
            response = connection.getresponse.return_value
            response.status = 200
            response.getheaders.return_value = [("Authorization", key), ("x-request-id", key)]
            response.read.return_value = key.encode()
            status, raw, error, metadata = send(b"frozen request", key, 1)
            self.assertEqual(status, 200)
            self.assertIsNone(error)
            self.assertEqual(raw, b"[REDACTED]")
            self.assertEqual(metadata, {"x-request-id": "[REDACTED]", "credential_redacted": True})
            self.assertEqual(connection.request.call_args.args[:2], ("POST", "/v1/chat/completions"))
            self.assertEqual(connection.request.call_args.kwargs["body"], b"frozen request")

    def test_limits_and_key_fail_closed(self):
        key = "nvapi-" + "A" * 30
        self.assertEqual(credential({"NVIDIA_API_KEY": key}, self.path / ".env"), key)
        with self.assertRaisesRegex(Blocked, "format"):
            credential({"NVIDIA_API_KEY": "bad key"}, self.path / ".env")
        with self.assertRaisesRegex(Blocked, "Account evidence"):
            check_limits(self.config, 100)
        with self.assertRaisesRegex(Blocked, "max_request_bytes"):
            check_limits(dict(self.config, reviewed_by="reviewer", account_evidence="record",
                              max_request_bytes=99), 100)

    def test_failed_first_probe_blocks_second_probe_and_baseline(self):
        calls = []

        def dispatch(*_):
            calls.append(1)
            return self.reply(1)

        with archive(self.path) as db, self.assertRaisesRegex(Blocked, "PROMPT TOKEN MISMATCH"):
            run_collection(db, [(self.trial, self.payload)] * 2, [(self.trial, self.payload)],
                           self.config, dispatch, include_baseline=True)
        self.assertEqual(calls, [1])

    def test_truncated_baseline_never_receives_correct_score(self):
        with archive(self.path) as db, self.assertRaisesRegex(Blocked, "TRUNCATION INDICATOR"):
            self.run_slot(db, lambda *_: self.reply(headers={"x-truncation-warning": "cropped"}))
        with archive(self.path) as db:
            receipt = json.loads(db.execute("SELECT receipt FROM outcomes").fetchone()[0])
            self.assertEqual(receipt["outcome"]["category"], "TRUNCATION INDICATOR")

    def test_retry_after_date_and_bad_value(self):
        self.assertEqual(retry_deadline({"retry-after": "Thu, 01 Jan 1970 00:17:00 GMT"}, 1000, 2), 1020)
        with self.assertRaisesRegex(Blocked, "Invalid Retry-After"):
            retry_deadline({"retry-after": "invalid"}, 1000, 2)


if __name__ == "__main__":
    unittest.main()
