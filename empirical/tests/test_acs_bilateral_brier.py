from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

from validation.acs_bilateral_brier import assay


class ACSBilateralBrier(unittest.TestCase):
    def test_pooled_interval_matches_expanded_one_hot_losses(self):
        states = "abc"
        margins = dict.fromkeys(states, 2)
        support = sorted((i, j) for i in states for j in states if i != j)
        a = dict(zip(support, (4, 1, 2, 3, 5, 0)))
        b = dict(zip(support, (1, 4, 4, 1, 3, 2)))
        s = 5

        def loss(p, i, actual):
            return sum((Fraction(p[i, j], s) - (actual == j)) ** 2 for j in states if j != i)

        for fixed in ({}, {("a", "b"): 0}, {("a", "b"): 1}):
            grid = {(i, j): (fixed[i, j], 0) if (i, j) in fixed else None
                    for i in states for j in states}
            got = assay.paired_bounds(grid, margins, margins, a, b, s)
            direct = []
            for counts in product(range(3), repeat=6):
                n = dict(zip(support, counts))
                if any(n[p] != v for p, v in fixed.items()):
                    continue
                if any(sum(n[i, j] for j in states if j != i) != 2 or
                       sum(n[j, i] for j in states if j != i) != 2 for i in states):
                    continue
                # Independently expand counted movers rather than using affine costs.
                scores = [loss(a, i, j) - loss(b, i, j) for (i, j), count in n.items()
                          for _ in range(count)]
                direct.append(sum(scores) / len(scores))
            self.assertEqual(got, (min(direct), max(direct)))

    def test_reroutes_first_path_and_rejects_infeasible_support(self):
        supply, demand = {"a": 1, "b": 1}, {"x": 1, "y": 1}
        # The cheapest first edge a→x must be undone to allocate b.
        self.assertEqual(assay.transport_minimum(supply, demand, {
            ("a", "x"): -10, ("a", "y"): 1, ("b", "x"): 2,
        }), 3)
        with self.assertRaisesRegex(ValueError, "cannot fill"):
            assay.transport_minimum(supply, demand, {("a", "x"): 0, ("b", "x"): 0})
        self.assertEqual(assay.transport_minimum({"x": 0}, {"y": 0}, {}), 0)

    def test_refuses_malformed_frame_and_forecasts(self):
        margins = {"a": 1, "b": 1}
        grid = {(i, j): None for i in margins for j in margins}
        valid = {("a", "b"): 1, ("b", "a"): 1}
        for wrong in ({("a", "b"): 1}, {**valid, ("a", "a"): 0},
                      {**valid, ("a", "b"): 0}, {**valid, ("a", "b"): True}):
            with self.assertRaisesRegex(ValueError, "full normalized"):
                assay.paired_bounds(grid, margins, margins, wrong, valid, 1)
        with self.assertRaisesRegex(ValueError, "exceed"):
            assay.paired_bounds({**grid, ("b", "a"): (2, 0)}, margins, margins, valid, valid, 1)
        with self.assertRaisesRegex(ValueError, "positive integer scale"):
            assay.paired_bounds(grid, margins, margins, valid, valid, 0)

    def test_replay_empirical_mask_with_synthetic_scores(self):
        out = assay.build_report()
        self.assertEqual(out, json.loads(Path(assay.__file__).with_name("report.json").read_text()))
        self.assertEqual(out["national_suppression_share"], str(Fraction(28120, 7157607)))
        self.assertEqual(out["outbound_coverage"]["largest"], {"fips": "56", "share": "551/6749"})
        self.assertEqual(out["inbound_coverage"]["largest"], {"fips": "33", "share": "1220/24333"})
        self.assertEqual(out["illustrative_forecasts"]["pooled_brier_a_minus_b"],
                         ["-634/178940175", "386/59646725"])
        self.assertTrue(out["illustrative_forecasts"]["ranking_can_reverse"])
