"""Run the actual batch wrapper on exact payloads using an injected mock transport."""
from collections import Counter
import json
import os
from pathlib import Path
import tempfile
import unittest

from initial_batch import Blocked, CONFIG, load, replay, run

SLOTS, PAYLOADS, CHECKPOINT = load()


def response(slot, *, reason="stop", prompt_delta=0, total_delta=0, completion=1, headers=None):
    input_tokens = int(slot["prompt_tokens"]) + prompt_delta
    text = "NONE" if slot["task"] == "recall" else "NO"
    return 200, json.dumps(dict(model=CONFIG["model"],
        usage=dict(prompt_tokens=input_tokens,completion_tokens=completion,
                   total_tokens=input_tokens+completion+total_delta),
        choices=[dict(finish_reason=reason, message=dict(content=text))])).encode(), None, headers or {}


class InitialBatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="asi-51-mock-only-")
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        mask = os.umask(0o077)
        self.addCleanup(os.umask, mask)
        self.time = 100.0
        self.waits = []
        self.sent = []

    def wait(self, delay):
        self.time += delay
        self.waits.append(delay)

    def execute(self, answer, slots=SLOTS):
        requests = {slot["call_id"]:PAYLOADS[slot["call_id"]] for slot in slots}
        def transport(body):
            key = next(key for key, wire in requests.items() if wire == body)
            self.sent.append(key)
            return answer(key)
        run(slots, requests, self.path, transport, now=lambda:self.time, wait=self.wait)

    def test_all_seven_lengths_and_no_duplicate_restart(self):
        lookup = {r["call_id"]:r for r in SLOTS}
        self.assertEqual({int(r["document_tokens"]) for r in SLOTS},
                         {16000,32000,64000,128000,256000,512000,768000})
        self.execute(lambda key:response(lookup[key], reason="length" if key==SLOTS[-1]["call_id"] else "stop"))
        self.execute(lambda _:self.fail("Terminal slot was resent"))
        self.assertEqual(self.sent, [row["call_id"] for row in SLOTS])
        outcome = replay(SLOTS, self.path)
        self.assertEqual(outcome["terminal"], len(SLOTS))
        self.assertEqual(outcome["receipts"][-1]["finish"],"length")
        self.assertEqual(outcome["retries"],0)
        self.assertTrue(all(delay>=2.05-1e-9 for delay in self.waits))

    def test_429_retry_and_restart_between_attempts(self):
        slot = SLOTS[0]
        original_wait = self.wait
        def interrupted(_delay):
            raise InterruptedError()
        self.wait = interrupted
        with self.assertRaises(InterruptedError):
            self.execute(lambda _:(429,b"{}",None,{"retry-after":"11"}),[slot])
        self.wait = original_wait
        self.execute(lambda _:response(slot),[slot])
        self.assertEqual(len(self.sent),2)
        self.assertEqual(self.waits,[11])
        self.assertEqual(replay([slot],self.path)["retries"],1)

    def test_uncertain_delivery_does_not_repeat(self):
        def interrupted(_):
            raise InterruptedError()
        with self.assertRaises(InterruptedError):
            self.execute(interrupted,[SLOTS[0]])
        with self.assertRaisesRegex(Blocked,"uncertain delivery"):
            self.execute(lambda _:self.fail("Unreconciled attempt was sent again"),[SLOTS[0]])
        self.assertEqual(len(self.sent),1)

    def test_quota_and_account_stop(self):
        with self.assertRaisesRegex(Blocked,"quota_or_billing_signal"):
            self.execute(lambda _:(429,b'{"message":"quota exceeded"}',None,{}))
        self.assertEqual(len(self.sent),1)
        self.assertEqual(replay(SLOTS,self.path)["terminal"],0)

    def test_prompt_tokens_mismatch(self):
        self.assert_halt("response_integrity",prompt_delta=1)

    def test_total_tokens_mismatch(self):
        self.assert_halt("usage_total_mismatch",total_delta=1)

    def test_completion_tokens_above_cap(self):
        self.assert_halt("response_integrity",completion=1000)

    def test_input_truncation(self):
        self.assert_halt("truncation_indicator",headers={"x-truncated":"true"})

    def assert_halt(self, reason, **kwargs):
        with self.assertRaisesRegex(Blocked,reason):
            self.execute(lambda _:response(SLOTS[0],**kwargs))
        self.assertEqual(len(self.sent),1)
        self.assertEqual(replay(SLOTS,self.path)["terminal"],0)

    def test_retry_wait_exceeding_cap(self):
        with self.assertRaisesRegex(Blocked,"retry pause"):
            self.execute(lambda _:(503,b"{}",None,{"retry-after":"121"}))
        self.assertEqual(len(self.sent),1)

    def test_cumulative_retry_cap(self):
        slots = SLOTS[:13]
        lookup = {r["call_id"]:r for r in slots}
        counts = Counter()
        def transport(key):
            counts[key]+=1
            if counts[key]==1:
                return 429,b"{}",None,{}
            return response(lookup[key])
        with self.assertRaisesRegex(Blocked,"retry pause"):
            self.execute(transport,slots)
        report = replay(slots,self.path)
        self.assertEqual((report["terminal"],report["retries"],len(self.sent)),(12,12,25))

    def test_raw_archive_tamper_blocks_replay(self):
        slot = SLOTS[0]
        self.execute(lambda _:response(slot),[slot])
        (self.path/f"{slot['call_id']}.1.response").write_bytes(b"tampered")
        with self.assertRaisesRegex(Blocked,"Archive hash mismatch"):
            replay([slot],self.path)


if __name__=="__main__":
    unittest.main()
