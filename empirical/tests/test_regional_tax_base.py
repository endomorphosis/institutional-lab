from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import replay


class RegionalTaxBaseTest(unittest.TestCase):
    def test_synthetic_counterfactual(self):
        cases = replay.report()["synthetic"]["cases"]
        self.assertEqual(cases["unpooled_inside"]["allocated_member_capacity_change"], (-100, 100, 0))
        self.assertEqual(cases["unpooled_outside"]["allocated_member_capacity_change"], (-100, 0, 0))
        self.assertEqual(cases["pooled_inside"]["allocated_member_capacity_change"], (-60, 60, 0))
        self.assertEqual(cases["pooled_outside"]["allocated_member_capacity_change"], (-75, -5, -20))
        self.assertEqual(cases["pooled_outside"]["regional_pool_change"], -40)
        self.assertFalse(cases["pooled_inside"]["origin_loss_covers_synthetic_threshold_70"])
        self.assertTrue(cases["pooled_outside"]["origin_loss_covers_synthetic_threshold_70"])

    def test_independent_marginal_accounting(self):
        base = (11, 20, 32)
        for d, rate, a, b, m in itertools.product((1, 2, None), (F(0), F(1,3), F(1)),
                                                   range(5), range(5), range(12)):
            if a+b > 4:
                continue
            weights = (F(a,4), F(b,4), F(4-a-b,4))
            x = replay.relocate(base, m, d, rate, iter(weights))
            direct = (1-rate)*m
            if d is None:
                self.assertEqual(x["allocated_member_capacity_change"],
                                 (-direct - weights[0]*rate*m, -weights[1]*rate*m, -weights[2]*rate*m))
                self.assertEqual(x["regional_pool_change"], -rate*m)
                self.assertEqual(x["outside_capacity_change"], m)
            else:
                self.assertEqual(x["allocated_member_capacity_change"],
                                 (-direct, direct if d==1 else 0, direct if d==2 else 0))
                self.assertEqual(x["regional_pool_change"], 0)
            self.assertEqual(sum(x["allocated_member_capacity_change"]) + x["outside_capacity_change"], 0)

    def test_guards_and_replay(self):
        for b,r,w in [([1,2],F(1,2),[1,0,0]), ([1,1,1],F(3,2),[1,0,0]),
                      ([1,1,1],F(1,2),[1,1,0]), ([-1,2,2],F(1,2),[1,0,0])]:
            with self.assertRaises(ValueError):
                replay.allocate(b,r,w)
        for m,d in [(2,1), (1,0), (1,True), (1,1.0), (-1,None)]:
            with self.assertRaises(ValueError):
                replay.relocate((1,1,1),m,d,0,(1,0,0))
        actual=Path(replay.__file__).with_name("report.json").read_text()
        self.assertEqual(actual,json.dumps(replay.report(), indent=1, sort_keys=True, default=str)+"\n")
