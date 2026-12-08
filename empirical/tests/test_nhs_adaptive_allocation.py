from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from validation.nhs_adaptive_allocation import replay

ROOT = Path(__file__).resolve().parents[2]


class NhsAdaptiveAllocationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = replay.replay()
        cls.rows = {(r["mode"], r["scenario"], r["budget"]): r for r in cls.report["rows"]}

    def test_sizes_and_matched_static_subsets(self):
        self.assertEqual(self.report["sizes"], [27, 180])
        self.assertEqual(self.report["observed_acceptances"], 70)
        self.assertEqual(len(self.rows), 32)
        for r in self.rows.values():
            self.assertEqual(F(r["adaptive"]) - F(r["static"]), F(r["gain"]))
            self.assertGreaterEqual(F(r["gain"]), 0)
            if r["budget"] == 1:
                self.assertEqual(r["gain"], "0")
                self.assertIsNone(r["after_success"])
                self.assertIsNone(r["after_failure"])

    def test_known_equal_rate_control_separates_depletion(self):
        for budget in replay.BUDGETS:
            self.assertEqual(self.rows["iid", "known_equal", budget]["gain"], "0")
        finite = self.rows["finite", "known_equal", 2]
        self.assertEqual(finite["adaptive"], "79/117")
        self.assertEqual(finite["gain"], "1/117")
        self.assertEqual((finite["first"], finite["after_success"], finite["after_failure"]), (0, 1, 0))

    def test_matched_example_and_horizon_switch(self):
        for mode, gain in (("iid", "25/216"), ("finite", "1109/9666")):
            r = self.rows[mode, "uncertain_1_2", 2]
            self.assertEqual(r["gain"], gain)
            self.assertEqual((r["first"], r["after_success"], r["after_failure"]), (1, 1, 0))
            r = self.rows[mode, "uncertain_1_2", 8]
            self.assertEqual((r["first"], r["after_success"], r["after_failure"]), (0, 0, 1))

    def test_scope_and_source_drift_fail(self):
        with self.assertRaises(ValueError):
            replay.solve((27, 180), ((F(1), (9, 60)),), "finite", 28)
        with tempfile.TemporaryDirectory() as work:
            drift = Path(work) / "report.json"
            drift.write_bytes(replay.PRIOR.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                replay.replay(drift)

    def test_exact_cli_replay(self):
        self.assertEqual(self.report, json.loads(replay.REPORT.read_bytes()))
        got = subprocess.run([sys.executable, "-m", "validation.nhs_adaptive_allocation.replay"],
                             cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(got.stdout, replay.REPORT.read_bytes())

    def test_pinned_pdf_and_independent_replay(self):
        raw = ROOT.parent / "source" / "notts-pidmas-2024.pdf"
        if not raw.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("optional pinned Nottinghamshire raw PDF or pdftotext unavailable")
        got = subprocess.run([sys.executable, "-m", "validation.nhs_adaptive_allocation.independent",
                              str(raw)], cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(got.stdout, replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())
