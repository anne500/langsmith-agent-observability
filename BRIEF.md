# Project 6 living brief

## DONE

- 2026-12-01: User terminal and three LangSmith screenshots confirmed fresh
  word-count ingestion, controlled error visibility, and a successful Paris
  request after failure in the same CLI process. See `docs/LIVE_RECHECK_20261201.md`.
- Added bounded synthetic lookup retry, real tool integration, direct runner,
  behavioral tests, and a run guide. Six offline tests passed; both direct modes
  produced expected outcomes. See `docs/RETRY_OFFLINE_VERIFICATION.md`.
  2026-12-01: Six Windows tests passed; both direct retry roots appeared in
  LangSmith; live agent recovered in 2 attempts, exhausted in 3, and answered
  Paris afterward. See `docs/RETRY_LIVE_VERIFICATION_20261201.md`.

## NEXT

- Scoped retry checkpoint complete; no further model runs needed for it.
- Use the final-report wording in `docs/RETRY_LIVE_VERIFICATION_20261201.md`.
- 2026-12-01: Both expanded agent retry trees inspected; original screenshots
  preserved under `docs/evidence/20261201/`. Raw export helper and 2 exporter tests
  added (8 offline tests pass in total).
- Raw export completed and validated: 4 trace trees, 26 unique run records,
  4 matching checksums, expected attempt sequences and consistent parent links.
  Original ZIP retained separately; not authorized for GitHub publication.
- No remaining experiments or exports for this checkpoint.
- 2026-12-01: Final Report note saved under "Evidence availability for the Final
  Report" in the verification report. Original raw ZIP stays private because of
  local paths and trace metadata. GitHub has screenshots, validation results,
  exporter, and checksum. Advisor/reviewer sharing can be arranged when needed.
  A future public sanitized copy must have a redaction record and new checksum.

## NEVER REDO

- Do not label CLI continuation as automatic retry or build repair.
- Do not claim the new retry extension is cloud-verified from old screenshots.
- Keep API keys out of code, screenshots, terminal transcripts, and Git.
- Do not publish the original raw trace ZIP or describe it as publicly available.
- Preserve the original archive unchanged; public sanitization is a separate copy.
