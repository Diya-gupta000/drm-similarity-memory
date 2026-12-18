"""Synthetic responses only. No client, key or network is required."""
from dataclasses import replace
import unittest

from collector import Attempt, assess, collect_slot, load_trials, payload_hash, probe_issues, reconcile, summarize

TRIALS = load_trials()
PRESENT = next(trial for trial in TRIALS if trial.control == "present")
ABSENT = next(trial for trial in TRIALS if trial.control == "absent")
OTHER_CODE = "Z9Z9Z9"


def response(trial, text, *, number=1, finish="stop"):
    return Attempt(number, trial.payload_hash, 200, {
        "model": trial.model,
        "choices": [{"message": {"role": "assistant", "content": text}, "finish_reason": finish}],
        "usage": {"prompt_tokens": trial.prompt_tokens, "completion_tokens": 6},
    })


class CollectorTests(unittest.TestCase):
    def test_frozen_grid_and_budget(self):
        self.assertEqual(len(TRIALS), 60)
        self.assertEqual(len({t.trial_id for t in TRIALS}), 60)
        self.assertEqual(sum(t.prompt_tokens for t in TRIALS), 19_206_060)
        self.assertEqual(sum(t.max_tokens for t in TRIALS), 480)

    def test_present_code_and_wrong_code(self):
        self.assertEqual(assess(PRESENT, response(PRESENT, f"\n{PRESENT.expected}\t")).category, "CORRECT")
        self.assertEqual(assess(PRESENT, response(PRESENT, OTHER_CODE)).category, "WRONG CODE")

    def test_not_found_both_conditions(self):
        self.assertEqual(assess(PRESENT, response(PRESENT, "NOT FOUND")).category, "MISS")
        self.assertEqual(assess(ABSENT, response(ABSENT, "NOT FOUND")).category, "CORRECT")

    def test_absent_false_alarms(self):
        copied = assess(ABSENT, response(ABSENT, ABSENT.distractor))
        other = assess(ABSENT, response(ABSENT, OTHER_CODE))
        self.assertEqual(copied.category, "FALSE ALARM")
        self.assertTrue(copied.copied_distractor)
        self.assertEqual(other.category, "FALSE ALARM")
        self.assertFalse(other.copied_distractor)

    def test_empty(self):
        for text in (None, "", " \t\n"):
            with self.subTest(text=text):
                self.assertEqual(assess(PRESENT, response(PRESENT, text)).category, "EMPTY")

    def test_malformed(self):
        for text in ("z9z9z9", "Code Z9Z9Z9", "Z9Z9Z9.", "Z9Z9", "Ｚ９Ｚ９Ｚ９", "Z9Z9Z9\u200b",
                     "NOT  FOUND", "NOT\nFOUND", "not found"):
            with self.subTest(text=text):
                self.assertEqual(assess(ABSENT, response(ABSENT, text)).category, "INVALID FORMAT")

    def test_output_limit_takes_precedence_over_a_correct_string(self):
        attempt = response(PRESENT, PRESENT.expected, finish="length")
        self.assertEqual(assess(PRESENT, attempt).category, "OUTPUT LIMIT")
        self.assertFalse(reconcile(PRESENT, [attempt])["retry_due"])

    def test_abnormal_stop_reasons(self):
        for reason, expected in (("content_filter", "FILTERED"), ("tool_calls", "TOOL STOP"),
                                 (None, "ABNORMAL STOP"), ("unknown", "ABNORMAL STOP")):
            with self.subTest(reason=reason):
                result = assess(PRESENT, response(PRESENT, PRESENT.expected, finish=reason))
                self.assertEqual(result.category, expected)
                self.assertTrue(result.pause)

    def test_transient_attempts_exhaust_one_retry(self):
        for kwargs, category in (({"transport_error": "timeout"}, "TIMEOUT"),
                                 ({"http_status": 429}, "RATE LIMIT"),
                                 ({"http_status": 503}, "SERVER ERROR"),
                                 ({"transport_error": "transient_network"}, "TRANSPORT ERROR")):
            with self.subTest(category=category):
                first = Attempt(1, PRESENT.payload_hash, **kwargs)
                self.assertTrue(reconcile(PRESENT, [first])["retry_due"])
                self.assertEqual(reconcile(PRESENT, [first], closed=True)["outcome"].category, category)
                result = reconcile(PRESENT, [first, replace(first, number=2)])
                self.assertEqual(result["outcome"].category, category)
                self.assertTrue(result["outcome"].pause)
                self.assertFalse(result["retry_due"])

    def test_identical_retry_and_wait_hook(self):
        payload = {"messages": [{"role": "user", "content": "synthetic"}]}
        trial = replace(PRESENT, payload_hash=payload_hash(payload))
        actions = []

        def dispatch(number, request):
            actions.append((number, request))
            if number == 1:
                return Attempt(number, trial.payload_hash, 429, metadata={"retry_after": "3"})
            return response(trial, trial.expected, number=number)

        result = collect_slot(trial, payload, dispatch,
                              lambda event: actions.append(("wait", event.metadata["retry_after"])))
        self.assertEqual(result["outcome"].category, "CORRECT")
        self.assertEqual([entry[0] for entry in actions], [1, "wait", 2])
        self.assertEqual(actions[0][1], actions[2][1])
        self.assertEqual([v.category for _, v in result["accepted"]], ["RATE LIMIT", "CORRECT"])

    def test_response_error_and_auth_failure_do_not_retry(self):
        for event in (response(PRESENT, OTHER_CODE), response(PRESENT, None), response(PRESENT, "bad"),
                      Attempt(1, PRESENT.payload_hash, 401)):
            with self.subTest(event=event):
                self.assertFalse(reconcile(PRESENT, [event])["retry_due"])

    def test_late_response_and_duplicate_are_quarantined(self):
        timeout = Attempt(1, PRESENT.payload_hash, transport_error="timeout")
        late = response(PRESENT, PRESENT.expected)
        terminal = response(PRESENT, OTHER_CODE, number=2)
        duplicate = response(PRESENT, PRESENT.expected, number=3)
        result = reconcile(PRESENT, [timeout, late, terminal, duplicate], closed=True)
        self.assertEqual(result["outcome"].category, "WRONG CODE")
        self.assertEqual(result["dispatches"], 3)
        self.assertEqual(result["events"], 4)
        self.assertEqual([event for event, _ in result["quarantined"]], [late, duplicate])

    def test_multiple_successes_keep_first(self):
        first, duplicate = response(PRESENT, OTHER_CODE), response(PRESENT, PRESENT.expected, number=2)
        result = reconcile(PRESENT, [first, duplicate])
        self.assertEqual(result["outcome"].category, "WRONG CODE")
        self.assertEqual(result["quarantined"][0][0], duplicate)

    def test_changed_payload_and_out_of_order_attempt_stop(self):
        event = Attempt(1, "changed", http_status=429)
        self.assertEqual(reconcile(PRESENT, [event])["outcome"].category, "PAYLOAD MISMATCH")
        self.assertEqual(reconcile(PRESENT, [replace(event, number=2)])["outcome"].category,
                         "ATTEMPT SEQUENCE ERROR")

    def test_integrity_issues_precede_scoring(self):
        for path, value, category in (("prompt_tokens", PRESENT.prompt_tokens - 1, "PROMPT TOKEN MISMATCH"),
                                      ("completion_tokens", 9, "COMPLETION TOKEN MISMATCH"),
                                      ("completion_tokens", True, "COMPLETION TOKEN MISMATCH"),
                                      ("prompt_tokens", None, "UNVERIFIED USAGE")):
            with self.subTest(path=path, value=value):
                event = response(PRESENT, PRESENT.expected)
                event.body["usage"][path] = value
                result = assess(PRESENT, event)
                self.assertEqual(result.category, category)
                self.assertTrue(result.pause)
        event = response(PRESENT, PRESENT.expected)
        event.body["model"] = "unexpected"
        self.assertEqual(assess(PRESENT, event).category, "MODEL MISMATCH")

    def test_schema_and_reasoning_failures(self):
        for field, value, expected in (("role", "user", "SCHEMA ERROR"),
                                       ("content", [], "SCHEMA ERROR"),
                                       ("reasoning_content", "reasoning", "UNEXPECTED MESSAGE METADATA"),
                                       ("tool_calls", ["tool"], "UNEXPECTED MESSAGE METADATA")):
            with self.subTest(field=field):
                event = response(PRESENT, PRESENT.expected)
                event.body["choices"][0]["message"][field] = value
                self.assertEqual(assess(PRESENT, event).category, expected)

    def test_missing_and_denominators(self):
        present = [t for t in TRIALS if t.control == "present"][:5]
        events = {
            present[0].trial_id: [response(present[0], present[0].expected)],
            present[1].trial_id: [response(present[1], "malformed")],
            present[2].trial_id: [Attempt(1, present[2].payload_hash, http_status=429)],
            present[3].trial_id: [response(present[3], None)],
        }
        counts = summarize([*present, ABSENT], events)
        self.assertEqual(counts["present",]["accuracy"], (1, 3))
        self.assertEqual(counts["present",]["planned_success"], (1, 5))
        self.assertEqual(counts["present",]["MISSING"], 1)
        self.assertEqual(counts["present",]["RATE LIMIT"], 1)
        self.assertIsNone(counts["absent",]["accuracy"])

    def test_probe_format_not_accuracy_gate(self):
        wrong = response(PRESENT, OTHER_CODE)
        self.assertEqual(probe_issues(PRESENT, wrong), [])
        self.assertEqual(probe_issues(PRESENT, replace(wrong, metadata={"truncated": True})),
                         ["TRUNCATION INDICATOR"])
        self.assertEqual(probe_issues(PRESENT, response(PRESENT, "bad")), ["INVALID FORMAT"])
        self.assertEqual(probe_issues(PRESENT, response(PRESENT, PRESENT.expected, finish="length")),
                         ["OUTPUT LIMIT"])


if __name__ == "__main__":
    unittest.main()
