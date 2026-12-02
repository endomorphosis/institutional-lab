from fractions import Fraction as Q
import json
from pathlib import Path
import unittest

from institutional_lab.stable_exit_portfolio import evaluate, report


class StableExitPortfolioTests(unittest.TestCase):
    def test_same_people_and_capacity_oppose_payoff_signs(self):
        p = report()["cases"]
        for case in p.values():
            self.assertEqual(case["maximum_feasible_count"], 2)
            self.assertEqual(len(case["stable_routings"]), 2)
            for route in case["stable_routings"]:
                self.assertEqual(route["departing_ids"], ["flexible", "restricted"])
                self.assertEqual(route["origin_loss"], 11)
                self.assertEqual(set(route["assignment"].values()), {"A", "B"})
        self.assertEqual(p["no_cross_ownership"]["stable_margin_range"], ["-1", "-1"])
        self.assertEqual(p["exact_tie_on_one_route"]["stable_margin_range"], ["-1", "0"])
        self.assertFalse(p["exact_tie_on_one_route"]["has_opposite_strict_signs"])
        self.assertEqual(p["opposite_strict_choices"]["stable_margin_range"], ["-1", "1"])
        self.assertTrue(p["opposite_strict_choices"]["has_opposite_strict_signs"])
        self.assertEqual(p["costly_arrival"]["stable_margin_range"], ["-3", "-1"])

    def test_signed_sum_not_double_counted(self):
        for case in report()["cases"].values():
            for r in case["stable_routings"]:
                for d, gross in r["destination_receipts"].items():
                    a = Q(r["destination_receipts_origin_owner"][d])
                    b = Q(r["destination_receipts_other_owners"][d])
                    self.assertEqual(a + b, gross)
                self.assertEqual(Q(r["portfolio_extraction_advantage"]),
                                 10 - 11 + Q(r["cross_receipt_share_value"]))

    def test_route_and_exact_share_validation(self):
        base = ([{"id": "f", "loss": 2, "destinations": ["A"]}],
                {"A": 1}, {"A": ["f"]}, 0)
        for share, receipts, error in (
                ({"A": 0.5}, {"f": {"A": 1}}, TypeError),
                ({"A": Q(3, 2)}, {"f": {"A": 1}}, ValueError),
                ({"A": 0}, {"f": {"B": 1}}, ValueError),
                ({"A": 0}, {"f": {"A": True}}, ValueError)):
            with self.subTest(share=share, receipts=receipts), self.assertRaises(error):
                evaluate(*base, share, receipts)

    def test_retained_report(self):
        path = Path(__file__).resolve().parents[1] / "validation/stable_exit_portfolio/report.json"
        self.assertEqual(report(), json.loads(path.read_bytes()))
