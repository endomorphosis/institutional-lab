import json
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from math import factorial
from pathlib import Path

from empirical.regional_tax_base.hennepin_rate_bridge import FIELDS, bridge, report


class HennepinRateBridgeTests(unittest.TestCase):
    def test_all_eight_ledgers_and_net_change(self):
        for city, result in report()["city_results"].items():
            with self.subTest(city=city):
                for year in (2025, 2026):
                    ledger = result[f"payable_{year}_replayed_ledger"]
                    self.assertTrue(ledger["local_levy_matches"])
                    self.assertTrue(ledger["rounding_matches"])
                res = result["rate_change_accounting"]
                self.assertGreater(result["published_city_rate_change_bps"], 0)
                self.assertGreater(res["modeled_change_bps"], 0)
                self.assertLess(res["change_with_old_target_and_new_remaining_inputs_bps"], 0)
                self.assertTrue(res["target_is_largest_absolute_single_effect_in_every_order"])
                self.assertLess(res["all_non_target_effects_net_bps_range"][1], 0)
                self.assertEqual(res["all_order_count"], 24)
                self.assertLess(abs(result["published_change_minus_unrounded_model_change_bps"]), F(1, 4))

    def test_interaction_reconciles_and_does_not_suppress_reversals(self):
        m = report()["city_results"]["Minneapolis"]["rate_change_accounting"]
        e = report()["city_results"]["Edina"]["rate_change_accounting"]
        self.assertLess(m["anchored_effect_dollars"]["distribution_rate_interaction"], 0)
        self.assertGreater(e["anchored_effect_dollars"]["distribution_rate_interaction"], 0)
        self.assertEqual(sum(m["anchored_effect_basis_points"].values()), m["modeled_change_bps"])
        self.assertEqual(sum(e["average_effect_bps_across_update_orders"].values()), e["modeled_change_bps"])

    def test_subset_weight_oracle_for_orders(self):
        # Compute each marginal at every subset and weight by the number of
        # permutations with that predecessor set. Do not enumerate the orders.
        for fields in product(((10, 9), (9, 11)), ((1, 2), (2, 1)), ((5, 6), (7, 4)),
                              ((1, 2), (2, 1))):
            a, z = zip(*fields)
            res = bridge(a, z)

            def rate(s):
                b, d, t, q = (z[i] if i in s else a[i] for i in range(4))
                return F(t-d*q, b)

            for k, key in enumerate(FIELDS):
                rest = set(range(4)) - {k}
                weighted = F(0)
                margins = []
                for n in range(4):
                    for predecessor in combinations(rest, n):
                        s = set(predecessor)
                        effect = 10000*(rate(s | {k})-rate(s))
                        margins.append(effect)
                        weighted += effect * factorial(n) * factorial(3-n) / 24
                self.assertEqual(res["average_effect_bps_across_update_orders"][key], weighted)
                self.assertEqual(res["effect_bps_ranges_across_update_orders"][key],
                                 (min(margins), max(margins)))
            self.assertEqual(sum(res["anchored_effect_basis_points"].values()),
                             10000*(rate(set(range(4)))-rate(set())))

    def test_mixed_vintage_negative_residual_rejected(self):
        with self.assertRaisesRegex(ValueError, "mixed-vintage"):
            bridge((100, 100, 50, 0), (100, 1, 50, 1))
        with self.assertRaises(ValueError):
            bridge((0, 0, 0, 0), (1, 0, 0, 0))

    def test_report_matches(self):
        path = Path(__file__).parents[1] / "regional_tax_base" / "hennepin_rate_bridge_report.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(report(), default=str)))


if __name__ == "__main__":
    unittest.main()
