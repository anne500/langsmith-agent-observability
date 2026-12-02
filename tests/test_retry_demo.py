"""Offline behavioral checks using the real LangSmith/LangChain integrations."""

import unittest
from unittest.mock import patch
from langsmith import tracing_context

import retry_demo
from trace_agent import DemoToolError, fail_demo, retry_ci_lookup, word_count


class RetryTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(tracing_context(enabled=False))

    @patch("retry_demo.sleep")
    def test_transient_recovers(self, pause):
        result = retry_ci_lookup.invoke({"mode": "transient"})
        self.assertEqual(result["status"], "recovered")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["evidence"], retry_demo.LOG_LINE)
        self.assertEqual([x["status"] for x in result["history"]], ["error", "success"])
        pause.assert_called_once_with(0.5)

    @patch("retry_demo.sleep")
    def test_persistent_stops_and_abstains(self, pause):
        result = retry_ci_lookup.invoke({"mode": "persistent"})
        self.assertEqual(result["status"], "exhausted")
        self.assertEqual(result["attempts"], 3)
        self.assertIsNone(result["evidence"])
        self.assertEqual(len(result["history"]), 3)
        self.assertEqual([c.args[0] for c in pause.call_args_list], [0.5, 1.0])

    @patch("retry_demo.sleep")
    def test_counter_resets_per_invocation(self, _):
        for _ in range(2):
            self.assertEqual(retry_demo.retry_lookup("transient")["attempts"], 2)

    @patch("retry_demo.lookup_attempt", side_effect=ValueError("not transient"))
    def test_other_errors_are_not_retried(self, attempt):
        with self.assertRaisesRegex(ValueError, "not transient"):
            retry_demo.retry_lookup("transient")
        attempt.assert_called_once()

    @patch("retry_demo.lookup_attempt")
    def test_invalid_mode_does_not_call_lookup(self, attempt):
        with self.assertRaises(ValueError):
            retry_demo.retry_lookup("invalid")
        attempt.assert_not_called()

    def test_original_failure_and_word_count(self):
        with self.assertRaises(DemoToolError):
            fail_demo.invoke({})
        self.assertEqual(word_count.invoke({"text": "Cedar needs a CI smoke test."}), 6)


if __name__ == "__main__":
    unittest.main()
