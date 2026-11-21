import json
from pathlib import Path
import unittest

from validation.succession_office_exposure.assay import summarize
from validation.succession_office_exposure.independent_review import check


class SuccessionOfficeExposureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(__file__).resolve().parents[2] / "validation/succession_office_exposure/report.json"
        cls.receipt = json.loads(p.read_text())

    def test_prior_controls_and_exact_phase_accounting(self):
        check(self.receipt)

    def test_receipt_recomputes(self):
        self.assertEqual(summarize(self.receipt["rows"]), self.receipt)
