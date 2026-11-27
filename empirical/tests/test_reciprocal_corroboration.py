"""Exhaustive small linked-record oracle for the corroboration bounds."""

import unittest
from fractions import Fraction as F
from itertools import combinations, product

from validation.reciprocal_corroboration.assay import bounds, joint_bounds, joint_table, report


def flags_by_marginals(n):
    """Enumerate records by choice of individually flagged opportunity IDs."""
    universe = tuple(range(n))
    subsets = [set(x) for k in range(n + 1) for x in combinations(universe, k)]
    values = {(a, b): set() for a, b in product(range(n + 1), repeat=2)}
    for left, right in product(subsets, repeat=2):
        values[len(left), len(right)].add(len(left & right))
    return values


class TestReciprocalCorroboration(unittest.TestCase):
    def test_linked_record_sharpness(self):
        n = 5
        linked = flags_by_marginals(n)
        for (a, b), valid in linked.items():
            lo, hi = joint_bounds(F(a, n), F(b, n))
            self.assertEqual({j for j in range(n + 1) if lo <= F(j, n) <= hi}, valid)
        for (a, b), (c, d) in product(linked, repeat=2):
            f_marginals, s_marginals = (F(a, n), F(b, n)), (F(c, n), F(d, n))
            for grace in (0, 1, 2):
                finite = [
                    F(-3800) + F(7600 * (s - f), (n + f) * 2**grace)
                    for f, s in product(linked[a, b], linked[c, d])
                ]
                r = bounds(f_marginals, s_marginals, grace=grace)
                for expected, cert in (
                    (min(finite), r["minimum_certificate"]),
                    (max(finite), r["maximum_certificate"]),
                ):
                    self.assertEqual(cert["honor_minus_refuse"], expected)
                    for table, (left, right) in (
                        (cert["complying_donor_table"], f_marginals),
                        (cert["refusing_donor_table"], s_marginals),
                    ):
                        self.assertEqual(sum(table.values()), 1)
                        self.assertGreaterEqual(min(table.values()), 0)
                        self.assertEqual(table["both"] + table["left_only"], left)
                        self.assertEqual(table["both"] + table["right_only"], right)
                self.assertEqual(r["strict_honor_under_all_couplings"], all(v > 0 for v in finite))
                self.assertEqual(r["strict_honor_under_some_coupling"], any(v > 0 for v in finite))

    def test_witnesses(self):
        r = report()
        self.assertEqual(r["single_monitor_honor_minus_refuse"], F(-190, 3))
        b = r["immediate_cutoff_sharp_range"]
        self.assertEqual(b["minimum_certificate"]["honor_minus_refuse"], F(-4180, 3))
        self.assertEqual(b["maximum_certificate"]["honor_minus_refuse"], 2204)
        g = r["one_future_grace_period_sharp_range"]
        self.assertEqual(g["maximum_certificate"]["honor_minus_refuse"], -798)
        self.assertFalse(g["strict_honor_under_some_coupling"])
        slice_ = r["common_draw_probability_sensitivity"]
        self.assertEqual(
            [slice_[key]["honor_minus_refuse"] for key in ("0", "641/741", "9/10", "1")],
            [F(12179, 26), 0, F(-133, 8), F(-190, 3)],
        )

    def test_input_domain(self):
        for x in (False, 0.2, "1/5", F(-1, 2), F(3, 2)):
            with self.subTest(x=x), self.assertRaises(ValueError):
                joint_bounds(x, 1)
            with self.subTest(x=x), self.assertRaises(ValueError):
                joint_table(0, 1, x)
        with self.assertRaises(ValueError):
            joint_table(F(3, 4), F(3, 4), F(1, 4))
        with self.assertRaises(ValueError):
            joint_table(F(1, 4), F(3, 4), F(1, 2))
        with self.assertRaises(ValueError):
            bounds((0, 0), (1, 1), grace=True)
