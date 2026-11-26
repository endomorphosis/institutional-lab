import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from empirical.regional_tax_base.capped_lagged_levy import assay, report
from empirical.regional_tax_base.hennepin_levy_calibration import report as static_report


class CappedLaggedLevyTests(unittest.TestCase):
    def test_city_results_match_first_period_static_model(self):
        static = static_report()["city_rows"]
        cities = report()["city_results"]
        classes = {"Minneapolis": "first_period_only", "Brooklyn Center": "persistent",
                   "Edina": "never_short", "Bloomington": "never_short"}
        for city, res in cities.items():
            case = res["persistent_capacity_shock"]
            path = case["path"]
            self.assertEqual(case["duration_classification"], classes[city])
            self.assertEqual(path[0]["shortfall"], static[city]["synthetic_stress"]["100_bps"]
                             ["levy_shortfall_bounds"][1])
            self.assertTrue(all(x["shortfall"] == 0 for x in res["no_shock_control"]["path"]))
            if city == "Brooklyn Center":
                self.assertEqual(path[0]["shortfall"], F("423477.351584"))
                self.assertEqual(path[1]["shortfall"], F(3777555746459333, 51551971875))
            if city == "Minneapolis":
                self.assertEqual(path[0]["shortfall"], F("2723867.6900678"))
                self.assertEqual(path[1]["shortfall"], 0)

    def test_exact_enumeration_of_paths(self):
        count = 0
        for b, d, c, t, q in product(range(1, 6), range(6), range(5), range(18), range(5)):
            if q > c or c*d > t:
                continue
            sample = assay(b, d, t, c, q, 5)
            gaps = [x["shortfall"] for x in sample["path"]]
            if t > (b+d)*c:
                self.assertGreater(gaps[0], 0)
                self.assertEqual(gaps[1:], [t-(b+d)*c]*4)
            elif d <= b:
                self.assertEqual(gaps[1:], [0]*4)
            # Independently solve each period as a comparison of current
            # capacity in levy dollars, then recover the applied rate.
            phi = F(q)
            for p in sample["path"]:
                available = d*phi + b*c
                attained = min(t, available)
                self.assertEqual(p["total_supported"], attained)
                self.assertEqual(p["shortfall"], t-attained)
                phi = (attained-d*phi)/b
                self.assertEqual(p["applied_local_rate"], phi)
            count += 1
        self.assertGreater(count, 4000)

    def test_sharp_steady_threshold_and_limit_of_invariance(self):
        at = assay(3, 1, 8, 2, 1, 4)
        self.assertEqual([x["shortfall"] for x in at["path"]], [1, 0, 0, 0])
        no_pool = assay(3, 0, 8, 2, 0, 4)
        self.assertEqual([x["shortfall"] for x in no_pool["path"]], [2]*4)
        periodic = report()["distribution_dominates_counterexample"]
        self.assertEqual(periodic["duration_classification"], "no_duration_claim_distribution_exceeds_local")
        self.assertEqual([x["shortfall"] for x in periodic["path"]], [1, 0, 3, 0, 3, 0])

    def test_validation(self):
        for row in ((0, 1, 2, 2, 0, 2), (1, 1, 1, 2, 0, 2), (1, 1, 2, 1, 2, 2),
                    (1, 1, 2, 1, 1, 1), (1, 1, 2, 1, 1, True), (1, 1, 2, 1, -1, 3)):
            with self.assertRaises(ValueError):
                assay(*row)

    def test_report_matches(self):
        path = Path(__file__).parents[1] / "regional_tax_base" / "capped_lagged_levy_report.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(report(), default=str)))


if __name__ == "__main__":
    unittest.main()
