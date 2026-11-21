import json
from pathlib import Path
import unittest

from validation.succession_mortality_holdout.assay import summarize
from validation.succession_mortality_holdout.independent_review import check_arithmetic


class SuccessionMortalityHoldoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[2] / "validation/succession_mortality_holdout/report.json"
        cls.receipt = json.loads(path.read_text())

    def test_full_receipt_and_paired_arithmetic(self):
        check_arithmetic(self.receipt)
        self.assertEqual(summarize(self.receipt["rows"]), self.receipt)

    def test_reject_posthoc_seed_omissions_or_reorder(self):
        rows = self.receipt["rows"]
        for bad in (rows[:-1], rows[1:] + rows[:1], rows[:-1] + rows[:1]):
            with self.assertRaises(ValueError):
                summarize(bad)
