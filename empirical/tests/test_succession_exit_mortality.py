import json
from pathlib import Path
import unittest

from validation.succession_exit_mortality.assay import summarize
from validation.succession_exit_mortality.independent_review import check_receipts


class SuccessionExitMortalityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[2] / "validation/succession_exit_mortality/report.json"
        cls.receipt = json.loads(path.read_text())

    def test_closed_controls_open_receipt_consistency(self):
        check_receipts(self.receipt)

    def test_pooled_exactly_reproducible(self):
        self.assertEqual(summarize(self.receipt["rows"]), self.receipt)
