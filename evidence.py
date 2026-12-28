"""Replay synthetic corrections through both versions of the audit query."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
CASES = {
    "correction": (("South", 1, 3, 80, 8), (20, 200, 10, "AVAILABLE")),
    "retry": (("South", 1, 2, 40, 8), (20, 160, 12.5, "AVAILABLE")),
    "stale": (("South", 1, 1, 99, 1), (20, 160, 12.5, "AVAILABLE")),
    "conflict": (("South", 1, 2, 40, 9), None),
    "impossible": (("South", 1, 3, 5, 8), None),
    "unknown revision": (("South", 1, None, 40, 9), None),
    "new period without revision": (("South", 3, None, 90, 7), None),
    "unknown period": (("South", None, 1, 40, 8), None),
    "unknown ward": ((None, 1, 1, 40, 8), None),
    "blank ward": (("  ", 1, 1, 40, 8), None),
}


def evaluate(file, row):
    query = (ROOT / file).read_text().replace(
        "),\nversions", " UNION ALL SELECT ?,?,?,?,?\n),\nversions", 1)
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA query_only=ON")
        results = {r[0]: r[1:] for r in conn.execute(query, row)}
        if results["North"] != (12, 120, 10, "AVAILABLE"):
            raise ValueError("Unrelated ward changed")
        return results["All wards"]
    finally:
        conn.close()


def run():
    return {name: dict(input=row, expected=expected or (None, None, None, "WITHHELD"),
                       baseline=evaluate("baseline.sql", row), candidate=evaluate("audit.sql", row))
            for name, (row, expected) in CASES.items()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
