import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.regional_exit_routing import assay, report
from empirical.regional_tax_base.replay import allocate


class RegionalExitRoutingTests(unittest.TestCase):
    def test_threshold_reversal_under_matched_exit(self):
        cases = report()["scenarios"]
        for key, outside, loss, mode, cutoff in (
            ("mostly_inside_feasible", (20, 50), (63, F(135, 2)), "strict_deviation", None),
            ("mostly_outside_required", (80, 100), (72, 75), "strict_restraint", 80),
            ("either_outcome_feasible", (50, 80), (F(135, 2), 72), "routing_dependent", 67),
            ("zero_private_link_control", (50, 80), (0, 0), "strict_deviation", None),
            ("no_pool_control", (50, 80), (100, 100), "strict_restraint", 50),
        ):
            with self.subTest(key=key):
                row = cases[key]
                self.assertEqual(row["completed_incremental_moves"], 100)
                self.assertEqual(row["outside_moves_bounds"], outside)
                self.assertEqual(row["owner_continuation_loss_bounds"], loss)
                self.assertEqual(row["classification"], mode)
                self.assertEqual(row["minimum_feasible_outside_moves_for_strict_restraint"], cutoff)

    def test_exhaustive_splits_against_shared_pool_ledger(self):
        for n, cb, cc, p, w in itertools.product(range(7), range(6), range(6),
                                                 (0, F(2, 5), 1), (0, F(3, 8), 1)):
            if n > cb + cc:
                continue
            # Third ledger entry is zero (C is not a member of the pool).
            before, _ = allocate((10, 5, 0), p, (w, 1-w, 0))
            flows = {}
            for inside in range(cb + 1):
                for outside in range(cc + 1):
                    if inside + outside == n:
                        after, _ = allocate((10-n, 5+inside, 0), p, (w, 1-w, 0))
                        capacity = before[0] - after[0]
                        flows[outside] = capacity
            self.assertTrue(flows)
            row = assay(n, cb, cc, pool_share=p, origin_weight=w,
                        exposure_per_move=1, owner_value_per_capacity="1/2",
                        nonfiscal_loss_per_move="1/4", gain=2)
            self.assertEqual(row["outside_moves_bounds"], (min(flows), max(flows)))
            self.assertEqual(row["origin_public_capacity_loss_bounds"], (min(flows.values()), max(flows.values())))
            payoff = [2 - c / 2 - F(n, 4) for c in flows.values()]
            self.assertEqual(row["owner_deviation_advantage_bounds"], (min(payoff), max(payoff)))
            required = min((x for x, c in flows.items() if 2 < c / 2 + F(n, 4)), default=None)
            self.assertEqual(row["minimum_feasible_outside_moves_for_strict_restraint"], required)

    def test_ties_and_invalid_capacity(self):
        base = dict(pool_share=1, origin_weight=1, exposure_per_move=1,
                    owner_value_per_capacity=1, nonfiscal_loss_per_move=0)
        self.assertEqual(assay(2, 2, 2, gain=0, **base)["classification"], "weak_restraint")
        self.assertEqual(assay(2, 2, 2, gain=2, **base)["classification"], "weak_deviation")
        self.assertEqual(assay(2, 2, 0, gain=0, **base)["classification"], "tie")
        with self.assertRaises(ValueError):
            assay(3, 1, 1, gain=2, **base)
        with self.assertRaises(ValueError):
            assay(True, 1, 1, gain=2, **base)
        with self.assertRaises(ValueError):
            assay(2, 1, 1, gain=2, **(base | {"origin_weight": "3/2"}))
