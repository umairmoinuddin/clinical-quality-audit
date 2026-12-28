import json
import unittest
import evidence
from figure import render
from pathlib import Path

ROOT = Path(__file__).parent


class Evidence(unittest.TestCase):
    def test_saved_result(self):
        self.assertEqual(json.loads(json.dumps(evidence.run())),
                         json.loads((ROOT / "evidence.json").read_text()))

    def test_plot_tracks_results(self):
        self.assertEqual(render(evidence.run()), (ROOT / "finding.svg").read_text())

    def test_contract(self):
        cases = evidence.run()
        self.assertEqual(sum(v["baseline"] != v["expected"] for v in cases.values()), 5)
        for key, row in cases.items():
            with self.subTest(key=key):
                self.assertEqual(row["candidate"], row["expected"])

    def test_missing_revision_cannot_be_silently_skipped(self):
        self.assertEqual(evidence.evaluate("audit.sql", ("South", 1, None, 40, 9)),
                         (None, None, None, "WITHHELD"))
