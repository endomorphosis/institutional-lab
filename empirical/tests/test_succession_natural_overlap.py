from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.succession.natural_ends import load
from empirical.succession.natural_overlap import compare, evaluate
from empirical.succession.ruler_records import load_extract


class NaturalOverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_extract()
        cls.terminal = load()
        cls.result = evaluate(cls.terminal, cls.records)

    def test_report_matches_and_unsupported_is_not_zero(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_natural_overlap/report.json"
        self.assertEqual(json.loads(json.dumps(self.result, default=str)), json.loads(path.read_text()))
        row = self.result["variants"]["polity_x_25"]
        self.assertIsNone(row["weighted_label_1_minus_0"])
        self.assertEqual(row["outside_shared_counts"], [154, 299])

    def test_label_order_and_sparse_support(self):
        rows = self.result["variants"]
        self.assertEqual([sum(r["shared_counts"]) for r in rows.values()], [219, 42, 16, 0])
        self.assertEqual(rows["polity_x_50"]["weighted_label_1_minus_0"], F(9, 23))
        self.assertEqual(min(rows["polity_x_50"]["leave_one_polity_out"].values()), F(1, 8))

    def test_width_validation(self):
        for invalid in (0, -1, False):
            with self.assertRaises(ValueError):
                compare(self.terminal, self.records, invalid)
