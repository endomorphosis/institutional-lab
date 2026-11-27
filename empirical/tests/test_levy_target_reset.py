import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from empirical.regional_tax_base.capped_lagged_levy import report as fixed
from empirical.regional_tax_base.levy_target_reset import Roll, assay, report
from empirical.regional_tax_base.levy_ceiling_exit import finance


class LevyTargetResetTests(unittest.TestCase):
    def test_synthetic_matched_comparison(self):
        cases = report()["synthetic_cases"]
        old, matching, boundary, below = cases.values()
        self.assertEqual([v["first_gap_to_own_target"] for v in cases.values()], [2, 0, 0, 0])
        self.assertEqual([v["first_gap_to_common_benchmark"] for v in cases.values()], [2, 2, 12, 13])
        self.assertEqual([v["second_gap_to_restored_target"] for v in cases.values()], [0, 0, 0, F(1, 5)])
        self.assertEqual(old["first_applied_rate"], matching["first_applied_rate"])
        self.assertEqual(old["second_levy_support_at_restored_target"],
                         matching["second_levy_support_at_restored_target"])
        self.assertEqual(boundary["minimum_permitted_first_target_for_full_second_period"], 46)
        self.assertEqual(below["minimum_permitted_first_target_for_full_second_period"], 46)

    def test_county_arithmetic_anchor_and_fixed_target_reduction(self):
        r = report()["minneapolis_baseline_hypothetical_only"]
        steps = fixed()["city_results"]["Minneapolis"]["persistent_capacity_shock"]["path"]
        self.assertEqual(r["hold_target"]["first_gap_to_common_benchmark"], steps[0]["shortfall"])
        self.assertEqual(r["hold_target"]["second_gap_to_restored_target"], steps[1]["shortfall"])
        self.assertEqual(r["match_available_levy"]["first_gap_to_own_target"], 0)
        self.assertEqual(r["last_target_with_full_recovery"]["second_gap_to_restored_target"], 0)
        self.assertGreater(r["one_million_below_threshold"]["second_gap_to_restored_target"], 0)

    def test_two_period_oracle_and_sharp_threshold(self):
        count = 0
        for b, d, c, q, t in product(range(1, 5), range(5), range(4), range(4), range(15)):
            if q > c or d*c > t:
                continue
            i = d*q
            roll = Roll(b, d, c, q, t)
            for l in (F(i), F(i+t, 2), F(t)):
                m = assay(roll, l)
                first = finance(l, b, d, q, c)
                second = finance(t, b, d, first["modeled_local_rate"], c)
                self.assertEqual(first["levy_supported"], m["first_levy_support"])
                self.assertEqual(second["levy_supported"], m["second_levy_support_at_restored_target"])
                self.assertEqual(m["first_gap_to_common_benchmark"], (t-l)+m["first_gap_to_own_target"])
                cutoff = m["minimum_permitted_first_target_for_full_second_period"]
                self.assertEqual(m["second_gap_to_restored_target"] == 0,
                                 cutoff is not None and cutoff <= l)
                if cutoff is not None:
                    self.assertEqual(assay(roll, cutoff)["second_gap_to_restored_target"], 0)
                    if cutoff > i:
                        self.assertGreater(assay(roll, (cutoff+i)/2)["second_gap_to_restored_target"], 0)
                count += 1
        self.assertGreater(count, 1500)

    def test_validation_and_no_pool(self):
        for case in (Roll(0, 1, 1, 0, 5), Roll(1, 3, 2, 1, 5), Roll(1, 1, 1, 2, 5)):
            with self.assertRaises(ValueError):
                assay(case, 5)
        p = Roll(100, 20, ".5", ".3", 58)
        for l in (5, 59):
            with self.assertRaises(ValueError):
                assay(p, l)
        a, b = report()["no_pool_control"].values()
        self.assertNotEqual(a["first_applied_rate"], b["first_applied_rate"])
        self.assertEqual(a["second_gap_to_restored_target"], b["second_gap_to_restored_target"])

    def test_report_matches(self):
        path = Path(__file__).parents[1] / "regional_tax_base" / "levy_target_reset_report.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(report(), default=str)))


if __name__ == "__main__":
    unittest.main()
