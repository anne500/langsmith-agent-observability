import argparse
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

from scripts.export_retry_traces import export, summarize


class ExportTests(unittest.IsolatedAsyncioTestCase):
    async def test_exports_four_complete_trees_and_manifest(self):
        roots, trees = [], {}
        for kind in ("direct", "agent"):
            for mode in ("transient", "persistent"):
                rid = f"{kind}-{mode}"
                root = {"id": rid, "trace_id": rid,
                        "name": "automatic-retry-demo" if kind == "direct" else "local-ollama-agent",
                        "inputs": {"mode": mode} if kind == "direct" else
                        {"messages": [{"content": f"Run the automatic retry demo with mode {mode}"}]}}
                roots.append(root)
                runs = [root]
                if kind == "agent":
                    runs.append({"id": rid+"-tool", "trace_id": rid, "name": "retry_ci_lookup"})
                for n in range(2 if mode == "transient" else 3):
                    runs.append({"id": f"{rid}-{n}", "trace_id": rid,
                                 "name": "ci_lookup_attempt", "dotted_order": str(n),
                                 "error": "temporary" if mode == "persistent" or n == 0 else None})
                trees[rid] = runs
        calls = []

        def query(**kwargs):
            calls.append(kwargs)
            async def pages():
                for data in roots if kwargs.get("is_root") else trees[kwargs["trace_id"]]:
                    yield SimpleNamespace(model_dump_json=lambda d=data: json.dumps(d))
            return pages()

        with tempfile.TemporaryDirectory() as folder:
            args = argparse.Namespace(project_id="project", start="start", end="end", output=folder)
            await export(args, SimpleNamespace(runs=SimpleNamespace(query=query)))
            archives = list(Path(folder).glob("*.zip"))
            self.assertEqual(len(archives), 1)
            with ZipFile(archives[0]) as zipped:
                manifest = json.loads(zipped.read("manifest.json"))
                self.assertTrue(manifest["complete"])
                self.assertEqual(len(manifest["sha256"]), 4)
                self.assertEqual(len(zipped.namelist()), 5)
                self.assertEqual(sorted(t["attempt_count"] for t in manifest["traces"]), [2, 2, 3, 3])
        self.assertEqual(len(calls), 5)
        self.assertIn("INPUTS", calls[0]["selects"])
        self.assertIn("OUTPUTS", calls[0]["selects"])

    async def test_missing_attempt_does_not_pass(self):
        root = {"id": "root", "trace_id": "root"}
        runs = [root, {"id": "attempt", "trace_id": "root",
                       "name": "ci_lookup_attempt", "error": "temporary"}]
        self.assertFalse(summarize(root, runs, "direct", "persistent")["checks_passed"])
