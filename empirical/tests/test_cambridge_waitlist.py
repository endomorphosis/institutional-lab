from fractions import Fraction as F
from itertools import combinations
import unittest

from empirical.cambridge_waitlist.replay import PUBLISHED, moment_witness, report


class TestCambridgeWaitlist(unittest.TestCase):
    def test_stage_arithmetic(self):
        r = report()
        self.assertEqual(tuple(r["published_estimation_sample_stages"].values()), (6818, 1725, 573, 163))
        v = r["stage_count_ratios_not_transition_estimates"]
        self.assertEqual(v["offer_per_initial"], F(163, 1725))
        self.assertEqual(v["final_per_initial"] * v["offer_per_final"], v["offer_per_initial"])

    def test_exact_error_aggregates(self):
        d = report()["mean_wait_diagnostics"]
        self.assertEqual(d["equal_development_weight_mean_error_years"], F(1802, 1300))
        self.assertEqual(d["equal_development_weight_mae_years"], F(2114, 1300))
        self.assertEqual(d["equal_development_weight_mse_years_squared"], F(583272, 130000))
        self.assertEqual(d["mean_shift_leave_one_development_out_mae_years"], F(23668, 15600))
        self.assertEqual(d["errors_sim_minus_data_years"]["Jackson Gardens"], F("4.40"))
        self.assertIsNone(report()["published_development_waits_years"]["Lincoln Way"]["data_sd"])

    def test_order_comparison_and_threshold_screen(self):
        d = report()["mean_wait_diagnostics"]
        k = d["pairwise_counts"]
        self.assertEqual(k, {"concordant": 47, "reversed": 28, "tied_as_published": 3})
        self.assertEqual(sum(k.values()), len(list(combinations(PUBLISHED, 2))))
        self.assertIn(("Jackson Gardens", "Washington Elms"), d["strict_reversals"])
        self.assertEqual({x: len(d["mean_wait_screen"][x])
                          for x in ("simulated", "data", "disagrees")},
                         {"simulated": 4, "data": 7, "disagrees": 7})

    def test_witnesses_direct_second_moment(self):
        w = report()["nonidentification_example"]["witnesses"]
        self.assertEqual([x["chance_by_deadline"] for x in w], [F(4, 5), F(4, 13)])
        for row in w:
            dist = row["law_years_and_probability"]
            self.assertEqual(sum(prob for _, prob in dist), 1)
            self.assertEqual(sum(x*x*p for x, p in dist), F("2.39")**2 + F("1.47")**2)
            self.assertEqual(row["mean_years"], F("2.39"))

    def test_invalid_negative_wait(self):
        with self.assertRaises(ValueError):
            moment_witness(F("2.39"), F("1.47"), 2, 3)
