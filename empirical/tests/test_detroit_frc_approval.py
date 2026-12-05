"""Replay documented approvals without equating them with execution."""
from datetime import date, timedelta
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.detroit_frc_approval import replay as r


class DetroitFrcApprovalTest(unittest.TestCase):
    def test_retained_report_and_held_row(self):
        q = r.report()
        self.assertEqual(r.pretty(q), (r.HERE / "report.json").read_text())
        self.assertEqual((q["docket_rows"], q["displayed_total_cents"]), (12, 1348987281))
        h = q["excluded_then_approved"]
        self.assertEqual((h["contract_id"], h["displayed_cents"]), ("6001392", 520510092))
        self.assertEqual(h["elapsed_days_between_frc_meetings"], 4)
        self.assertEqual(Fraction(h["fraction_of_displayed_docket_amount"]), Fraction(520510092, 1348987281))
        self.assertEqual(h["later_vote_date_and_exhibit_metadata"]["cfo_date_in_exhibit"], "2018-04-30")
        self.assertEqual(q["votes_by_effective_date"]["2018-04-16"], {
            "approved_rows": 11, "approved_displayed_cents": 828477189,
            "not_yet_approved_in_reconstruction_rows": 1,
            "not_yet_approved_in_reconstruction_displayed_cents": 520510092,
        })
        self.assertEqual(q["votes_by_effective_date"]["2018-04-20"]["approved_rows"], 12)

    def test_small_docket_partition_against_independent_vote_scan(self):
        first = date(2018, 4, 16)
        ids = ["A", "B", "C"]
        for scheduled in product((None, first, first + timedelta(days=2)), repeat=3):
            rows = [dict(contract_id=k, displayed_cents=n) for k, n in zip(ids, (3, 5, 0))]
            for lag in range(-1, 4):
                cutoff = first + timedelta(days=lag)
                got = r.summarize(rows, dict(zip(ids, scheduled)), cutoff)
                active = {i for i, t in enumerate(scheduled) if t in
                          [first + timedelta(days=d) for d in range(lag + 1)]}
                self.assertEqual(got["approved_rows"], len(active))
                self.assertEqual(got["approved_displayed_cents"], sum((3, 5, 0)[i] for i in active))
                self.assertEqual(got["approved_displayed_cents"] +
                                 got["not_yet_approved_in_reconstruction_displayed_cents"], 8)
                self.assertEqual(got["approved_rows"] + got["not_yet_approved_in_reconstruction_rows"], 3)

    def test_reject_duplicates_incomplete_mapping_and_bad_pdf(self):
        row = {"contract_id": "A", "displayed_cents": 1}
        for rows, votes in [([row, row], {"A": None}), ([row], {}), ([dict(row, displayed_cents=True)], {"A": None})]:
            with self.assertRaises(ValueError):
                r.summarize(rows, votes, date(2018, 4, 16))
        spec = json.loads((r.HERE / "source.json").read_text())
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / next(iter(spec["sources"]))
            first.write_bytes(b"%PDF-1\n")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                r.report(Path(folder))

    def test_verify_all_pinned_sources_when_available(self):
        folder = r.HERE.parents[2] / "source"
        sources = json.loads((r.HERE / "source.json").read_text())["sources"]
        present = [(folder / filename).is_file() for filename in sources]
        if not any(present) or shutil.which("pdftotext") is None:
            self.skipTest("provide all five pinned FRC PDFs in ../source and install pdftotext")
        self.assertTrue(all(present), "partially supplied FRC docket")
        self.assertEqual(r.report(folder), r.report())
