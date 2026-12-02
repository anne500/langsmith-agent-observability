"""Download existing Project 6 retry traces; never invoke an agent or a model."""

import argparse
import asyncio
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from langsmith import Client
from langsmith.types.run_select_field import RunSelectField
from typing import get_args

PROJECT_ID = "01a1d1fc-4a92-7e6f-b580-59d04ffbae20"
START = "2026-12-02T03:00:00Z"
END = "2026-12-02T03:30:00Z"


def as_dict(run):
    return json.loads(run.model_dump_json())


def classify(root):
    text = json.dumps(root.get("inputs") or {}).lower()
    if root.get("name") == "automatic-retry-demo":
        kind = "direct"
    elif root.get("name") == "local-ollama-agent" and "automatic retry demo" in text:
        kind = "agent"
    else:
        return None
    modes = [mode for mode in ("transient", "persistent") if mode in text]
    return (kind, modes[0]) if len(modes) == 1 else None


def summarize(root, runs, kind, mode):
    attempts = sorted((r for r in runs if r.get("name") == "ci_lookup_attempt"),
                      key=lambda r: str(r.get("dotted_order") or r.get("start_time")))
    errors = [bool(r.get("error")) or str(r.get("status")).lower() == "error"
              for r in attempts]
    expected = [True, False] if mode == "transient" else [True, True, True]
    tools = [r for r in runs if r.get("name") == "retry_ci_lookup"]
    ids = {str(r["id"]) for r in runs}
    trace_id = str(root.get("trace_id") or root["id"])
    return {"root_id": root["id"], "kind": kind, "mode": mode,
            "run_count": len(runs), "attempt_count": len(attempts),
            "attempt_errors": errors, "agent_tool_calls": len(tools),
            "checks_passed": errors == expected
            and (kind != "agent" or len(tools) == 1)
            and str(root["id"]) in ids
            and all(str(r.get("trace_id")) == trace_id for r in runs),
            "attempt_ids": [r["id"] for r in attempts]}


async def export(args, client):
    # Explicit selects preserve full returned run fields, not just UI previews.
    selects = list(get_args(RunSelectField))
    query = {"project_ids": [args.project_id], "min_start_time": args.start,
             "max_start_time": args.end, "selects": selects}
    roots = [as_dict(r) async for r in client.runs.query(**query, is_root=True)]
    selected = [(root, classify(root)) for root in roots if classify(root)]
    if not selected:
        raise RuntimeError("No retry roots found in this project/time window. No new runs created.")
    out = Path(args.output) / datetime.now(timezone.utc).strftime("retry-traces-%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True, exist_ok=False)
    summaries = []
    for root, (kind, mode) in selected:
        trace_id = str(root.get("trace_id") or root["id"])
        runs = [as_dict(r) async for r in client.runs.query(**query, trace_id=trace_id)]
        runs.sort(key=lambda r: str(r.get("dotted_order") or r.get("start_time")))
        summary = summarize(root, runs, kind, mode)
        filename = f"{kind}-{mode}-{root['id']}.json"
        payload = {"source": "LangSmith runs.query", "project_id": args.project_id,
                   "root_id": root["id"], "runs": runs}
        (out / filename).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        summary["file"] = filename
        summaries.append(summary)
        print(f"{kind} {mode}: {len(runs)} runs; {summary['attempt_count']} attempts; "
              f"checks_passed={summary['checks_passed']}")
    required = {(kind, mode) for kind in ("direct", "agent")
                for mode in ("transient", "persistent")}
    present = {(s["kind"], s["mode"]) for s in summaries}
    complete = required <= present and all(s["checks_passed"] for s in summaries)
    manifest = {"exported_at_utc": datetime.now(timezone.utc).isoformat(),
                "project_id": args.project_id, "window_start": args.start,
                "window_end": args.end, "complete": complete,
                "missing_groups": sorted([list(x) for x in required - present]),
                "traces": summaries,
                "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in out.glob("*.json")}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    archive = out.with_suffix(".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as zipped:
        for path in sorted(out.glob("*.json")):
            zipped.write(path, arcname=path.name)
    print(f"Saved: {archive.resolve()}")
    print(f"COMPLETE={complete}; {len(summaries)} trace trees exported")
    if not complete:
        raise RuntimeError("Export is partial or checks failed. Share the ZIP for inspection; do not rerun experiments.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", default=PROJECT_ID)
    parser.add_argument("--start", default=START)
    parser.add_argument("--end", default=END)
    parser.add_argument("--output", default="exports")
    args = parser.parse_args()
    if not (os.getenv("LANGSMITH_API_KEY") or os.getenv("LANGCHAIN_API_KEY")):
        parser.error("Use the PowerShell session with your LangSmith API key already configured.")
    asyncio.run(export(args, Client()))


if __name__ == "__main__":
    main()
