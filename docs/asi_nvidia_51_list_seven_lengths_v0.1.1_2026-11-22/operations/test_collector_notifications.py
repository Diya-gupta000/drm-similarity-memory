import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import collector_notifications as watcher


class NotificationTests(unittest.TestCase):
    def setUp(self):
        self.status = dict(state="running", total=4284, completed=1657,
                           unattempted=2616, unresolved=["trial.1"])

    def test_provider_and_network_stops_require_intervention(self):
        for reason in ("HTTP 429", "Authorization failed", "Six network probes exhausted"):
            event = watcher.notification(dict(self.status, stopped=reason), "process", 0)
            self.assertEqual(event[1], reason)
            self.assertIn("Manual", event[2])
            self.assertIn("1657/4284 valid, 2616 unattempted, 1 unresolved",
                          watcher.message_for(self.status, *event[1:]))

    def test_power_pause_and_unexpected_exit(self):
        status = dict(self.status, state="paused", power_wait_reason="low battery")
        self.assertIn("Automatically", watcher.notification(status, "process", 0)[2])
        self.assertIsNone(watcher.notification(status, None, 1))
        self.assertEqual(watcher.notification(status, None, 2)[0], "exit")

    def test_first_pass_and_validation(self):
        self.assertEqual(watcher.notification(dict(self.status, state="first-pass-finished"), None, 2)[0],
                         "first-pass")
        self.assertEqual(watcher.notification(dict(self.status, completed=4284), "process", 0)[0],
                         "validated")

    def test_rate_limit_transitions(self):
        status = dict(self.status, provider_cooldown_attempt="trial.1",
                      provider_cooldown_until_unix=120)
        self.assertEqual(watcher.notification(status, "process", 0)[0], "cooldown:trial.1")
        status.update(provider_cooldown_until_unix=None, provider_cooldown_resumed_attempt="trial.1")
        self.assertEqual(watcher.notification(status, "process", 0)[0], "resumed:trial.1")
        status["stopped"] = "Three HTTP 429 responses; manual review required"
        self.assertTrue(watcher.notification(status, None, 2)[0].startswith("stop:"))

    def test_process_filter(self):
        listing = (f"111 Fri Dec 4 14:35:01 2026 /bin/zsh {watcher.COLLECTOR} --authorization a\n"
                   f"222 Fri Dec 4 14:35:03 2026 /usr/bin/python3 {watcher.COLLECTOR} --authorization a\n")
        with patch.object(watcher.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, listing)):
            self.assertTrue(watcher.running_collector().startswith("222 "))

    def test_persisted_deduplication(self):
        with tempfile.TemporaryDirectory() as folder:
            status, state = [Path(folder) / name for name in ("status.json", "state.json")]
            status.write_text(json.dumps(dict(self.status, stopped="HTTP 429")))
            messages = []
            for _ in range(2):
                with patch.object(watcher, "running_collector", return_value=None), \
                        patch.object(watcher.time, "sleep", side_effect=KeyboardInterrupt):
                    with self.assertRaises(KeyboardInterrupt):
                        watcher.watch(status, state, lambda *args: messages.append(args))
            self.assertEqual(len(messages), 1)
