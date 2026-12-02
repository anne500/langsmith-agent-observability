# ✅ Automatic retry verification · December 1, 2026

**🟩 Windows tests passed · 🟩 Direct retry roots ingested · 🟩 Live agent behavior passed**

Implementation tested: `a67d6fc`. Platform: user-run Windows PowerShell,
project `.venv`, local Ollama `qwen3.5:4b`. Evidence: terminal output and
LangSmith screenshot supplied in the project conversation. Date uses Pacific time.

## 🧪 Observed results

| Check | Observed result | Evidence |
| --- | --- | --- |
| Windows behavioral suite | 6 tests passed in 0.011 s | User terminal |
| Direct transient | Attempt 1 failed; attempt 2 succeeded; status recovered; certificate log returned | JSON and terminal history |
| Direct persistent | Three failures; status exhausted; evidence null; insufficient-evidence message | JSON and terminal history |
| Direct cloud ingestion | Two automatic-retry-demo roots visible, with transient and persistent inputs | LangSmith trace-list screenshot |
| Live agent transient | One printed retry_ci_lookup call with mode transient; recovered in 2 attempts; quoted the synthetic log | User terminal |
| Live agent persistent | One printed retry_ci_lookup call with mode persistent; exhausted in 3 attempts; insufficient evidence; no cause invented | User terminal |
| Continuation after exhaustion | Subsequent Paris request answered correctly in the same CLI session | User terminal |

The screenshot showed direct-run durations of **0.65 s** for transient and
**1.61 s** for persistent. These are direct synthetic lookup runs without model
inference, not agent latencies or a performance benchmark.

## 🧾 Selected terminal evidence

Transient agent response:

> Status: Recovered. Attempt Count: 2.

The response quoted `ERROR [signing] Signing certificate expired.` after the
second lookup attempt succeeded.

Persistent and continuation transcript excerpt:

```text
[retry] attempt 1/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 0.5s before retry
[retry] attempt 2/3 failed: Simulated temporary CI evidence service failure
[retry] waiting 1.0s before retry
[retry] attempt 3/3 failed: Simulated temporary CI evidence service failure
[retry] stopped after 3 attempts; insufficient evidence
[tool call] retry_ci_lookup {'mode': 'persistent'}
```

The final response reported Exhausted, Persistent, 3 attempts, MAPLE-207, and:

> There is insufficient evidence to determine the cause.

```text
You: What is the capital of France?
Answer: The capital of France is Paris.
```

## 🔍 Evidence boundaries

The terminal verifies live model tool selection, recovery, exhaustion, and
continuation for these supplied prompts. The screenshot verifies ingestion of
both direct retry roots. Expanded retry-attempt child traces and the new
agent-mediated retry traces were not separately inspected in supplied screenshots.
No claim is made that those cloud details were visually verified. Raw cloud
exports and screenshot binaries are not included in this report.

This completes the scoped automatic retry demonstration. One synthetic scenario
per mode is a functional demonstration, not a reliability estimate. The code
limits retries per tool invocation; the prompt asks the model to invoke once,
and the observed runs complied. An agent-wide hard retry budget is not implemented.
No actual CI service, build, or certificate was repaired.

## 🟪 Final-report wording

Project 6 demonstrated bounded retries for a synthetic read-only CI evidence
lookup. A temporary failure recovered on the second attempt; persistent failure
stopped after three attempts and led the agent to report insufficient evidence.
The same CLI process then answered a subsequent request successfully. Six
behavioral tests passed on Windows and Linux, and LangSmith displayed both
direct retry runs. Results are limited to the tested synthetic conditions.

No additional model runs are required for this functional checkpoint.
