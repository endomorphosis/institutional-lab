"""Replay the pinned rows and check cap feasibility with an independent grid."""
from itertools import product
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.newport_admission_numbers import replay as r


class NewportAdmissionNumbersTest(unittest.TestCase):
    def test_report_keeps_school_slack_separate_from_pooled_slack(self):
        output = r.report()
        self.assertEqual(r.pretty(output), (r.HERE / "report.json").read_text())
        expected = {
            "2025-03-03": (1699, 118, 222, 222, 0),
            "2025-06-16": (1735, 183, 191, 186, 5),
            "2025-07-10": (1738, 176, 186, 183, 3),
            "2025-09-04": (1758, 203, 170, 163, 7),
        }
        self.assertEqual(output["snapshots"].keys(), expected.keys())
        for cutoff, (alloc, refusals, remaining, pooled, excess) in expected.items():
            obs = output["snapshots"][cutoff]
            totals = obs["summed_school_rows"]
            self.assertEqual(len(obs["schools"]), 8)
            self.assertEqual(totals["published_places"], 1921)
            self.assertEqual(totals["allocations"], alloc)
            self.assertEqual(totals["refusals"], refusals)
            self.assertEqual(totals["reported_places_remaining"], remaining)
            self.assertEqual(obs["pooled_net_room_if_all_places_interchangeable"], pooled)
            self.assertEqual(totals["excess_allocations_above_published"], excess)
            self.assertEqual(obs["hard_cap_at_each_published_number_can_fit_recorded_allocations"], excess == 0)
            self.assertEqual(
                obs["minimum_total_cap_if_retaining_all_row_allocations_and_not_cutting_targets"],
                1921 + excess,
            )
        sep = output["snapshots"]["2025-09-04"]["schools"]
        self.assertEqual(
            {k: v["excess_allocations_above_published"] for k, v in sep.items()
             if v["excess_allocations_above_published"]},
            {"Newport High School": 3, "St. Julian's School": 2, "The John Frost School": 2},
        )

    def test_exhaustive_two_destination_minimum_integer_caps(self):
        possible_caps = list(product(range(5), repeat=2))
        for p, q, a, b in product(range(5), repeat=4):
            x, u = r.capacity_parts(p, a)
            y, v = r.capacity_parts(q, b)
            oracle = min(c + d for c, d in possible_caps if c >= p and c >= a and d >= q and d >= b)
            self.assertEqual(p + q + u + v, oracle)
            self.assertEqual(p + q + u + v, a + b + x + y)

    def test_bad_counts_dates_and_pdfs_fail_closed(self):
        for target, a in [(1, -1), (-1, 2), (1, True), (1.0, 1)]:
            with self.assertRaises(ValueError):
                r.capacity_parts(target, a)
        cutoff, source, rows = json.loads((r.HERE / "source_rows.json").read_text())[0]
        rows[0][-1] = 1
        with self.assertRaisesRegex(ValueError, "do not reconcile"):
            r.summarize(rows)
        with self.assertRaisesRegex(ValueError, "cutoff"):
            r.parse_pdf_text("as at 25/02/2025", cutoff)
        with self.assertRaisesRegex(ValueError, "seven-column"):
            r.parse_pdf_text("as at 03/03/2025\nBassaleg School 1 2 3 4 5 6", cutoff)
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / source["filename"]
            fake.write_bytes(b"%PDF-1\n")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                r.verify_pdf(fake, cutoff, source)

    def test_verify_exact_pdfs_when_available(self):
        source_dir = r.HERE.parents[2] / "source"
        manifest = json.loads((r.HERE / "source_rows.json").read_text())
        present = [(source_dir / s["filename"]).is_file() for _, s, _ in manifest]
        if not any(present) or shutil.which("pdftotext") is None:
            self.skipTest("provide the four pinned Newport PDFs in ../source and install pdftotext")
        self.assertTrue(all(present), "partially supplied Newport PDF set")
        self.assertEqual(r.report(source_dir), r.report())
