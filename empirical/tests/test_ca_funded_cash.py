import copy
import json
import subprocess
import sys
import unittest

from empirical.ca_funded_cash.extract import cells
from empirical.ca_funded_cash.replay import HERE, reconcile, report


class FundedCashTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((HERE / "observations.json").read_text())

    def test_report_and_cli_reproducibility(self):
        expected = (HERE / "report.json").read_bytes()
        self.assertEqual(report(self.raw), json.loads(expected))
        self.assertEqual(
            subprocess.check_output([sys.executable, "-m", "empirical.ca_funded_cash.replay"]),
            expected,
        )

    def test_complete_fiscal_year_and_partial_window(self):
        years = report(self.raw)["fiscal_windows"]
        self.assertEqual(len(reconcile(self.raw)), 16)
        self.assertEqual(years["2025-26"]["months_ending_with_positive_temporary_debt"], [])
        a = years["2026-27_partial"]
        self.assertEqual(a["max_endpoint_gap_all_observed_months"], 4_233_671)
        self.assertEqual(a["max_endpoint_gap_completed_quarter_ends_only"], 326_448)
        self.assertEqual(a["max_endpoint_gap_months_through_same_quarter_end"], 326_448)

    def test_stocks_are_separate_from_flows_and_other_funds(self):
        *_, sep, oct_ = reconcile(self.raw)
        self.assertEqual((sep["end_cash"], sep["end_debt"]), (0, 326_448))
        self.assertEqual((oct_["end_cash"], oct_["combined_end_cash"]), (0, 125_955))
        self.assertEqual(oct_["month_start_debt"] + oct_["net_loans"], oct_["end_debt"])
        self.assertEqual(oct_["unused_borrowable"], 101_502_751)

    def test_july_revision_needed_for_august_continuity(self):
        a = report(self.raw)["july_2026_revision_change_revised_minus_original"]
        self.assertEqual(a["end_cash"], -5_349_909)
        self.raw["2026-07-revised"] = copy.deepcopy(self.raw["2026-07"])
        with self.assertRaisesRegex(ValueError, "2026-08: monthly"):
            reconcile(self.raw)

    def test_cash_and_timing_disagreements_reject(self):
        self.raw["2026-10"]["end_cash"] = 1
        with self.assertRaisesRegex(ValueError, "FY-to-date"):
            reconcile(self.raw)
        self.raw["2026-10"]["end_cash"] = 0
        self.raw["2026-10"]["net_loans"] = 4_233_671
        with self.assertRaisesRegex(ValueError, "monthly net_loans"):
            reconcile(self.raw)

    def test_fiscal_transition_cannot_change_opening_with_balanced_release(self):
        r = self.raw["2026-07-revised"]
        r["fiscal_start_cash"] += 1
        r["end_cash"] += 1
        with self.assertRaisesRegex(ValueError, "fiscal carry"):
            reconcile(self.raw)

    def test_pdf_row_signed_dash_and_actual_columns(self):
        self.assertEqual(cells("Net Loans  $ (25)  $ 101  $ 15  $ 14  1  7.1  $ -", "Net Loans", (7,)),
                         (-25, 15))
        self.assertEqual(cells("Cash  $ -  $ 101   (101)   -   25", "Cash", (5,)), (0, None))
        with self.assertRaisesRegex(ValueError, "Unexpected column count"):
            cells("Cash   1   2", "Cash", (5,))
