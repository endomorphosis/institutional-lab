from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from empirical.gervais_recall_alignment import replay

ROOT = Path(__file__).resolve().parents[2]


class GervaisRecallAlignmentTest(unittest.TestCase):
    def test_exact_contrasts(self):
        r = replay.replay()
        self.assertEqual((r["returned_ballots"], r["threshold"]), (446, 2))
        expected = {"lower": "-127/136", "upper": "1"}
        self.assertEqual(r["contrasts"], {"non_yes": expected, "explicit_no": expected})
        self.assertEqual(Fraction(expected["lower"]), Fraction(18, 272) - 1)

    def test_joint_endpoints_preserve_distinct_mayor_undervotes(self):
        r = replay.replay()
        for side, expected in (("lower", (18, 174, 169)), ("upper", (272, 0, 0))):
            table = r["witnesses"][side]
            self.assertEqual(sum(v for row, v in table.items() if row[0] == "U"), 5)
            self.assertEqual(tuple(replay.component_hits(table).values()), expected)
            self.assertEqual(sum(table.values()), 446)

    def test_boundary_from_total_council_yes(self):
        r = replay.replay()
        total = sum(r["yes"][1:])
        self.assertGreater(total, 272 + 2 * 17 + 3 * 174)
        self.assertEqual(total, 272 + 2 * 18 + 3 * 174)

    def test_mismatch_refused(self):
        with self.assertRaises(ValueError):
            replay.make_witness([2, 0, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0], True)

    def test_pinned_cli_is_exact(self):
        self.assertEqual(replay.replay(), json.loads(replay.REPORT.read_bytes()))
        got = subprocess.run([sys.executable, "-m", "empirical.gervais_recall_alignment.replay"],
                             cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(got.stdout, replay.REPORT.read_bytes())

    def test_actual_pdf_and_literal_replay(self):
        raw = next((p for p in (ROOT.parent / "gervais-official.pdf",
                               ROOT.parent / "source" / "gervais-june.pdf") if p.is_file()), None)
        if raw is None or shutil.which("pdftotext") is None:
            self.skipTest("optional pinned official Gervais PDF or pdftotext unavailable")
        result = subprocess.run([sys.executable, "-m", "empirical.gervais_recall_alignment.independent",
                                 str(raw)], cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(result.stdout, replay.REPORT.with_name("INDEPENDENT.txt").read_bytes())
