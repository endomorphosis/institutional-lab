from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.black_lung_appeal_disposition import replay

ROOT = Path(__file__).resolve().parents[2]


class BlackLungAppealDispositionTest(unittest.TestCase):
    def test_exact_rates_reverse_order(self):
        r=replay.replay()
        a,d=r["rows"]["approved"],r["rows"]["denied"]
        self.assertLess(F(a["opposite_given_appeal"]),F(d["opposite_given_appeal"]))
        self.assertGreater(F(a["opposite_given_initial"]),F(d["opposite_given_initial"]))
        self.assertEqual(r["totals"],dict(all=52294,binary_initial=29504,appealed=3606))
        self.assertEqual(r["pooled_binary_flip_rates"],
                         dict(all="695/52294",binary_initial="695/29504",appealed="695/3606"))

    def test_gross_net_bridge_and_archived_report(self):
        r=replay.replay()
        self.assertEqual(r,json.loads(replay.REPORT.read_bytes()))
        self.assertEqual(r["gross_binary_flip"],695)
        self.assertEqual(r["carry_forward_final_approvals"],5442)
        self.assertEqual(r["signed_binary_approval_change"]-r["nonbinary_loss_of_approval"],-191)
        self.assertEqual(r["carry_forward_net_approval_change"],-191)

    def test_literal_discrepancy_and_conditional_repair(self):
        r=replay.replay()
        self.assertEqual(r["discrepancy"],dict(denied_terminal_sum=1388,denied_header=1368,excess=20))
        x=r["rounding_sensitivity"]
        self.assertEqual(x["single_cell_repairs"],[dict(status="other",count=107)])
        self.assertEqual(x["compatible_tables"],1638)
        self.assertEqual(x["denied_to_approved_bounds"],[295,307])
        self.assertEqual(x["gross_binary_flip_bounds"],[685,697])
        self.assertEqual(x["signed_binary_approval_change_bounds"],[-95,-83])
        self.assertTrue(x["paired_ranking_robust"])

    def test_bad_paths_and_raw_drift_fail(self):
        data=json.loads(replay.DATA.read_bytes())
        for field in ("other","withdrawn"):
            bad=deepcopy(data)
            bad["paths"]["approved"]["final"][field]+=1
            with self.assertRaisesRegex(ValueError,"nonclosing"):
                replay.analyze(bad)
        with tempfile.TemporaryDirectory() as work:
            bad=Path(work)/"drift.html"
            bad.write_text("not the pinned report")
            with self.assertRaisesRegex(ValueError,"html_sha256 mismatch"):
                replay.replay(html=bad,figure=bad)
            with self.assertRaisesRegex(ValueError,"both official sources"):
                replay.replay(html=bad)

    def test_independent_receipt(self):
        got=subprocess.run([sys.executable,"-m","empirical.black_lung_appeal_disposition.independent"],
                           cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())

    def test_raw_official_hashes_when_supplied(self):
        h,p=(ROOT.parent/n for n in ("gao-26-107612.html","gao-figure8.png"))
        if not h.is_file() or not p.is_file():
            self.skipTest("optional pinned GAO HTML and Figure 8 not installed")
        self.assertEqual(replay.replay(html=h,figure=p),replay.replay())
        got=subprocess.run([sys.executable,"-m","empirical.black_lung_appeal_disposition.independent",
                            "--html",str(h),"--figure",str(p)],cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())
