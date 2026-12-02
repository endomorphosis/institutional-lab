from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.asymmetric_sale_disclosure import Sale
from institutional_lab.claim_sale_warranty import WarrantedSale, report


class ClaimSaleWarrantyTest(unittest.TestCase):
    def test_opaque_threshold_and_above_shortfall(self):
        sale = Sale(12, 5, 4, "3/4", 0, 0)
        for b, gap, eq in [(0, "9/4", (1,)), (1, "5/4", (1,)), ("9/4", 0, None),
                           (3, "-3/4", (0,)), ("21/4", -3, (0,)), (6, -3, (0,))]:
            with self.subTest(bond=b):
                w = WarrantedSale(sale, b)
                self.assertEqual(w.gap(w.silent_price(Fraction(1, 3))), Fraction(gap))
                self.assertEqual(w.equilibria(), eq)
        self.assertEqual(WarrantedSale(sale, 6).indemnity, Fraction(21, 4))

    def test_boundary_in_either_revelation_direction(self):
        original = Sale(12, 5, 4, "3/4", "1/4", "3/4")
        swapped = Sale(12, 5, 4, "3/4", "3/4", "1/4")
        for sale in (original, swapped):
            self.assertEqual(WarrantedSale(sale, 0).equilibria(), sale.equilibria())
            self.assertEqual(WarrantedSale(sale, "3/2").equilibria(), (0,))
        self.assertEqual(WarrantedSale(original, "5/4").equilibria(), (0, 1))
        self.assertEqual(WarrantedSale(swapped, "5/4").equilibria(), (0,))

    def test_competitive_pricing_and_fully_revealed_cash_balance(self):
        sale = Sale(12, 5, 4, "3/4", "1/5", "4/5")
        for b in range(8):
            cash = WarrantedSale(sale, b)
            self.assertEqual(cash.seller_payoff(False, cash.bundle(False)), 12)
            self.assertEqual(cash.seller_payoff(True, cash.bundle(True)), 9)
            for p in (0, Fraction(1, 5), Fraction(7, 13), 1):
                self.assertEqual(cash.buyer_profit(p), 0)

    def test_rejects_fictional_negative_funding(self):
        for bad in (-1, "-1/2", 0.5, True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                WarrantedSale(Sale(12, 5, 4, "3/4", 0, 0), bad)

    def test_retained_report_replay(self):
        path = Path(__file__).resolve().parents[1] / "validation/claim_sale_warranty/report.json"
        self.assertEqual(path.read_text(), json.dumps(report(), sort_keys=True, indent=2) + "\n")
