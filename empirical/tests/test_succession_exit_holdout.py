import json
from pathlib import Path
import unittest

from validation.succession_exit_holdout.assay import summarize
from validation.succession_exit_holdout.independent_review import check


class SuccessionExitHoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[2] / "validation/succession_exit_holdout/report.json"
        cls.receipt = json.loads(path.read_text())

    def test_receipt_reproduces_and_matches_preregistered_controls(self):
        check(self.receipt)
        self.assertEqual(summarize(self.receipt["rows"]), self.receipt)

    def test_seed_selection_cannot_be_changed_in_summary(self):
        rows = self.receipt["rows"]
        for bad in (rows[1:], rows[::-1], rows[:-1] + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(bad)
