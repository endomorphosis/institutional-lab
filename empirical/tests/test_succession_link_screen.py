import json
import unittest

from empirical.succession.link_screen import ROOT, load, report


class LinkScreenTests(unittest.TestCase):
    def test_archive_and_exact_coverage(self):
        rows = load()
        result = report(rows)
        self.assertEqual(result, json.loads((ROOT / "report.json").read_text()))
        self.assertEqual(sum(result["statuses"].values()), 453)
        self.assertEqual(result["same_year_links"], 412)

    def test_compatibility_is_not_identity(self):
        rows = load()
        collisions = [r for r in rows if r["matches_living_birth_year"] == "1"
                      and r["successor_code"] == "0"]
        self.assertEqual(len(collisions), 4)
        for row in rows:
            if row["matches_unique_oldest_18_and_both_kin"] == "1":
                self.assertEqual((row["successor_code"], row["predecessor_code"]), ("1", "1"))
                self.assertEqual(row["matches_living_birth_year"], "1")

    def test_duplicate_reign_is_rejected(self):
        rows = load()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            report(rows + rows[:1])
