"""Contract checks and exact synthetic replay, not an observational data test."""
from itertools import product
from pathlib import Path
import json
import unittest

from institutional_lab.custody_arrears import Close, POLICIES, PRIORITIES, simulate
from validation.custody_arrears.replay import report
from validation.split_custody_payments import replay as historical


ROOT = Path(__file__).resolve().parents[2]


class CustodyArrearsTest(unittest.TestCase):
    def test_expiry_strictly_after_inclusive_deadline(self):
        closes = (Close(2,1,1,2,0), Close(2,2,2,0,0), Close(2,2,2,0,0))
        out = simulate("joint_all","oldest_first",2,closes,max_wait=1)
        self.assertEqual(out["trace"][1]["standing_attempts"],
                         [{"due":1,"deadline":2,"amount":2,"status":"paid_late"}])
        never = (closes[0],closes[0],closes[0])
        pre = simulate("joint_all","oldest_first",2,never[:2],max_wait=1)
        self.assertEqual(pre["totals"]["expired"],0)
        self.assertTrue(pre["closing_pending_is_right_censored"])
        post = simulate("joint_all","oldest_first",2,never,max_wait=1)
        self.assertEqual(post["trace"][2]["expired_at_open"],[{"due":1,"amount":2}])

    def test_recovery_is_not_on_time_continuity(self):
        handoff=report()["scenarios"]["handoff_at_10"]
        j=handoff["joint_all/oldest_first/1"]
        c=handoff["continuity_joint/oldest_first/1"]
        no=handoff["joint_all/oldest_first/0"]
        self.assertEqual((j["closing_cash"],c["closing_cash"]), (1,1))
        self.assertEqual((j["totals"]["paid_standing"],c["totals"]["paid_standing"]), (6,6))
        self.assertEqual((j["totals"]["paid_on_time"],c["totals"]["paid_on_time"]), (4,6))
        self.assertEqual((j["totals"]["discretionary"], no["totals"]["discretionary"]), (3,6))
        self.assertEqual((no["totals"]["paid_standing"], no["totals"]["expired"]), (4,2))

    def test_priority_changes_which_claim_then_expiry(self):
        cases=report()["scenarios"]
        early, late = (cases[f"scarce_{when}_at_8"] for when in ("prefix","followup"))
        a,b = (early[f"joint_all/{p}/1"] for p in PRIORITIES)
        for o in (a,b):
            self.assertEqual(o["totals"]["paid_standing"],4)
            self.assertEqual(o["totals"]["pending_standing"],2)
            self.assertEqual(o["closing_cash"],1)
        self.assertEqual([x["due"] for x in a["trace"][-1]["closing_pending_claims"]],[3])
        self.assertEqual([x["due"] for x in b["trace"][-1]["closing_pending_claims"]],[2])
        a,b = (late[f"joint_all/{p}/1"] for p in PRIORITIES)
        self.assertEqual((a["totals"]["paid_standing"],b["totals"]["paid_standing"]),(6,4))
        self.assertEqual((a["totals"]["paid_on_time"],b["totals"]["paid_on_time"]),(2,4))
        self.assertEqual((a["totals"]["expired"],b["totals"]["expired"]),(0,2))

    def test_live_channel_pays_standing_not_discretion(self):
        a,b=(report()["scenarios"]["live_channel_but_no_custodian"][f"{p}/oldest_first/1"]
             for p in ("joint_all","continuity_joint"))
        self.assertEqual((a["totals"]["pending_standing"],b["totals"]["paid_on_time"]),(2,2))
        self.assertEqual((a["totals"]["discretionary"],b["totals"]["discretionary"]),(0,0))
        cases=report()["scenarios"]
        rows=cases["split_channel_outage"]
        a,b=(rows[f"{p}/oldest_first/1"] for p in ("joint_all","continuity_joint"))
        self.assertEqual(a["trace"],b["trace"])

    def test_unfunded_earlier_claim_does_not_block_later_claim(self):
        q=report()["scenarios"]["skip_individually_unfunded"]["joint_all/oldest_first/1"]
        self.assertEqual([x["status"] for x in q["trace"][-1]["standing_attempts"]],
                         ["unfunded","paid_on_time"])
        self.assertEqual((q["totals"]["paid_on_time"],q["totals"]["pending_standing"]),(2,5))

    def test_no_wait_matches_historical_cash_movement(self):
        # Exhaustive small single-transition contrast, both priorities.
        for office,custody,req,amount,disp,live,cash,pol,priority in product(
            (None,1,2),(None,1,2),(1,2),range(3),range(3),(False,True),range(4),POLICIES,PRIORITIES
        ):
            shape=(office,custody,req,amount,disp,live)
            old=historical.settle(pol,cash,historical.Close(*shape))
            now=simulate(pol,priority,cash,(Close(*shape),),max_wait=0)
            self.assertEqual(old["closing"],now["closing_cash"])
            self.assertEqual(old["standing_paid"],now["totals"]["paid_on_time"])
            self.assertEqual(old["discretionary_paid"],now["totals"]["discretionary"])

    def test_malformed_roles_inputs_and_window_rejected(self):
        for args in ((True,1,1,0,0),(1,1,1,1,1,1),(1,1,1,1,1,True,-1)):
            with self.assertRaises(ValueError):
                Close(*args)
        for closes,wait in (([],1),([{}],1),([Close(1,1,1,0,0)],True)):
            with self.assertRaises(ValueError):
                simulate("joint_all","oldest_first",0,closes,max_wait=wait)

    def test_exact_frozen_report_and_ledgers(self):
        a=report()
        expected=(ROOT/"validation/custody_arrears/report.json").read_text()
        self.assertEqual(json.dumps(a,sort_keys=True,indent=2)+"\n",expected)
        for rows in a["scenarios"].values():
            for case in rows.values():
                for x in case["trace"]:
                    c=x["cumulative"]
                    self.assertEqual(c["booked"], c["expired"]+c["pending_standing"]+c["paid_standing"])
                    self.assertEqual(case["opening_cash"]+c["top_up"],
                                     x["closing_cash"]+c["paid_standing"]+c["discretionary"])


if __name__ == "__main__":
    unittest.main()
