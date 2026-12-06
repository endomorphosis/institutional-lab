from datetime import date, datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.oregon_small_claims_clock import benchmark as b


class OregonSmallClaimsClockTests(unittest.TestCase):
    def test_exact_frozen_report_and_pins(self):
        self.assertEqual((b.HERE/"report.json").read_text(), b.encode(b.report()))
        self.assertEqual(json.loads((b.HERE/"sources.json").read_bytes()), b.SOURCES)
        self.assertEqual(len(b.report()["complete_rows"]), 18)

    def test_cutoff_day_and_service_day(self):
        for filing, days, deadline in zip(b.FILINGS, (14, 30, 30),
                                          ("2026-01-20", "2026-02-05", "2026-02-05")):
            row = b.evaluate(filing, b.SERVICE, b.SERVICE)
            self.assertEqual(row["elapsed_days"], 0)
            self.assertEqual(row["candidates"], [
                {"duration_days": days, "deadline": deadline, "status": b.WITHIN}])

    def test_day_inclusive_and_shortcut_errors(self):
        rows = b.report()["complete_rows"]
        for row in rows:
            expected = b.WITHIN if row["elapsed_days"] <= row["candidates"][0]["duration_days"] else b.PAST
            self.assertEqual(row["status"], expected)
        self.assertEqual(b.report()["shortcut_status_mismatches"], {
            "always_14": 6, "always_30": 3, "service_date_version": 3, "filing_as_clock_start": 3})

    def test_missing_filing_retains_both_even_when_agreeing(self):
        rows = b.report()["unknown_filing"]
        for row in rows:
            self.assertEqual([x["duration_days"] for x in row["candidates"]], [14, 30])
            self.assertEqual(row["missing"], ["filing"])
            self.assertIsNone(row["status"])
        self.assertEqual([x["status"] for x in rows[0]["candidates"]], [b.WITHIN, b.WITHIN])
        self.assertEqual([x["status"] for x in rows[3]["candidates"]], [b.PAST, b.WITHIN])
        self.assertEqual([x["status"] for x in rows[-1]["candidates"]], [b.PAST, b.PAST])

        earlier_service = b.evaluate(None, date(2025,12,31), date(2026,1,20))
        self.assertEqual([x["duration_days"] for x in earlier_service["candidates"]], [14])
        self.assertIsNone(earlier_service["status"])

    def test_missing_service_does_not_start_clock(self):
        row = b.report()["unknown_service"]
        for k in ("elapsed_days", "clock_start", "status"):
            self.assertIsNone(row[k])
        self.assertEqual(row["candidates"], [
            {"duration_days": 30, "deadline": None, "status": None}])
        both_missing = b.evaluate(None, None, date(2026,1,26))
        self.assertEqual([x["deadline"] for x in both_missing["candidates"]], [None, None])

    def test_invalid_chronology_is_unscored(self):
        rows = b.report()["invalid_chronology"]
        self.assertEqual([x["invalid_chronology"] for x in rows],
                         ["service_before_filing", "check_before_service"])
        for row in rows:
            self.assertEqual(row["candidates"], [])
            self.assertIsNone(row["status"])
            self.assertIsNone(row["elapsed_days"])
        with self.assertRaises(ValueError):
            b.evaluate(None, None, datetime(2026, 1, 26))

    def test_supplied_raw_source_errors_fail_closed(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaises(FileNotFoundError):
                b.verify_sources(root)
            (root/b.SOURCES["session_law"]["name"]).write_bytes(b"not the pinned statute")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                b.verify_sources(root)
