from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from empirical.gervais_recall_joint import independent, replay

ROOT = Path(__file__).resolve().parents[2]


class GervaisRecallJointTest(unittest.TestCase):
    def test_exact_bounds_and_majority(self):
        r = replay.replay()
        self.assertEqual((r["returned_ballots"], r["strict_majority"]), (446, 224))
        self.assertEqual(r["yes"],
                         [272, 279, 271, 280])
        self.assertEqual([(b["lower"], b["upper"]) for b in r["bounds"]],
                         [(280, 446), (219, 446), (105, 367), (0, 271)])
        self.assertEqual([b["majority"] for b in r["bounds"]], ["guaranteed"] + ["possible"] * 3)

    def test_saved_report_and_cli_are_exact(self):
        r = json.loads(replay.REPORT.read_bytes())
        self.assertEqual(replay.replay(), r)
        got = subprocess.run([sys.executable, "-m", "empirical.gervais_recall_joint.replay"],
                             cwd=ROOT, check=True, capture_output=True)
        self.assertEqual(got.stdout, replay.REPORT.read_bytes())

    def test_independent_margin_replay_and_degree_feasibility(self):
        r = json.loads(replay.REPORT.read_bytes())
        independent.replay(r["returned_ballots"], [r[key] for key in ("yes", "no", "undervotes")], r)

    def test_outer_bounds_cover_all_two_ballot_yes_tables(self):
        rows = list(product((0, 1), repeat=4))
        for a, b in product(rows, repeat=2):
            margins = [x + y for x, y in zip(a, b, strict=True)]
            for k in range(1, 5):
                d = int(sum(a) >= k) + int(sum(b) >= k)
                lo, hi = replay.outer_bounds(2, margins, k)
                self.assertLessEqual(lo, d)
                self.assertLessEqual(d, hi)

    def test_bad_margin_and_source_drift_fail(self):
        for yes in ([True, 1, 1, 1], [1, 1, 1, 2], [1, 1, 1]):
            with self.assertRaises(ValueError):
                replay.summarize(2, yes, [1] * 4, [0] * 4)
        with tempfile.TemporaryDirectory() as tmp:
            drift = Path(tmp) / "sources.json"
            drift.write_bytes(replay.SOURCE.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                replay.replay(drift)

    def test_actual_raw_pdf_when_present(self):
        files = (ROOT.parent / "gervais-official.pdf", ROOT.parent / "source" / "gervais-june.pdf")
        raw = next((p for p in files if p.is_file()), None)
        if raw is None or shutil.which("pdftotext") is None:
            self.skipTest("optional pinned official Gervais PDF or pdftotext unavailable")
        n, columns = independent.source(raw)
        independent.replay(n, columns, replay.replay())
