from fractions import Fraction as Q
import json
from pathlib import Path
import unittest

from institutional_lab.claim_sale_disclosure import Market, report


class ClaimSaleTests(unittest.TestCase):
    def test_disclosure_restores_cost_of_sale(self):
        for sold, revealed, gap, beliefs in (
                (0, 0, -3, (0, 0)), (Q(3, 4), 0, Q(9, 4), (1, 1)),
                (Q(3, 4), Q(3, 7), 0, (0, 1)), (Q(3, 4), 1, -3, (0, 0)),
                (1, 0, 4, (1, 1)), (1, Q(4, 7), 0, (0, 1)), (1, 1, -3, (0, 0))):
            with self.subTest(sold=sold, revealed=revealed):
                market = Market(12, 5, 4, sold, revealed)
                self.assertEqual(market.equilibrium_belief_interval(), beliefs)
                for p in (0, Q(1, 3), 1):
                    self.assertEqual(market.evaluate(p)["extraction_advantage"], gap)

    def test_break_even_and_no_double_counting(self):
        market = Market(12, 5, 4, Q(3, 4), Q(3, 7))
        for p in (0, Q(1, 3), 1):
            r = market.evaluate(p)
            self.assertEqual(r["silent_quote_per_unit"], 12 - 7 * p)
            self.assertEqual(r["buyer_expected_net"], 0)
            self.assertEqual(r["seller_total"]["restrain"] + r["buyer_net"]["restrain"], 12)
            self.assertEqual(r["seller_total"]["extract"] + r["buyer_net"]["extract"], 9)
        self.assertIsNone(Market(12, 5, 4, 1, 1).evaluate(0)["silent_quote_per_unit"])
        self.assertIsNone(Market(12, 5, 4, 0, 0).evaluate(0)["silent_quote_per_unit"])

    def test_rejects_invalid_inputs(self):
        for sold, revealed in ((Q(-1, 4), 0), (1, Q(5, 4))):
            with self.subTest(sold=sold, revealed=revealed), self.assertRaises(ValueError):
                Market(12, 5, 4, sold, revealed)
        with self.assertRaises(TypeError):
            Market(12, 5, 4, 0.5, 1)
        with self.assertRaises(ValueError):
            Market(5, 12, 4, 1, 1)
        with self.assertRaises(ValueError):
            Market(12, 5, 4, 1, 1).evaluate(2)

    def test_retained_report(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(report(), json.loads(
            (root / "validation/claim_sale_disclosure/report.json").read_text()))
