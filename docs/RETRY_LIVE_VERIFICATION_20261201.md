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
continuation for these supplied prompts. Subsequent screenshots show the expanded
agent-mediated retry trees and their tool inputs and outputs:

| Mode | Child attempts | Tool result | Agent total | Retry tool duration |
| --- | --- | --- | ---: | ---: |
| Transient | 2; first error, then success | recovered, 2 attempts, certificate log | 33.91 s | 0.59 s |
| Persistent | 3 errors | exhausted, 3 attempts, evidence null | 26.38 s | 1.53 s |

![Transient retry trace](evidence/20261201/retry-transient.png)

![Persistent retry trace](evidence/20261201/retry-persistent.png)

These original screenshots are preserved in the repository. The transient tooltip
partly covers its output, but the visible history shows second-attempt success;
the earlier terminal transcript separately records the recovered result.

**Raw export completed and independently validated.** The user uploaded
`retry-traces-20261202T034927299645Z.zip`. All four JSON checksums match the
manifest. The archive contains four trace trees and 26 unique run records:

| Tree | Run records | Attempts | Verified outcome |
| --- | ---: | ---: | --- |
| Agent transient | 9 | 2 | recovered; synthetic evidence returned |
| Agent persistent | 10 | 3 | exhausted; evidence null |
| Direct transient | 3 | 2 | recovered; synthetic evidence returned |
| Direct persistent | 4 | 3 | exhausted; evidence null |

Validation checked unique IDs, matching trace IDs, parent references within each
exported tree, sequential attempt numbers and modes, expected error/success
sequences, and result status, attempt count, and evidence. Both agent traces
contain exactly one retry tool invocation. Their final responses quote the
returned evidence or state insufficient evidence as appropriate.

Archive SHA-256:
`ef94dd84a3bdb5624c651a4f4acf5c8a186afcbd21f5fe7816ae89019061e73a`.
This verifies consistency of the supplied archive, not source authenticity or
cryptographic signing by LangSmith. The export does not include the subsequent
Paris request; continuation is supported by the earlier terminal evidence.

The original ZIP is retained separately and is not published in this repository.
Publication authorization covers the two supplied screenshots and documentation
updates. Raw traces may contain local paths and metadata. The repository preserves
screenshots, checksums, and the validation account without republishing that ZIP.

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

### 📁 Evidence availability for the Final Report

> The original LangSmith export was retained privately as research evidence.
> It contains four trace trees and 26 unique run records. Validation confirmed
> all four manifest checksums, consistent parent-child links, and the expected
> retry outcomes. The public repository contains screenshots, verification
> documentation, the export script, and the archive checksum. The raw ZIP was
> not published because it contains local paths and trace metadata. It can be
> supplied to the advisor or authorized reviewers when needed, subject to
> review before sharing. Its absence from GitHub is an evidence-access decision,
> not an unfinished experiment.

Decision recorded December 1, 2026 (Pacific time). Retain the original archive
unchanged. If public raw evidence is later required, prepare a separate sanitized
copy with a redaction record and its own checksum; do not overwrite the original.
Public readers currently cannot inspect the raw records from GitHub alone.
Do not describe the original raw export as publicly available.

No additional model runs are required for this functional checkpoint.

## 📦 Reproduce the completed raw export

In the same PowerShell session with your API key configured:

```powershell
git pull --ff-only origin main
.\.venv\Scripts\python.exe .\scripts\export_retry_traces.py
```

The defaults target the project ID visible in the supplied screenshots and the
existing December 1 retry runs between 7:00 and 7:30 PM PST (03:00 to 03:30 UTC
December 2). The SDK iterator follows pagination for roots and descendants. The
script uses `Client.runs.query` with explicit fields available in the installed
SDK. It saves under `exports/` (ignored by Git) and prints the ZIP's full path.
Four trees and `COMPLETE=True` are expected. If it reports partial evidence,
retain and share the ZIP; do not rerun experiments to hide missing records.

The supplied ZIP has already been validated; no repeat export is required. No API key,
local environment file, or credential is read into the exported payload. The
payload contains returned trace inputs, outputs, metadata, events, timings, errors,
and other selected fields; review it before publishing. Attachment fields contain
returned references; the command does not download separate attachment binaries.

Two exporter checks passed offline alongside the six retry tests (8 total).
They verify ZIP/manifest creation and rejection of an incomplete attempt sequence
using simulated API responses. They do not prove live API access.

[LangSmith SDK query documentation](https://docs.langchain.com/langsmith/export-traces)
