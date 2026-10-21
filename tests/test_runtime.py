import csv
import json
import tempfile
import unittest
from pathlib import Path
from open_analytics.contracts import validate
from open_analytics.transforms import page_key, owner
from open_analytics.workflows import execute
from open_analytics.transports import Unavailable

ROOT = Path(__file__).resolve().parents[1]

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "examples/demo/config.json").read_text())
        for b in self.config["bindings"]:
            b["path"] = str(ROOT / "examples/demo" / b["path"])

    def run_workflow(self, bindings=None, workflow="page-level-gsc-ga4-analysis", invoke=None):
        with tempfile.TemporaryDirectory() as folder:
            result = execute(workflow, self.config["context"], bindings or self.config["bindings"], Path(folder)/"run", invoke)
            manifest = json.loads((Path(folder)/"run/manifest.json").read_text())
            self.assertEqual(len(manifest["normalized_sha256"]), 64)
            self.assertTrue((Path(folder)/"run/report.md").exists())
            return result

    def test_page_alignment_and_unknowns(self):
        result = self.run_workflow()
        pages = {r["page_url"]: r for r in result["data"]["pages"]}
        self.assertEqual(pages["https://example.com/blog/demo"]["sessions"], 23)
        self.assertEqual(pages["https://example.com/blog/demo"]["clicks"], 30)
        self.assertIsNone(pages["https://example.com/blog/new"]["clicks"])
        self.assertEqual(result["data"]["matched_pages"], 1)
        self.assertTrue(any("timezones differ" in w for w in result["warnings"]))

    def test_transport_equivalence(self):
        expected = self.run_workflow()
        fixtures = {}
        for b in self.config["bindings"]:
            with open(b["path"], newline="", encoding="utf-8") as f:
                fixtures[b["dataset"]] = list(csv.DictReader(f))
            b.update(transport="mcp", tool=b["dataset"], arguments={})
        actual = self.run_workflow(invoke=lambda tool, arguments: {"rows": fixtures[tool]})
        self.assertEqual(expected, actual)

    def test_mcp_without_host_fails(self):
        self.config["bindings"][0]["transport"] = "mcp"
        with self.assertRaises(Unavailable):
            self.run_workflow()

    def test_windows_must_match(self):
        self.config["bindings"][0]["start"] = "2026-10-14"
        with self.assertRaisesRegex(ValueError, "windows"):
            self.run_workflow()

    def test_out_of_window_fails(self):
        self.config["bindings"][0]["end"] = "2026-10-18"
        with self.assertRaisesRegex(ValueError, "outside"):
            self.run_workflow()

    def test_duplicate_grain_rejected(self):
        row = {"date": "2026-10-19", "page_url": "/a", "clicks": 1, "impressions": 10}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate("search-performance", [row, row])

    def test_nonfinite_rejected(self):
        row = {"date": "2026-10-19", "page_url": "/a", "clicks": float("nan"), "impressions": 10}
        with self.assertRaises(ValueError):
            validate("search-performance", [row])

    def test_semantic_query_preserved(self):
        context = self.config["context"]
        self.assertEqual(page_key("/blog/demo?q=a&utm_source=x#part", context), "https://example.com/blog/demo?q=a")
        self.assertNotEqual(page_key("/A", context), page_key("/a", context))

    def test_ownership_collision_fails(self):
        self.config["context"]["page_ownership"].append({"pattern": "/*", "owner": "other"})
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            owner("https://example.com/blog/demo", self.config["context"])

    def test_other_workflows(self):
        weekly = self.run_workflow(workflow="weekly-organic-performance")
        self.assertTrue(any("week-over-week" in w for w in weekly["warnings"]))
        traffic = self.run_workflow(workflow="traffic-anomaly-investigation")
        self.assertEqual(traffic["data"]["changes"][0]["delta"], 30)

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileExistsError):
                execute("page-level-gsc-ga4-analysis", self.config["context"], self.config["bindings"], folder)

if __name__ == "__main__":
    unittest.main()
