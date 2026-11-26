from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import contribution_floor as floor


class RegionalContributionFloorTest(unittest.TestCase):
    def test_closed_form_against_two_balances(self):
        for amount in (0,1,20,67,100,133):
            for d in range(160):
                v = floor.matched(d, amount=amount)
                q = min(d, amount)
                changes = (-F(3,5)*amount-F(3,20)*q,
                           F(3,5)*amount+F(7,20)*q, -F(1,5)*q)
                self.assertEqual(v["pool_change"], -F(2,5)*q)
                self.assertEqual(v["allocated_member_capacity_change"], changes)
                self.assertEqual(v["combined_inside_change"], 0)
                outside = floor.matched(d, amount=amount, outside=True)
                self.assertEqual(outside["combined_inside_change"], -amount)
                self.assertEqual(outside["outside_capacity_change"], amount)
                if d >= amount:
                    self.assertEqual(changes[0], outside["allocated_member_capacity_change"][0])
                    self.assertEqual(v["pool_change"], outside["pool_change"])

    def test_exact_threshold_and_auditor(self):
        self.assertFalse(floor.matched(66)["origin_loss_meets_70"])
        self.assertTrue(floor.matched(67)["origin_loss_meets_70"])
        self.assertEqual(-floor.matched(66)["allocated_member_capacity_change"][0], F(699,10))
        self.assertEqual(-floor.matched(67)["allocated_member_capacity_change"][0], F(1401,20))
        a = floor.auditor_replay()
        self.assertTrue(a["nearest_dollar_matches"])
        self.assertEqual(a["exact_before_rounding"], F(10933182,5))
        self.assertGreater(a["reported_fraction_of_current"], F(2,5))

    def test_report_and_guards(self):
        for d,m,o in [(-1,100,False),(0,-1,False),(True,0,False),(0,1,1)]:
            with self.assertRaises(ValueError):
                floor.matched(d,amount=m,outside=o)
        with self.assertRaises(ValueError):
            floor.allocate((2,3,4),(-1,0,0))
        p=Path(floor.__file__).with_name("floor_report.json")
        self.assertEqual(p.read_text(),json.dumps(floor.report(),indent=1,sort_keys=True,default=str)+"\n")
