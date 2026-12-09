import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from empirical.fdic_dividend_deadline import replay
from institutional_lab.fdic_dividend_deadline import Funding, Receipt, funding_at


class DividendDeadlineTests(unittest.TestCase):
    def setUp(self):
        self.rows = replay.read_postings(replay.HERE / "centennial.csv")

    def test_exact_frozen_projection_and_boundaries(self):
        self.assertEqual([r.day for r in self.rows],
                         [158, 382, 943, 1301, 1756, 2091, 2505, 3352, 5165])
        self.assertEqual(self.rows[0].source_priority_label, "DEPOSITORS")
        self.assertEqual(self.rows[-1].dividend_type, "FINAL")
        for day in (0, 30, 157):
            self.assertIsNone(replay.published_as_of(self.rows, day))
        for previous, row in itertools.pairwise(self.rows):
            self.assertEqual(replay.published_as_of(self.rows, row.day - 1), previous)
            self.assertEqual(replay.published_as_of(self.rows, row.day), row)
        observed = replay.report()["observed_fdic_display"]
        self.assertEqual(observed["first_reported_total_at_least_half_day"], 943)

    def test_do_not_silently_repair_reported_rate(self):
        entries = replay.report()["observed_fdic_display"]["postings"]
        self.assertEqual([r["displayed_total_minus_running_sum"] for r in entries],
                         [0] * 7 + [2, 2])
        self.assertEqual(entries[-1]["total_paid_as_displayed"], 78497)
        self.assertEqual(entries[-1]["running_sum_of_displayed_paid"], 78495)

    def test_capture_validation(self):
        raw = (replay.HERE / "centennial.csv").read_text()
        lines = raw.splitlines(keepends=True)
        for bad in (
            raw.replace("10030", "10057", 1),
            raw.replace("32.936", "32.9364", 1),
            raw.replace("2009-06-30", "2008-06-30"),
            raw.replace("DEPOSITORS", "GENERAL TRADE CREDITOR"),
            "".join(lines[:1] + [lines[2], lines[1]] + lines[3:]),
            "".join(lines[:-1]),
            raw.replace("2012-08-16", "2012-08-16,extra"),
            raw.replace("10030,2009-01-23,FINAL", "10030,2009-01-23,TRADITIONAL"),
        ):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "bad.csv"
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    replay.read_postings(path)

    def test_cutoff_day_only_one_cent_needed_for_tie(self):
        receipts = (Receipt(366, 44), Receipt(365, 4), Receipt(365, 5))
        self.assertEqual(funding_at(1, 10, 365, receipts), Funding(9, 10, 0))
        self.assertTrue(funding_at(1, 10, 365, receipts).funded)
        self.assertFalse(funding_at(1, 11, 365, receipts).funded)
        self.assertEqual(funding_at(1, 10, 364, receipts).gap_cents, 9)
        self.assertEqual(funding_at(1, 10, 366, receipts).receipts_cents, 53)

    def test_reject_negative_and_noninteger_cents_and_days(self):
        for bad in (-1, 0.5, True):
            with self.subTest(bad=bad):
                for args in ((bad, 0), (0, bad)):
                    with self.assertRaises(ValueError):
                        Receipt(*args)
                for args in ((bad, 0, 0), (0, bad, 0), (0, 0, bad)):
                    with self.assertRaises(ValueError):
                        funding_at(*args, [])

    def test_matched_lags_identical_terminal_cash_not_deadline_cash(self):
        simulation = replay.report()["synthetic_deadline_funding"]
        early, exact, late = simulation["cases"]
        self.assertEqual([r["first_clear_day"] for r in (early, exact, late)], [158, 365, 366])
        self.assertEqual(early["at_cutoff"], exact["at_cutoff"])
        self.assertEqual(early["at_cutoff"]["cash_cents"], 52936)
        self.assertTrue(early["at_cutoff"]["funded"])
        self.assertEqual(late["at_cutoff"]["cash_cents"], 20000)
        self.assertEqual(late["at_cutoff"]["gap_cents"], 30000)
        self.assertFalse(late["at_cutoff"]["funded"])
        self.assertEqual({r["terminal_gross_cash_cents"] for r in (early, exact, late)}, {98495})
        self.assertEqual({r["terminal_receipts_cents"] for r in (early, exact, late)}, {78495})

    def test_replay_report_bytes(self):
        expected = (replay.HERE / "report.json").read_text()
        self.assertEqual(json.dumps(replay.report(), indent=2, sort_keys=True) + "\n", expected)

    @unittest.skipUnless(os.environ.get("FDIC_DIVIDEND_SOURCE_DIR"), "optional raw FDIC PDFs")
    def test_optional_announcement_pdf_hash_and_scope(self):
        extract = shutil.which("pdftotext")
        self.assertIsNotNone(extract, "declared source verification requires pdftotext")
        pins = json.loads((replay.HERE / "sources.json").read_text())
        folder = Path(os.environ["FDIC_DIVIDEND_SOURCE_DIR"])
        snippets = {
            "centennial_announcement": (
                "assume the insured deposits of 1st centennial",
                "brokered deposits that are not part",
                "pay the brokers for the amount",
            ),
            "america_west_announcement": ("assume all of the deposits of america west",),
        }
        for key, phrases in snippets.items():
            ref = pins[key]
            pdf = folder / ref["local_name"]
            raw = pdf.read_bytes()
            self.assertEqual(len(raw), ref["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), ref["sha256"])
            text = subprocess.check_output([extract, "-f", "1", "-l", "1", "-layout", pdf, "-"],
                                           text=True).lower()
            text = " ".join(text.split())
            for phrase in phrases:
                self.assertIn(phrase, text)
