import gzip
from pathlib import Path
import unittest

from validation.refund_clock.assay import assess, build, encode


class RefundClockTests(unittest.TestCase):
    def example(self, clock, inclusive=True, *, offered=True, wants=(False,True), loss=5, hold=40, price=80):
        return assess(hold,price,offered,inclusive,wants,loss,clock)

    def test_refund_clock_same_dispatch_but_reversal(self):
        early, late = self.example((11,11)), self.example((11,13))
        self.assertEqual((early["dispatch"],late["dispatch"],early["postal"],late["postal"]), (9,9,11,11))
        self.assertEqual((early["full_refund"], late["full_refund"]), (40,40))
        self.assertEqual((early["available"],late["available"]), (100,60))
        self.assertEqual((early["exit"],late["exit"]), ([False,True],[False,False]))
        self.assertEqual((early["margin"],late["margin"]), (-2,3))

    def test_refund_clock_exact_cutoff(self):
        self.assertEqual(self.example((11,12),True)["margin"], -2)
        self.assertEqual(self.example((11,12),False)["margin"], 3)
        self.assertEqual(self.example((11,13))["margin"],self.example((13,13))["margin"])

    def test_refund_clock_offer_desire_controls(self):
        for kwargs in ({"offered":False},{"wants":(False,False)}):
            r = self.example((11,11),**kwargs)
            self.assertTrue(r["affordable"])
            self.assertEqual(r["exit"],[False,False])
        r = self.example((11,11),wants=(True,True))
        self.assertEqual(r["exit"],[True,True])
        self.assertEqual(r["margin"],3)

    def test_refund_clock_amount_and_loss_controls(self):
        for clock in ((11,11),(11,13)):
            for h,p,v in [(0,80,True),(40,60,True),(40,120,False)]:
                self.assertEqual(self.example(clock,hold=h,price=p)["affordable"],v)
        self.assertEqual(self.example((11,11),loss=3)["margin"],0)
        self.assertEqual(self.example((11,11),loss=2)["margin"],1)
        with self.assertRaises(ValueError):
            self.example((11,11),hold=41)
        with self.assertRaises(ValueError):
            self.example((13,11))

    def test_refund_clock_grid_ledger_and_boundary(self):
        r = build()
        self.assertEqual(len(r["rows"]),720)
        for row in r["rows"]:
            e,b,l,m = row["scenarios"]
            self.assertEqual(e["affordable"] and not l["affordable"],
                             100-row["hold"] < row["price"] <= 100)
            self.assertEqual(b["available"], (e if row["inclusive"] else l)["available"])
            for key in ("available","outstanding","affordable","exit","margin"):
                self.assertEqual(l[key],m[key])
            for ar in row["scenarios"]:
                for cash, paid in zip(ar["remaining"],ar["paid"]):
                    self.assertGreaterEqual(cash,0)
                    self.assertEqual(cash+paid+ar["outstanding"],100)
        self.assertEqual(r["summary"]["before_to_late_transitions"],
                         {"extract->extract":672,"tie->extract":6,"restrain->extract":6,
                          "tie->tie":18,"restrain->restrain":18})

    def test_refund_clock_pinned_report(self):
        path = Path(__file__).resolve().parents[2] / "validation/refund_clock/report.json.gz"
        self.assertEqual(gzip.decompress(path.read_bytes()),encode(build()).encode())
