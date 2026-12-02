# Offline automatic retry verification

Executed on Linux, Python 3.12, cloud tracing disabled.
Main package versions matched the user environment: langchain 1.4.10,
langchain-core 1.7.7, langchain-ollama 1.1.0, langgraph 1.2.20,
langsmith 0.14.17. Transitive dependencies may differ from Windows.

## Behavioral tests

```text
test_counter_resets_per_invocation (test_retry_demo.RetryTests.test_counter_resets_per_invocation) ... ok
test_invalid_mode_does_not_call_lookup (test_retry_demo.RetryTests.test_invalid_mode_does_not_call_lookup) ... ok
test_original_failure_and_word_count (test_retry_demo.RetryTests.test_original_failure_and_word_count) ... ok
test_other_errors_are_not_retried (test_retry_demo.RetryTests.test_other_errors_are_not_retried) ... ok
test_persistent_stops_and_abstains (test_retry_demo.RetryTests.test_persistent_stops_and_abstains) ... ok
test_transient_recovers (test_retry_demo.RetryTests.test_transient_recovers) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.004s

OK
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 succeeded
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 succeeded
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 1.0s before retry
[retry] attempt 3/3 failed: Simulated temporary CI evidence service failure
[retry] stopped after 3 attempts; insufficient evidence
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 succeeded

```

## Direct runner output

```text
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 succeeded
{
  "status": "recovered",
  "mode": "transient",
  "attempts": 2,
  "build_id": "MAPLE-207",
  "evidence": "ERROR [signing] Signing certificate expired.",
  "history": [
    {
      "attempt": 1,
      "status": "error",
      "error": "Simulated temporary CI evidence service failure"
    },
    {
      "attempt": 2,
      "status": "success"
    }
  ]
}
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 1.0s before retry
[retry] attempt 3/3 failed: Simulated temporary CI evidence service failure
[retry] stopped after 3 attempts; insufficient evidence
{
  "status": "exhausted",
  "mode": "persistent",
  "attempts": 3,
  "build_id": "MAPLE-207",
  "evidence": null,
  "history": [
    {
      "attempt": 1,
      "status": "error",
      "error": "Simulated temporary CI evidence service failure"
    },
    {
      "attempt": 2,
      "status": "error",
      "error": "Simulated temporary CI evidence service failure"
    },
    {
      "attempt": 3,
      "status": "error",
      "error": "Simulated temporary CI evidence service failure"
    }
  ],
  "message": "Insufficient evidence to determine the cause; retry limit reached."
}

```

These results verify the local retry implementation. They do not verify cloud
trace delivery, real service outages, or live model tool selection.
