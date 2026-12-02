# 🔁 Bounded automatic retry

**🟩 Implemented · 🟩 Windows tests passed · 🟩 Live agent behavior verified**

See the [live verification report](RETRY_LIVE_VERIFICATION_20261201.md):
transient recovery in 2 attempts, exhaustion in 3, and successful next request.
Both direct retry roots appeared in LangSmith; expanded agent retry trees and
outputs were subsequently inspected and screenshots preserved. The live report
records validation of the completed raw export: four trace trees and 26 unique
run records. The original ZIP is retained separately.

Extension 5 adds automatic retries inside a read-only synthetic CI lookup.
This is authored beyond the tutorial baseline. Each invocation starts with a
fresh attempt counter; there is no process-global failure counter.

```mermaid
flowchart TD
    S["Synthetic lookup"] --> A["Traced attempt"]
    A -->|"Evidence returned"| E["Return evidence and attempt count"]
    A -->|"Temporary error"| L{"Three attempts used?"}
    L -->|"No"| W["Wait 0.5 or 1.0 seconds"]
    W --> A
    L -->|"Yes"| N["Return exhausted; no evidence"]
    classDef action fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef good fill:#DCFCE7,stroke:#15803D,color:#14532D
    classDef caution fill:#FEF3C7,stroke:#B45309,color:#451A03
    class S,A,W action
    class E good
    class L,N caution
```

| Mode | Attempts | Expected result |
| --- | --- | --- |
| `transient` | Error, then success | `recovered`, 2 attempts, expired-certificate log |
| `persistent` | Three errors | `exhausted`, 3 attempts, `evidence: null` |

The limit is per tool invocation. The agent prompt requests one invocation and
instructs the model to stop on exhaustion. That model behavior was observed in the supplied live runs. The code does not enforce a total retry budget across
arbitrary repeated tool calls made by a model.

## 🧪 First verify the retry code directly

Keep your existing LangSmith environment settings in the same PowerShell session.
Exit the agent with `exit`, then run from the repository folder:

```powershell
git pull --ff-only origin main
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe .\retry_demo.py transient
.\.venv\Scripts\python.exe .\retry_demo.py persistent
```

The direct runner uses the same function as the agent tool. It needs no model
or Ollama. It prints attempt history and a JSON result, and flushes traces
before exiting. Expected LangSmith roots are named `automatic-retry-demo`.
Expand the `ci_lookup_attempt` children to inspect their `mode` and `attempt`.
There should be two children for transient mode and three for persistent mode.
The persistent parent completes normally because exhaustion is returned as a
structured result; its child attempts record errors. Parent execution success
does not imply that CI evidence was retrieved.

## 🤖 Then verify model integration

```powershell
.\.venv\Scripts\python.exe .\trace_agent.py
```

Enter separately:

```text
Run the automatic retry demo using retry_ci_lookup with mode transient. Report the status, attempt count, and evidence.
Run the automatic retry demo using retry_ci_lookup with mode persistent. Report the status and attempt count. If exhausted, state insufficient evidence.
What is the capital of France?
```

Confirm the model calls the requested tool once per demo. For transient mode,
confirm it reports recovery after two attempts and quotes the returned line.
For persistent mode, confirm it reports exhaustion after three attempts without
inventing a build cause or calling another lookup. The Paris request checks CLI
continuation after the exhausted result. Retain terminal output and corresponding
traces for both modes before claiming live integration verification.

## 🟪 Scope and evidence

The retry catches only `TransientLookupError`. Invalid input and unrelated errors
propagate. `fail_demo`, ordinary missing-evidence responses, model calls, and
other tools are not retried. The fixture is synthetic and read-only; no real CI
service, repository, certificate, or build is changed. Retry restores access to
simulated evidence, not the failed build itself.

All six [offline checks passed](RETRY_OFFLINE_VERIFICATION.md). They cover
tool invocation with real dependencies, recovery, exhaustion,
wait scheduling, fresh counters, invalid input, unrelated errors, and original tool
behavior. They do not establish live Ollama behavior or LangSmith cloud ingestion
for the new extension. Subsequent Windows tests, direct-run cloud ingestion,
and live model behavior are recorded in the [live report](RETRY_LIVE_VERIFICATION_20261201.md).

[LangSmith custom instrumentation](https://docs.langchain.com/langsmith/annotate-code)
documents the nested `traceable` instrumentation used for attempt visibility.
