# ✅ Live LangSmith recheck · December 1, 2026

User-run on Windows with `.venv` Python, local Ollama `qwen3.5:4b`, and cloud
tracing enabled. Dates and times below are Pacific Standard Time.

The first attempt used a Python without LangChain. Running the project's `.venv`
resolved that error. A subsequent cloud attempt lacked an API key and received
401 Unauthorized. After setting the workspace key in the same PowerShell session,
the following results were observed. No credentials are retained here.

| Request | Terminal evidence | Cloud screenshot evidence |
| --- | --- | --- |
| Initial Paris | Correct Paris answer | Not separately inspected in this recheck |
| Cedar word count | `word_count` call; answer 6 | Model → tool → model; 12.81 s total; `project-6` and `ollama` tags |
| Controlled failure | Expected failure printed; CLI returned to prompt | `DemoToolError` at `fail_demo`; root error; 8.70 s total; tool time 18:32:39 |
| Subsequent Paris | Correct Paris answer in the same process | Successful root and model; 7.16 s total; model start 18:32:42; Paris output visible |

The three screenshots supplied in the conversation establish fresh cloud
ingestion and trace visibility for success and failure. Terminal sequence
establishes continuation in the same CLI process. These checks do not establish
automatic retry, repair, or general reliability. Retry implementation and live
verification are tracked in [Automatic retry](AUTOMATIC_RETRY.md).

The earlier README review describes historical evidence and remains dated as
such. This recheck supersedes its statement that ingestion had not been rechecked.
