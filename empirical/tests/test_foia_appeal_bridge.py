from datetime import date
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.foia_appeal_bridge.replay import Appeal, compare, read_appeals, replay


HEADER = ("Component/Office,Request Number,Is This A Consultation? (Y/N),"
          "Date Initially Received,Date Completed,Appeal Date Received,"
          "Appeal Date Closed,Appeal Disposition\n")


class FoiaAppealBridgeTest(unittest.TestCase):
    def test_closure_without_disposition_and_pending_are_distinct(self):
        text = "title\ngrouping\n" + HEADER + (
            "OIP,a,N,,,1/2/2024,9/30/2024,\nOIP,b,N,,,5/2/2024,,\n"
            "OIP,c,N,,,5/2/2024,5/3/2024,Affirmed on Appeal\n")
        n, a = read_appeals(StringIO(text), 2024)
        self.assertEqual(n, 3)
        self.assertEqual(a[("OIP", "a")].outcome, "closed_without_disposition")
        self.assertEqual(a[("OIP", "b")].outcome, "pending")
        self.assertEqual(a[("OIP", "c")].outcome, "affirmed")

    def test_exact_key_match_does_not_assume_equal_stocks_have_same_members(self):
        start, end = date(2024, 9, 1), date(2024, 10, 1)
        prior = {("OIP", k): Appeal(start, None, "pending") for k in ("same", "old-only")}
        latest = {("OIP", "same"): Appeal(start, end, "affirmed"),
                  ("OIP", "new-only"): Appeal(start, end, "full_reversal_or_remand")}
        result = compare(prior, latest, {})
        self.assertEqual(result["matched"], 1)
        self.assertEqual(result["prior_pending_reversal_or_remand_count_bounds"], [0, 1])
        with self.assertRaisesRegex(ValueError, "changed receipt date"):
            compare(prior, {("OIP", "same"): Appeal(date(2024, 9, 2), end, "affirmed")}, {})
        with self.assertRaisesRegex(ValueError, "outside"):
            compare(prior, {}, {("OIP", "same"): Appeal(end, end, "affirmed")})

    def test_bad_dates_repeat_and_unknown_outcomes_fail_closed(self):
        row = "OIP,a,N,,,1/2/2025,2/1/2025,Affirmed on Appeal\n"
        for bad in (row*2, row.replace("2/1/2025", "1/1/2025"),
                    row.replace("Affirmed on Appeal", "unrecognized"),
                    row.replace("2/1/2025", "10/1/2025")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                read_appeals(StringIO(HEADER + bad), 2025)

    def test_pin_and_retained_results(self):
        with TemporaryDirectory() as root:
            path = Path(root)
            (path/"24.csv").write_bytes(b"fake")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                replay(path)
        path = Path(__file__).resolve().parents[1] / "foia_appeal_bridge/report.json"
        data = json.loads(path.read_text())
        self.assertEqual(data["fiscal_boundary_linkage"]["prior_pending_reversal_or_remand_count_bounds"], [131, 132])
        self.assertEqual(data["years"]["2024"]["dispositions"]["closed_without_disposition"], 2)
        fy25 = data["years"]["2025"]
        self.assertEqual(fy25["stock_open_receipts_closures_stock_close"], [470, 2484, 2586, 368])
        self.assertEqual(fy25["new_receipts_outcomes"]["pending"], 368)
