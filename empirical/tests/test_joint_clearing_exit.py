"""Exact timing dependence, sources, and independently enumerated ticket laws."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from institutional_lab.joint_clearing_exit import compare, counts, funded_paths, SCHEDULES
from validation.joint_clearing_exit import assay

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get("PAT_PORTIN_OIG_PDF", ROOT.parent/"source"/assay.PATERSON["filename"]))


class JointClearingExitTest(unittest.TestCase):
    def test_matched_review_different_deadline_cash(self):
        late, early = funded_paths()
        self.assertEqual(late["through_review"],early["through_review"])
        self.assertEqual((late["at_due"]["cash_gap_for_due_cents"],early["at_due"]["cash_gap_for_due_cents"]),
                         (2000,0))
        self.assertEqual(late["through_review"]["legacy_claim_remainder_cents"],4000)

    def test_exact_equal_means_with_opposite_choices(self):
        rows = assay.report()["synthetic_only"]["named_equal_marginal_cases"]
        laws = ("coincident","independent","offset")
        for rule, expected in (("any_exit",("1","0","-1")),("both_exit",("-1","0","1")),
                               ("linear_only",("0","0","0"))):
            selected = [rows[rule][law] for law in laws]
            self.assertEqual([x["expected_exits_if_extracting"] for x in selected],["1"]*3)
            self.assertEqual([x["extraction_advantage_vs_restraint"] for x in selected],list(expected))
            self.assertEqual(selected[1]["best_actions"],["extract","restrain"])
        self.assertEqual([rows["any_exit"][law]["probability_any_exit_if_extracting"] for law in laws],
                         ["1/2","3/4","1"])

    def test_all_small_labeled_ticket_assignments(self):
        for n in range(1,6):
            expected = {}
            for raw in product((0,1,2,3),repeat=n):
                h = Counter(raw)
                b,c,j = h[2]+h[3],h[1]+h[3],h[3]
                d = (h[0],h[1],h[2],h[3])
                self.assertEqual(expected.setdefault((b,c,j), d),d)
            for b,c,j in product(range(n+1),repeat=3):
                if (b,c,j) not in expected:
                    with self.assertRaises(ValueError):
                        counts(n,b,c,j)
                    continue
                self.assertEqual(counts(n,b,c,j),expected[b,c,j])
                h = expected[b,c,j]
                for gain,per,fixed,trigger in SCHEDULES.values():
                    r = compare(n,b,c,j,gain,per,fixed,trigger)
                    # Ticketwise loss enumeration, not the overlap formula.
                    departures = [0]*h[0] + [1]*(h[1]+h[2]) + [2]*h[3]
                    target = gain - sum(Fraction(per*i+(fixed if i>=trigger else 0),n) for i in departures)
                    self.assertEqual(r["extraction_advantage_vs_restraint"],str(target))
                    self.assertEqual([int(x["weight"]) for x in r["path_rows"]],list(h))

    def test_no_decision_on_bad_timing_or_payoff_input(self):
        for args in ((0,0,0,0),(4,5,0,0),(4,3,3,1),(4,0,1,1),(True,0,0,0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                counts(*args)
        for args in ((-1,2,4,1),(5,2,4,0),(5,2,4,3),(5,2,False,1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                compare(4,2,2,1,*args)

    def test_all_grid_and_exact_report_replay(self):
        r = assay.report()
        self.assertEqual(len(r["synthetic_only"]["full_grid"]),105)
        self.assertIsNone(r["historical_audit"]["joined_two_host_ready_probabilities"])
        self.assertEqual(assay.pretty(),(ROOT/"validation/joint_clearing_exit/report.json").read_text())

    @unittest.skipUnless(SOURCE.is_file() and shutil.which("pdftotext"), "provide pinned HUD OIG Paterson PDF and Poppler")
    def test_raw_oig_billing_and_referral_finding(self):
        b = SOURCE.read_bytes()
        self.assertEqual((len(b),sha256(b).hexdigest()),(assay.PATERSON["bytes"],assay.PATERSON["sha256"]))
        s = subprocess.run(["pdftotext","-layout","-f","13","-l","13",str(SOURCE),"-"],
                           capture_output=True,text=True,check=True).stdout
        s = re.sub(r"\s+"," ",s)
        for phrase in ("$440,173 in receivables for port-in tenants as of March 31, 2012",
                       "collection was not made and they did not seek HUD assistance",
                       "as of June 30, 2013, disclosed that $90,666 was 90 days past due",
                       "no action had been taken to recover"):
            self.assertIn(phrase,s)
        cover = subprocess.run(["pdftotext","-f","1","-l","1",str(SOURCE),"-"],
                               capture_output=True,text=True,check=True).stdout
        self.assertIn("JANUARY 15, 2014",cover)
        self.assertIn("2014-NY-1001",cover)


if __name__ == "__main__":
    unittest.main()
