"""Historical primary-source pin and literal integer-allocation checks."""

from fractions import Fraction
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from empirical.voucher_portability import billing_workload as w

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get("PORTIN_FEE_STUDY_PDF", ROOT.parent / "source" / w.HUD["filename"]))
BASE = w.Window(310, 1, 2, True, True)


class PortInBillingWorkloadTest(unittest.TestCase):
    def test_published_mean_median_are_mixed_summary(self):
        section = w.source_summary()
        full = section["exhibit_4_8"]
        group = section["ongoing_heavy_subset"]
        self.assertEqual((full["agency_count"], full["rms_weeks"], full["minutes"]["median"],
                          full["minutes"]["mean"]), (50, 8, 100, 155))
        self.assertIn("not per billed unit-month", full["unit"])
        self.assertEqual((group["agency_count"], group["mixed_mean_minutes"],
                          group["approx_billing_minutes_per_year_assuming_most_time_recurring"],
                          group["approx_incremental_minutes_per_year_vs_own_household"]), (9, 31, 202, 102))
        self.assertTrue(group["not_separately_measured"])

    def test_full_and_tightened_sharp_interval(self):
        full, tight = w.diagnose(BASE), w.diagnose(BASE._replace(new_minutes_bounds=(70, 240)))
        self.assertEqual(full["two_month_pooled_minutes_per_count"], "155")
        self.assertEqual(full["attainable_billing_minutes"], [0, 310])
        self.assertEqual(full["billing_minutes_per_unit_month_bounds"], ["0", "155"])
        self.assertEqual(tight["attainable_billing_minutes"], [70, 240])
        self.assertEqual(tight["billing_minutes_per_unit_month_bounds"], ["35", "120"])
        odd = w.diagnose(w.Window(5, 1, 3, True, True, (1, 2)))
        self.assertEqual(odd["two_month_pooled_minutes_per_count"], "2")
        self.assertEqual(odd["billing_minutes_per_unit_month_bounds"], ["1", "4/3"])

    def test_exhaustive_accounting_against_literal_allocations(self):
        for total, new, count in product(range(13), range(3), range(5)):
            for lo in range(total+1):
                for hi in range(lo, total+1):
                    # Brute-force jointly attainable work buckets (not endpoint arithmetic).
                    feasible = sorted({rem for n, rem in product(range(total+1), repeat=2)
                                       if n+rem == total and lo <= n <= hi
                                       and (new or n == 0) and (count or rem == 0)})
                    window = w.Window(total,new,count,True,True,(lo,hi))
                    if not feasible:
                        with self.assertRaises(ValueError):
                            w.diagnose(window)
                        continue
                    result = w.diagnose(window)
                    if count == 0:
                        self.assertEqual(result["status"], "no_billed_unit_months")
                        self.assertIsNone(result["billing_minutes_per_unit_month_bounds"])
                    else:
                        bottom, top = result["attainable_billing_minutes"]
                        self.assertEqual(list(range(bottom,top+1)), feasible)
                        self.assertEqual(result["billing_minutes_per_unit_month_bounds"],
                                         [str(Fraction(feasible[i],count)) for i in (0,-1)])

    def test_unmatched_and_unclosed_gates_abstain(self):
        for override in ({"minutes": None}, {"new_cases": None}, {"billed_unit_months": None},
                         {"same_window": False}):
            record = w.diagnose(BASE._replace(**override))
            self.assertEqual(record["status"], "insufficient_evidence")
            self.assertIsNone(record["two_month_pooled_minutes_per_count"])
            self.assertIsNone(record["billing_minutes_per_unit_month_bounds"])
        open_scope = w.diagnose(BASE._replace(closed_work_buckets=False))
        self.assertEqual(open_scope["status"], "work_scope_not_closed")
        self.assertEqual(open_scope["two_month_pooled_minutes_per_count"], "155")
        self.assertIsNone(open_scope["attainable_billing_minutes"])

    def test_invalid_claims_not_zero_filled(self):
        for fields in ({"minutes": True}, {"new_cases": 0.0}, {"billed_unit_months": -1},
                       {"same_window": 1}, {"closed_work_buckets": None},
                       {"new_minutes_bounds": (241, 240)}, {"new_minutes_bounds": (-1, 10)},
                       {"new_minutes_bounds": (0, 311)}, {"new_minutes_bounds": [1, 4]},
                       {"new_cases": 0, "new_minutes_bounds": (1, 4)},
                       {"billed_unit_months": 0, "new_minutes_bounds": (1, 4)}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                w.diagnose(BASE._replace(**fields))
        all_empty = w.diagnose(w.Window(0, 0, 0, True, True))
        self.assertIsNone(all_empty["two_month_pooled_minutes_per_count"])
        self.assertIsNone(all_empty["billing_minutes_per_unit_month_bounds"])

    def test_same_pooled_value_opposite_isolated_assumed_margin(self):
        synthetic = w.report()["synthetic_only"]
        rows = synthetic["matched_endpoint_witnesses"]
        self.assertEqual(synthetic["assumed_full_fee_credit_cents_per_billed_month"],3574)
        self.assertEqual([x["mixed_minutes_per_count"] for x in rows],["155","155"])
        self.assertEqual([x["billing_minutes_per_unit_month"] for x in rows],["35","120"])
        self.assertEqual([x["assumed_fee_less_billing_labor_cents_per_unit_month"] for x in rows],
                         ["1824","-2426"])

    def test_report_replays(self):
        self.assertEqual(w.pretty(), (ROOT / "validation/portin_billing_workload/report.json").read_text())

    @unittest.skipUnless(SOURCE.is_file() and shutil.which("pdftotext"), "provide pinned HUD study PDF and Poppler")
    def test_exact_primary_pdf(self):
        raw = SOURCE.read_bytes()
        self.assertEqual((len(raw), sha256(raw).hexdigest()),(w.HUD["bytes"],w.HUD["sha256"]))
        rendered = subprocess.run(["pdftotext","-layout","-f","113","-l","114",str(SOURCE),"-"],
                                  capture_output=True,text=True,check=True).stdout
        p70,p71,*_ = rendered.split("\f")
        self.assertIn("Exhibit 4-8",p71)
        self.assertIn("N = 50 PHAs",p71)
        row = re.search(r"\b4\s+25\s+100\s+155\s+228\s+925\s*\n[^\n]*209",p71)
        self.assertIsNotNone(row)
        normalized = re.sub(r"\s+", " ",p70+p71)
        for pattern in (r"total port-in months billed.{1,60}divided by 2", r"nine PHAs.{1,80}mostly billing",
                        r"31 minutes per household",r"about 202 minutes", r"average of 100 minutes",
                        r"about 102 minutes per year"):
            self.assertRegex(normalized, pattern)


if __name__ == "__main__":
    unittest.main()
