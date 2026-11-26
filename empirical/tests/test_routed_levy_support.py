import json
import unittest
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

from empirical.regional_tax_base.levy_ceiling_exit import finance
from empirical.regional_tax_base.routed_levy_support import ExposureClass, assay, report


class RoutedLevySupportTests(unittest.TestCase):
    def test_same_moves_and_same_headroom_can_reverse_choice(self):
        cases = report()["cases"]
        a, b = cases["same_headroom_local_low"], cases["same_headroom_local_high"]
        for key in ("baseline_levy_limit", "baseline_levy_supported", "sum_capacity_loss_bounds",
                    "outside_allocation_lowest_then_highest_exposure"):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a["incremental_levy_support_loss_bounds"], (0, F(".2725")))
        self.assertEqual(b["incremental_levy_support_loss_bounds"], (F("1.7575"), F("2.2525")))
        self.assertEqual((a["outcome"], b["outcome"]), ("strict_deviation", "strict_restraint"))

    def test_equal_rate_switches_and_null_private_channel(self):
        cases = report()["cases"]
        self.assertEqual(cases["equal_rate_loose"]["outcome"], "strict_deviation")
        self.assertEqual(cases["equal_rate_boundary"]["outcome"], "routing_dependent")
        self.assertEqual(cases["equal_rate_boundary"]["incremental_levy_support_loss_bounds"],
                         (0, F("1.2625")))
        self.assertEqual(cases["equal_rate_tight"]["outcome"], "strict_restraint")
        self.assertEqual(cases["equal_rate_tight"]["incremental_levy_support_loss_bounds"][0],
                         F("3.11175"))
        self.assertEqual(cases["null_owner_exposure"]["outcome"], "strict_deviation")
        self.assertEqual(cases["null_owner_exposure"]["owner_continuation_loss_bounds"], (0, 0))
        self.assertEqual(cases["independent_private_loss"]["outcome"], "strict_restraint")
        self.assertEqual(cases["independent_private_loss"]["incremental_levy_support_loss_bounds"],
                         (0, 0))

    def test_existing_shortfall_is_not_attributed_to_exit(self):
        short = report()["cases"]["baseline_already_short"]
        self.assertEqual(short["baseline_target_shortfall"], 15)
        self.assertEqual(short["incremental_levy_support_loss_bounds"], (F("27.03"), F("29.01")))
        self.assertEqual(short["deviation_target_shortfall_bounds"], (F("42.03"), F("44.01")))

    def test_replay_matches_eagerly_checked_report(self):
        report_path = (Path(__file__).parents[1] / "regional_tax_base"
                       / "routed_levy_support_report.json")
        self.assertEqual(json.loads(report_path.read_text()), json.loads(json.dumps(report(), default=str)))

    def test_named_person_route_oracle_against_direct_levy_finance(self):
        # Three distinct named movers; impose every combination of eligibility.
        # Compare feasible subsets directly rather than reusing the bound algorithm.
        count = 0
        for weights, eligibility, inside_slots, outside_slots in product(
                ((0, 1, 3), (F(1, 2), F(3, 2), 3)), product(range(3), repeat=3),
                range(2, 5), range(1, 4)):
            classes = tuple(ExposureClass(e, int(j == 0), int(j == 1), int(j == 2))
                            for e, j in zip(weights, eligibility))
            for y, rates, target in product(range(4), ((0, 0), (F(1, 2), 0),
                                                         (F(1, 4), F(3, 4))), (12, 16, 20)):
                c, r = rates
                possible = [s for s in combinations(range(3), y)
                            if 3-y <= inside_slots and y <= outside_slots
                            and all(j == 2 or (j == 1) == (i in s)
                                    for i, j in enumerate(eligibility))]
                args = dict(pool_share="2/5", origin_weight="3/8", local_base=20,
                            distributed_base=8, target=target, local_ceiling=c,
                            prior_rate=r, owner_per_levy="3/2", nonfiscal_per_move="1/2", gain=2)
                if not possible:
                    with self.assertRaisesRegex(ValueError, "outside count infeasible"):
                        assay(classes, inside_slots, outside_slots, y, **args)
                    continue
                baseline = finance(target, 20, 8, r, c)["levy_supported"]
                values = []
                for s in possible:
                    local = 20 - F(3, 5) * sum(weights)
                    shared = 8 - F(3, 20) * sum(weights[i] for i in s)
                    values.append(finance(target, local, shared, r, c)["levy_supported"])
                res = assay(classes, inside_slots, outside_slots, y, **args)
                lo, hi = baseline - max(values), baseline - min(values)
                self.assertEqual(res["incremental_levy_support_loss_bounds"], (lo, hi))
                self.assertEqual(res["owner_deviation_advantage_bounds"],
                                 (F(1, 2) - F(3, 2)*hi, F(1, 2) - F(3, 2)*lo))
                for book, witness in zip(res["outside_allocation_lowest_then_highest_exposure"],
                                         (max(values), min(values))):
                    route = tuple(i for i, goes in enumerate(book) if goes)
                    self.assertIn(route, possible)
                    self.assertEqual(values[possible.index(route)], witness)
                count += 1
        self.assertGreater(count, 1000)

    def test_fit_constraints_and_zero_remaining_capacity(self):
        params = dict(pool_share=0, origin_weight=0, local_base=1, distributed_base=0,
                      target=1, local_ceiling=1, prior_rate=0, owner_per_levy=1,
                      nonfiscal_per_move=0, gain=1)
        classes = (ExposureClass(1, 0, 0, 1),)
        self.assertEqual(assay(classes, 0, 1, 1, **params)["outcome"], "tie")
        for override in (dict(local_base=0), dict(owner_per_levy=-1),
                         dict(distributed_base=2, prior_rate=1)):
            with self.assertRaises(ValueError):
                assay(classes, 0, 1, 1, **{**params, **override})
        self.assertEqual(assay((), 0, 0, 0, **params)["incremental_levy_support_loss_bounds"], (0, 0))


if __name__ == "__main__":
    unittest.main()
