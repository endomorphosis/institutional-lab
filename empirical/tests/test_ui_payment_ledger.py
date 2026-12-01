"""Reconcile the frozen public observation and its separate synthetic witness."""
import csv
from fractions import Fraction
import io
import json
from pathlib import Path
import unittest

from empirical.ui_payment_ledger import freeze, replay


class UiPaymentLedgerTest(unittest.TestCase):
    def test_monthly_residuals_preserved_without_clipping(self):
        result = replay.build(replay.OBS.read_bytes())
        rows = result["ledger_residuals"]
        self.assertEqual(len(rows), 48)
        self.assertEqual(sum(r["closing_minus_bridge"] != 0 for r in rows), 17)
        self.assertEqual(sum(r["deposits_minus_components"] != 0 for r in rows), 24)
        self.assertEqual(sum(r["checks_minus_components"] != 0 for r in rows), 17)
        for r in rows:
            self.assertIn(r["closing_minus_bridge"], (-1, 0, 1))
            self.assertIn(r["deposits_minus_components"], (-1, 0, 1))
            self.assertIn(r["checks_minus_components"], (-1, 0, 1))
            self.assertLessEqual(abs(Fraction(r["exact_daily_average_minus_printed"])), 1)
            self.assertIn(r["opening_minus_previous_close"], (None, 0))
        self.assertEqual(sum(r["opening_minus_previous_close"] is None for r in rows), 2)

    def test_peak_and_signed_levels(self):
        r = replay.build(replay.OBS.read_bytes())
        self.assertEqual(r["two_state_peak_month"]["2020"], "2020-05-31")
        self.assertEqual(r["two_state_matched_month_checks_issued"]["2020-05-31"], 3682813779)
        for s, annual, peak, neg in (("OR", 6204944262, "2020-07-31", 12),
                                     ("WA", 12579698488, "2020-05-31", 3)):
            group = r["state_year"][s]["2020"]
            self.assertEqual(group["checks_issued"], annual)
            self.assertEqual(group["peak_month"], peak)
            self.assertEqual(group["months_with_negative_average_daily_balance"], neg)

    def test_period_witness_gives_all_integer_minima(self):
        for days in (3, 28, 29, 30, 31):
            for b in (0, 1, 9):
                for m in range(b + 1):
                    case = replay.fixed_summary_witness(b, m, days)
                    self.assertEqual(case["summary"], {
                        "opening": b, "deposits": 2*b, "issues": 2*b, "closing": b,
                        "sum_of_closes": days*b, "average_close": str(b)})
                    self.assertEqual(case["minimum"], m)
                    self.assertTrue(all(p >= 0 for p in case["issues"]))

    def test_witness_invalid_input(self):
        for args in ((2, -1, 30), (2, 3, 30), (2, 1, 2), (2, 1, 32), (2, 1.0, 30)):
            with self.assertRaises(ValueError):
                replay.fixed_summary_witness(*args)

    def test_source_projection_rejects_gaps_duplicates_and_noninteger(self):
        records = json.loads(replay.OBS.read_bytes())["rows"]

        def raw(rows):
            f = io.StringIO()
            writer = csv.DictWriter(f, fieldnames=["st", "rptdate", *freeze.FIELDS])
            writer.writeheader()
            for r in rows:
                writer.writerow({"st": r["state"], "rptdate": r["end"],
                                 **{k: r[k] for k in freeze.FIELDS}})
            return f.getvalue().encode()

        self.assertEqual(freeze.project(raw(records))["rows"], records)
        for rows, error in ((records[:1] + records, "duplicate"),
                            (records[1:], "missing"),
                            ([dict(records[0], c5="1.0"), *records[1:]], "whole-dollar")):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                freeze.project(raw(rows))

    def test_replay_bytes(self):
        report = Path(replay.__file__).with_name("report.json").read_text()
        self.assertEqual(replay.render(replay.build(replay.OBS.read_bytes())), report)
