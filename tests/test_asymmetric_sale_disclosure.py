from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.asymmetric_sale_disclosure import Sale, report


class AsymmetricSaleDisclosureTest(unittest.TestCase):
    def test_flipping_visibility_flips_equilibrium_structure(self):
        self.assertEqual(Sale(12, 5, 4, "3/4", "1/4", "3/4").equilibria(),
                         (0, Fraction(27, 32), 1))
        self.assertEqual(Sale(12, 5, 4, "3/4", "3/4", "1/4").equilibria(),
                         (Fraction(5, 32),))

    def test_symmetric_and_endpoint_ties(self):
        self.assertIsNone(Sale(12, 5, 4, "3/4", "3/7", "3/7").equilibria())
        self.assertEqual(Sale(12, 5, 4, "3/4", "1/4", "1/4").equilibria(), (1,))
        self.assertEqual(Sale(12, 5, 4, "3/4", "3/4", "3/4").equilibria(), (0,))
        self.assertEqual(Sale(12, 5, 4, "3/4", "1/4", "3/7").equilibria(), (0, 1))
        self.assertEqual(Sale(12, 5, 4, "3/4", "3/4", "3/7").equilibria(), (0,))

    def test_posterior_price_buyer_break_even_and_best_response(self):
        for a in range(0, 8):
            for b in range(0, 8):
                model = Sale(12, 5, 4, "3/4", Fraction(a, 8), Fraction(b, 8))
                for p in (0, Fraction(1, 3), 1):
                    self.assertEqual(model.buyer_profit(p), 0)
                for p in model.equilibria():
                    gap = model.gap(model.silent_quote(p))
                    if p == 0:
                        self.assertLessEqual(gap, 0)
                    elif p == 1:
                        self.assertGreaterEqual(gap, 0)
                    else:
                        self.assertEqual(gap, 0)
        model = Sale(12, 5, 4, "3/4", "1/4", "3/4")
        self.assertEqual(model.silent_quote("27/32"), Fraction(15, 2))

    def test_rejects_off_path_silence_and_bad_inputs(self):
        for q, r, e in [("3/4", 1, 0), ("3/4", 0, 1), (0, 0, 0),
                        ("3/2", 0, 0), ("3/4", 0, "-1/2"), (0.5, 0, 0)]:
            with self.subTest(q=q, r=r, e=e), self.assertRaises(ValueError):
                Sale(12, 5, 4, q, r, e)

    def test_retained_report_replays(self):
        path = Path(__file__).resolve().parents[1] / "validation/asymmetric_sale_disclosure/report.json"
        self.assertEqual(path.read_text(), json.dumps(report(), indent=2, sort_keys=True) + "\n")
