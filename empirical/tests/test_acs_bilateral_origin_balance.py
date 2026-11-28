from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.acs_bilateral_origin_balance import assay


class ACSBilateralOriginBalance(unittest.TestCase):
    def test_joint_bounds_use_one_table(self):
        supply, demand = {"a": 1, "b": 1}, {"x": 1, "y": 1}
        offsets = {"a": 0, "b": 0}
        costs = {(i, j): 12 if j == "y" else 0 for i in supply for j in demand}
        out = {"a": 2, "b": 3}

        def by(weights):
            return assay.solve(supply, demand, offsets, costs, out, weights, 2)

        self.assertEqual(by({"a": 1}), (0, F(3, 2)))
        self.assertEqual(by({"b": 1}), (0, 1))
        self.assertEqual(by({"a": F(1, 2), "b": F(1, 2)}), (F(1, 2), F(3, 4)))
        self.assertEqual(by({"a": F(2, 5), "b": F(3, 5)}), (F(3, 5), F(3, 5)))
        for weights in ({}, {"a": F(3, 4)}, {"a": 1.0}, {"x": 1}, {"a": 2, "b": -1}):
            with self.assertRaisesRegex(ValueError, "normalized weights"):
                by(weights)

    def test_strict_sign_not_endpoint_equality(self):
        self.assertEqual(assay.classify((-2, -1)), "persistence")
        self.assertEqual(assay.classify((1, 2)), "pooled")
        self.assertEqual(assay.classify((0, 0)), "tie")
        for interval in ((-1, 0), (-1, 1), (0, 1)):
            self.assertEqual(assay.classify(interval), "not_a_strict_uniform_winner")

    def test_frozen_pair_geographic_result(self):
        data = assay.build_report()
        self.assertEqual(data, json.loads(Path(assay.__file__).with_name("report.json").read_bytes()))
        self.assertEqual(data["origin_strict_order_counts"], {"persistence": 49, "pooled": 2})
        self.assertEqual({k for k, row in data["per_origin"].items()
                          if row["classification"] == "pooled"}, {"02", "56"})
        lo, hi = map(F, data["equal_origin_joint"])
        outer_lo, outer_hi = map(F, data["equal_origin_outer_from_individual_intervals"])
        self.assertLess(outer_lo, lo)
        self.assertLess(hi, outer_hi)
        self.assertLess(hi, F(-32, 1000))
        self.assertLess(F(-33, 1000), lo)
        self.assertLess(hi, F(data["mover_pooled"][0]))
