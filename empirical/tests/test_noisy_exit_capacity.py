import json
import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement
from pathlib import Path

from validation.noisy_exit_capacity.assay import (
    bounds,
    common,
    concentrated,
    independent,
    moments,
    report,
    subset_settlements,
)

from validation.score_exit_capacity.assay import settle


class NoisyExitCapacityTests(unittest.TestCase):
    def test_report_reproducible(self):
        path = Path(__file__).resolve().parents[2] / "validation/noisy_exit_capacity/report.json"
        self.assertEqual(json.loads(path.read_text()), report())

    def test_matched_pairwise_counterexample(self):
        cases = report()["cases"]
        lo = cases["matched_pairwise_leave_display"]
        hi = cases["matched_pairwise_deter_display"]
        for key, value in (
            ("display_flag_rate", "3/5"),
            ("service_false_alarm_rate", "1/5"),
            ("display_joint_flag_rate", "2/5"),
            ("service_joint_flag_rate", "1/5"),
        ):
            self.assertEqual(lo[key], value)
            self.assertEqual(hi[key], value)
        self.assertEqual(lo["service_count_mass"], hi["service_count_mass"])
        self.assertEqual((lo["settled_gap"], hi["settled_gap"]), ("6/5", "7/5"))
        self.assertEqual((lo["best_response"], hi["best_response"]), ("display", "service"))

    def test_matched_pairwise_laws_agree_without_a_capacity_bottleneck(self):
        cases = report()["cases"]
        for key in ("matched_pairwise_leave_display", "matched_pairwise_deter_display"):
            case = cases[key]
            display = tuple(F(v) for v in case["display_count_mass"])
            service = tuple(F(v) for v in case["service_count_mass"])
            self.assertEqual(moments(display, 4)[2] - moments(service, 4)[2], F(8, 5))
            self.assertEqual(moments(display, 0)[2] - moments(service, 0)[2], 0)

    def test_independence_and_common_shocks_do_not_deter(self):
        cases = report()["cases"]
        self.assertEqual(cases["independent"]["service_advantage"], "-116/125")
        self.assertEqual(cases["common_shocks"]["service_advantage"], "-8/5")
        self.assertEqual(cases["upper_bound"]["service_advantage"], "4/5")

    def test_general_sharpness_including_empty_and_slack_capacity(self):
        for n in range(2, 9):
            for c in range(n + 1):
                for i in range(11):
                    pd, ps = F(i, 10), F(10 - i, 10)
                    dl, du = common(n, pd), concentrated(n, pd)
                    sl, su = common(n, ps), concentrated(n, ps)
                    lower, upper = bounds(n, c, pd, ps)
                    self.assertEqual(moments(dl, c)[0], pd)
                    self.assertEqual(moments(du, c)[0], pd)
                    self.assertEqual(subset_settlements(dl, c) - subset_settlements(su, c), lower)
                    self.assertEqual(subset_settlements(du, c) - subset_settlements(sl, c), upper)

    def test_exhaustive_tenths_oracle_and_matched_bounds(self):
        by_rate = {}
        matched = set()
        examined = 0
        for cuts in combinations_with_replacement(range(11), 4):
            mass = tuple(F(b - a, 10) for a, b in zip((0, *cuts), (*cuts, 10)))
            rate, pair, settled = moments(mass, 2)
            self.assertEqual(settled, subset_settlements(mass, 2))
            lo, hi = by_rate.get(rate, (settled, settled))
            by_rate[rate] = min(lo, settled), max(hi, settled)
            if (rate, pair) == (F(3, 5), F(2, 5)):
                matched.add(settled)
            examined += 1
        self.assertEqual(examined, 1001)
        self.assertEqual((min(matched), max(matched)), (F(8, 5), F(9, 5)))
        for rate, (lo, hi) in by_rate.items():
            self.assertGreaterEqual(lo, 2 * rate)
            self.assertLessEqual(hi, min(4 * rate, 2))

    def test_matches_prior_migration_allocator_at_each_realized_count(self):
        for k in range(5):
            state = settle("display", k, (2, 2), True)
            self.assertEqual(state.demand, 2 + k)
            self.assertEqual(state.arrivals, (2, min(k, 2)))
        base = report()
        self.assertEqual(base["baseline_arrivals_b_c"], [2, 0])
        self.assertEqual(base["display_premium"], 4)
        self.assertEqual(base["incumbent_loss_per_exit"], 3)

    def test_invalid_laws_and_capacity(self):
        for law in ((F(1),), (F(1), F(1), F(0)), (F(2), F(-1), F(0))):
            with self.assertRaises(ValueError):
                moments(law, 1)
        with self.assertRaises(ValueError):
            moments(independent(4, F(1, 2)), 5)
        with self.assertRaises(ValueError):
            bounds(4, 2, F(101, 100), F(0))
