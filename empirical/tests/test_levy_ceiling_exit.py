from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import levy_ceiling_exit as r


class LevyCeilingExitTest(unittest.TestCase):
    def test_gap_and_reserve_against_independent_oracle(self):
        for base in range(1, 9):
            for dist in range(6):
                for cap in (F(0), F(2, 5), F(7, 5)):
                    for opening in (0, 3, 12):
                        prior, target = F(1, 3), 9
                        x = r.finance(target, base, dist, prior, cap, opening)
                        # An independent target/headroom allocation, not a rate calculation.
                        limit = base*cap + dist*prior
                        gap = max(0, target-limit)
                        self.assertEqual(x["levy_funding_gap"], gap)
                        self.assertEqual(x["unfunded_after_reserves"], max(0, target-limit-opening))
                        self.assertEqual(x["levy_supported"]+x["reserve_draw"]+
                                         x["unfunded_after_reserves"], target)
                        self.assertEqual(x["reserve_draw"]+x["reserves_left"], opening)
                        self.assertLessEqual(x["modeled_local_rate"], cap)

    def test_house_inputs_and_controlled_comparisons(self):
        cases = r.report()["synthetic_ceiling_and_capacity_shocks"]
        self.assertEqual(cases["baseline"]["modeled_local_rate"], F(".337"))
        self.assertEqual(cases["baseline"]["signed_headroom"], 260000)
        self.assertEqual(cases["only_distribution_loss"]["signed_headroom"], 50000)
        self.assertEqual(cases["combined_loss_at_exact_ceiling"]["signed_headroom"], 0)
        self.assertEqual(cases["combined_loss_at_exact_ceiling"]["levy_funding_gap"], 0)
        self.assertEqual(cases["combined_loss_looser_cap"]["levy_funding_gap"], 0)
        self.assertEqual(cases["combined_loss_no_reserve"]["unfunded_after_reserves"], 20000)
        self.assertEqual(cases["combined_loss_covered_by_reserve"]["reserves_left"], 10000)
        self.assertEqual(cases["identical_gap_after_prior_reserve_draw"]["unfunded_after_reserves"], 10000)

    def test_guards(self):
        for args in ((1, 0, 1, 1, 1), (1, 1, 2, 1, 1), (1, 1, -1, 1, 1),
                     (1, 1, 0, 1, 1, -1)):
            with self.assertRaises(ValueError):
                r.finance(*args)

    def test_committed_report_replays(self):
        expected = json.dumps(r.report(), indent=1, sort_keys=True, default=str) + "\n"
        self.assertEqual(Path(r.__file__).with_name("levy_ceiling_exit_report.json").read_text(),
                         expected)
