from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.nhs_feedback_delay import replay

ROOT = Path(__file__).resolve().parents[2]


class NhsFeedbackDelayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = replay.replay()
        cls.rows = {(r["mode"], r["scenario"], r["budget"]): r for r in cls.report["rows"]}

    def test_matched_nested_policies(self):
        self.assertEqual(self.report["sizes"], [27, 180])
        self.assertEqual(len(self.rows), 32)
        for (_, _, b), r in self.rows.items():
            s, d, i = (F(r[z]) for z in ("static", "delayed", "immediate"))
            self.assertEqual((d-s, i-d), (F(r["retained_gain"]), F(r["delay_loss"])))
            self.assertLessEqual(s, d)
            self.assertLessEqual(d, i)
            if b <= 2:
                self.assertEqual(s, d)

    def test_known_equal_and_worked_cases(self):
        for b in (1, 2, 4, 8):
            row = self.rows["iid", "known_equal", b]
            self.assertEqual(F(row["delayed"]), F(b, 3))
            self.assertEqual(row["delay_loss"], "0")
        a = self.rows["finite", "uncertain_1_2", 2]
        self.assertEqual((a["delayed"], a["delay_loss"]), ("5/6", "1109/9666"))
        b = self.rows["finite", "known_equal", 4]
        self.assertEqual((b["retained_gain"], b["delay_loss"]), ("59/2925", "34/2925"))

    def test_source_drift_fails(self):
        with tempfile.TemporaryDirectory() as work:
            drift = Path(work) / "report.json"
            drift.write_bytes(replay.PRIOR.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                replay.replay(drift)

    def test_cli_and_independent_receipt(self):
        self.assertEqual(self.report, json.loads(replay.REPORT.read_bytes()))
        for suffix, name in (("replay", "report.json"), ("independent", "INDEPENDENT.txt")):
            proc = subprocess.run([sys.executable, "-m", f"validation.nhs_feedback_delay.{suffix}"],
                                  cwd=ROOT, check=True, capture_output=True)
            self.assertEqual(proc.stdout, replay.REPORT.with_name(name).read_bytes())
