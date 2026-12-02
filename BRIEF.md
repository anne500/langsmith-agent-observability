# Project 6 living brief

## DONE

- 2026-12-01: User terminal and three LangSmith screenshots confirmed fresh
  word-count ingestion, controlled error visibility, and a successful Paris
  request after failure in the same CLI process. See `docs/LIVE_RECHECK_20261201.md`.
- Added bounded synthetic lookup retry, real tool integration, direct runner,
  behavioral tests, and a run guide. Six offline tests passed; both direct modes
  produced expected outcomes. See `docs/RETRY_OFFLINE_VERIFICATION.md`.
  Live retry verification is still pending.

## NEXT

- Run the offline tests and both direct retry modes on Windows.
- Confirm new attempt traces in LangSmith, then test the two model prompts.
- Record observed recovery/exhaustion and model adherence before claiming the
  automatic retry extension is live-verified.

## NEVER REDO

- Do not label CLI continuation as automatic retry or build repair.
- Do not claim the new retry extension is cloud-verified from old screenshots.
- Keep API keys out of code, screenshots, terminal transcripts, and Git.
