import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

from check_sources import FIELDS, check


class RegisterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.register = Path(folder.name) / "sources.csv"
        snapshot = self.register.with_name("report.pdf")
        snapshot.write_bytes(b"fixture")
        self.row = dict(zip(FIELDS, [
            "ab1", "AB", "Government of Alberta", "https://www.alberta.ca/budget-documents",
            "2023-24", "2026-12-14", "2023-24", "Alberta", "Surplus", "CAD",
            "million", "actual", "page 7, actual", snapshot.name,
            hashlib.sha256(snapshot.read_bytes()).hexdigest(),
        ], strict=True))

    def validate(self, *rows):
        with self.register.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return check(self.register)

    def test_template(self):
        template = Path(__file__).with_name("sources.csv")
        self.assertEqual(template.read_text().strip().split(","), FIELDS)
        self.assertTrue(check(template))

    def test_same_snapshot_distinct_slices(self):
        budget = dict(self.row, id="ab2", status="budget", locator="page 7, budget")
        self.assertEqual(self.validate(self.row, budget), [])

    def test_duplicate(self):
        self.assertTrue(self.validate(self.row, self.row))

    def test_bad_metadata_and_files(self):
        for key, value in [
            ("retrieved", "2026-02-30"), ("jurisdiction", "other"), ("url", "file:///tmp"),
            ("locator", ""), ("status", ""), ("sha256", "0" * 64), ("sha256", "abc"),
            ("snapshot", "../outside"), ("snapshot", "absent"),
        ]:
            with self.subTest(key=key, value=value):
                self.assertTrue(self.validate(dict(self.row, **{key: value})))
