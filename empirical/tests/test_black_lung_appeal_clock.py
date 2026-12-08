from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.black_lung_appeal_clock import replay

ROOT = Path(__file__).resolve().parents[2]


class BlackLungAppealClockTest(unittest.TestCase):
    def test_middle_ranks_use_midpoint_for_even_counts(self):
        self.assertEqual(replay.weighted_median([(0,2),(3,2)]), F(3,2))
        self.assertEqual(replay.weighted_median([(8,1),(3,2)]), 3)
        with self.assertRaises(ValueError):
            replay.weighted_median([(1,-1),(2,2)])

    def test_sharp_report_pairwise(self):
        report = replay.replay()
        self.assertEqual(report, json.loads(replay.REPORT.read_bytes()))
        pairs = report["pairs"]
        self.assertEqual([x["cumulative_difference_tenths"] for x in pairs], [27,15,18])
        self.assertEqual([x["matched_median_bounds_tenths"] for x in pairs], [[0,34],[0,49],[0,67]])
        for row in pairs:
            self.assertLess(2*row["later_claims"],row["earlier_claims"])
            self.assertEqual(row["fraction_above_difference_bounds"],[0,1])

    def test_incompatible_inputs_fail(self):
        a = dict(name="earlier", claims=10, median_tenths=7)
        for n,b in ((5,34),(6,34),(4,7),(4,6),(0,34)):
            with self.assertRaises(ValueError):
                replay.pair(a,dict(name="later",claims=n,median_tenths=b))
        with tempfile.TemporaryDirectory() as work:
            bad = Path(work)/"drift.html"
            bad.write_text("not the pinned report")
            with self.assertRaisesRegex(ValueError,"html_sha256 mismatch"):
                replay.replay(html=bad,figure=bad)
            with self.assertRaisesRegex(ValueError,"both official raw inputs"):
                replay.replay(html=bad)

    def test_independent_receipt(self):
        got = subprocess.run([sys.executable,"-m","empirical.black_lung_appeal_clock.independent"],
                             cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())

    def test_raw_official_hashes_when_supplied(self):
        h,p = (ROOT.parent/n for n in ("gao-26-107612.html","gao-figure9.png"))
        if not h.is_file() or not p.is_file():
            self.skipTest("optional pinned GAO HTML and Figure 9 not installed")
        self.assertEqual(replay.replay(html=h,figure=p),replay.replay())
        got = subprocess.run([sys.executable,"-m","empirical.black_lung_appeal_clock.independent",
                              "--html",str(h),"--figure",str(p)],cwd=ROOT,check=True,capture_output=True)
        self.assertEqual(got.stdout,replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())
