import sqlite3
import unittest
from pathlib import Path

SQL = Path(__file__).with_name("audit.sql").read_text()


def audit(more=""):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("PRAGMA query_only=ON")
        return {
            r[0]: r[1:]
            for r in db.execute(SQL.replace("),\nversions", more + "\n),\nversions"))
        }
    finally:
        db.close()


class Audit(unittest.TestCase):
    def test_weighted_rate(self):
        self.assertEqual(
            audit(),
            {
                "North": (12, 120, 10, "AVAILABLE"),
                "South": (8, 40, 20, "AVAILABLE"),
                "West": (0, 0, None, "NO DENOMINATOR"),
                "All wards": (20, 160, 12.5, "AVAILABLE"),
            },
        )

    def test_replay_and_stale_correction(self):
        for row in ["2,40,8", "1,99,1"]:
            self.assertEqual(audit("UNION ALL SELECT 'South',1," + row), audit())

    def test_conflicting_and_invalid_inputs(self):
        for row in ["2,40,9", "3,4,8", "3,40,NULL", "3,NULL,1", "3,-1,0", "3,10,-1"]:
            out = audit("UNION ALL SELECT 'South',1," + row)
            for key in ["All wards", "South"]:
                self.assertEqual(out[key], (None, None, None, "WITHHELD"))
            self.assertEqual(out["North"], audit()["North"])

    def test_latest_revision(self):
        result = audit("UNION ALL SELECT 'South',1,3,80,8")
        self.assertEqual(result["South"], (8, 80, 10, "AVAILABLE"))
        self.assertEqual(result["All wards"], (20, 200, 10, "AVAILABLE"))


if __name__ == "__main__":
    print(audit())
