import json
from pathlib import Path
import unittest

from validation.succession_one_move.assay import summarize
from validation.succession_one_move.independent_review import check


class SuccessionOneMoveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        v = Path(__file__).resolve().parents[2] / "validation"
        cls.report, cls.prior = [json.loads((v / f / "report.json").read_text()) for f in
                                 ("succession_one_move", "succession_exit_mortality")]

    def test_targets_and_endpoints(self):
        check(self.report, self.prior)

    def test_exact_pooled_receipt(self):
        self.assertEqual(summarize(self.report["rows"]), self.report)
