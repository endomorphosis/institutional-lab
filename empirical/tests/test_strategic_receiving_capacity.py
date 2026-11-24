from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import unittest

from validation.strategic_receiving_capacity import assay as a


class StrategicReceivingCapacityTests(unittest.TestCase):
    def test_only_joint_build_changes_origin_policy_and_vacates_new_slots(self):
        rows = a.board((5, 5), (1, 1))
        self.assertEqual([r.policy for r in rows.values()],
                         ["display", "display", "display", "service"])
        self.assertEqual([r.arrivals for r in rows.values()],
                         [(2, 0), (2, 1), (3, 0), (2, 0)])
        self.assertEqual([r.net_destination for r in rows.values()],
                         [(0, 0), (0, 4), (4, 0), (-1, -1)])
        self.assertEqual([r.joint_value for r in rows.values()], [12, 18, 19, 34])
        self.assertEqual(a.pure_equilibria(rows), [(0, 1), (1, 0)])

    def test_mixed_indifference_and_expected_value(self):
        rows = a.board((5, 5), (1, 1))
        mix = a.interior_equilibrium(rows)
        self.assertEqual(mix, (Q(4, 5), Q(4, 5)))
        self.assertEqual(a.expected_joint(rows, *mix), Q(704, 25))
        self.assertEqual(a.interior_equilibrium(a.board((2, 7), (1, 2))),
                         (Q(5, 7), Q(1, 2)))

    def test_pure_and_mixed_results_match_independent_algebra(self):
        for r, s, k, j in product(range(5), repeat=4):
            rows = a.board((r, s), (k, j))
            # Include exact ties and zero costs in the pure cases.
            oracle = [(b, c) for b, c in a.PROFILES
                      if (2 * b - 1) * ((1 - c) * r - k) >= 0
                      and (2 * c - 1) * ((1 - b) * s - j) >= 0]
            self.assertEqual(a.pure_equilibria(rows), oracle)
            want = (Q(s - j, s), Q(r - k, r)) if 0 < k < r and 0 < j < s else None
            self.assertEqual(a.interior_equilibrium(rows), want)

    def test_joint_optimum_is_not_assumed_to_be_full_build(self):
        low = a.summarize((5, 5), (1, 1))
        high = a.summarize((30, 30), (1, 1))
        self.assertEqual(low["joint_value_maximizers"], [(1, 1)])
        self.assertEqual(high["joint_value_maximizers"], [(1, 0)])
        self.assertIn((1, 0), high["pure_equilibria"])
        self.assertEqual(a.pure_equilibria(a.board((0, 0), (1, 1))), [(0, 0)])

    def test_report_and_input_validation(self):
        pinned = Path(a.__file__).with_name("report.json").read_text()
        self.assertEqual(pinned, json.dumps(a.report(), sort_keys=True, separators=(",", ":"),
                                           default=str) + "\n")
        for surplus, cost in [((0, 0), (-1, 1)), ((False, 0), (1, 1)), ((0,), (1, 1))]:
            with self.assertRaises(ValueError):
                a.board(surplus, cost)
