"""Regression cases for observational equivalence, not an empirical fit."""
import json
from pathlib import Path
import tempfile
import unittest

from validation.priority_audit import report

ROOT = Path(__file__).resolve().parents[2]


class PriorityAuditTest(unittest.TestCase):
    def test_exact_published_report(self):
        actual = report.build()
        expected = json.loads((ROOT / "validation/priority_audit/report.json").read_text())
        self.assertEqual(actual, expected)

    def test_rationality_does_not_identify_sign(self):
        loose = report.cell(0,0,"unrestricted")
        strict = report.cell(0,0,"strict")
        self.assertEqual(loose["gain_range"], ["-4","3"])
        self.assertEqual(strict["gain_range"], ["-4","1/4"])
        self.assertEqual(strict["signs"], ["negative","zero","positive"])
        self.assertEqual(strict, report.cell(0,0,"weak"))

    def test_selected_gain_and_equal_prior_are_distinct(self):
        self.assertEqual(report.build()["observed"]["selected_gain"], "3/8")
        self.assertEqual(str(report.forced_net(12)), "-1")
        self.assertEqual(str(report.forced_net(17)), "1/4")

    def test_minimum_decisive_audits_and_final_ambiguity(self):
        modes = report.build()["modes"]
        for mode, value in modes.items():
            self.assertEqual(value["minimum_some"], dict(negative=13,zero=28,positive=17))
            self.assertEqual(value["worst_case_audits"],28)
            self.assertEqual(report.cell(16,11,mode)["signs"], ["zero","positive"])
            self.assertEqual(report.cell(16,12,mode)["signs"], ["zero"])

    def test_impossible_audits_and_source_are_rejected(self):
        self.assertIsNone(report.cell(18,0,"strict")["m_range"])
        for args in ((-1,0,"strict"), (0,29,"strict"), (0,0,"other")):
            with self.assertRaises(ValueError):
                report.cell(*args)
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder)/"source.json"
            bad.write_text("{}")
            with self.assertRaises(ValueError):
                report.pinned_fixture(bad)
