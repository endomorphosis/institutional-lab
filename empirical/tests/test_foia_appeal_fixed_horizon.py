from datetime import date, timedelta
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.foia_appeal_bridge import fixed_horizon as followup
from empirical.foia_appeal_bridge.replay import Appeal

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT.parent / "source"
REPORT = ROOT / "empirical/foia_appeal_bridge/fixed_horizon_report.json"


class FoiaAppealFixedHorizonTest(unittest.TestCase):
    def test_inclusive_eligibility_and_closure_dates(self):
        received = date(2024, 4, 3)
        fixture = [
            Appeal(received, received + timedelta(days=180), "full_reversal_or_remand"),
            Appeal(received, received + timedelta(days=30), "closed_without_disposition"),
            Appeal(received, received + timedelta(days=31), "affirmed"),
            Appeal(received, None, "pending"),
            Appeal(received + timedelta(days=1), received + timedelta(days=1), "affirmed"),
        ]
        out = followup.summarize_cohort(fixture, 2024)
        self.assertEqual(out["last_eligible_receipt_date_inclusive"], "2024-04-03")
        self.assertEqual((out["cohort_cutoff_eligible"], out["cohort_cutoff_excluded_late"]), (4, 1))
        thirty = out["fixed_horizons_days"]["30"]
        self.assertEqual((thirty["closed_count"], thirty["recorded_reversal_or_remand_count"]), (1, 0))
        self.assertEqual(thirty["outcomes"]["closed_without_disposition"], 1)
        self.assertEqual(thirty["outcomes"]["affirmed"], 0)
        self.assertEqual(out["fixed_horizons_days"]["60"]["closed_count"], 2)
        last = out["fixed_horizons_days"]["180"]
        self.assertEqual(last["closure_incidence"], "3/4")
        self.assertEqual(last["recorded_reversal_or_remand_incidence"], "1/4")
        self.assertEqual(out["year_end_excluded_late_only"]["closed_count"], 1)
        self.assertEqual(out["year_end_all_incoming"]["closed_count"], 4)

    def test_empty_eligibility_not_a_zero_rate(self):
        same = date(2025, 9, 30)
        out = followup.summarize_cohort([Appeal(same, same, "partial_reversal_or_remand")], 2025)
        for result in out["fixed_horizons_days"].values():
            self.assertEqual(result["cohort_count"], 0)
            self.assertIsNone(result["closure_incidence"])
            self.assertIsNone(result["recorded_reversal_or_remand_incidence"])
        self.assertEqual(out["year_end_all_incoming"]["recorded_reversal_or_remand_incidence"], "1")

    def test_rejects_invalid_cohort_date_or_label(self):
        may = date(2025, 5, 1)
        for item in (
            Appeal(date(2024, 9, 30), None, "pending"),
            Appeal(may, None, "affirmed"),
            Appeal(may, date(2025, 10, 1), "other_closure"),
            Appeal(may, may, "pending"),
            Appeal(may, may, "invented"),
        ):
            with self.assertRaises(ValueError):
                followup.summarize_cohort([item], 2025)

    def test_retained_partitions_and_incidence_denominators(self):
        report = json.loads(REPORT.read_bytes())
        expected = {
            "2024": (1218, 1359, [200, 387, 580, 978], [22, 53, 85, 174]),
            "2025": (1132, 1352, [178, 386, 530, 858], [2, 20, 40, 107]),
        }
        for year, (n, late, closes, reversals) in expected.items():
            data = report["years"][year]
            self.assertEqual(data["cohort_cutoff_eligible"], n)
            self.assertEqual(data["cohort_cutoff_excluded_late"], late)
            for h, closed, reversal in zip((30, 60, 90, 180), closes, reversals, strict=True):
                point = data["fixed_horizons_days"][str(h)]
                out = point["outcomes"]
                self.assertEqual(sum(out.values()), n)
                self.assertEqual(out["pending"], n - closed)
                self.assertEqual(out["partial_reversal_or_remand"] + out["full_reversal_or_remand"], reversal)
                self.assertEqual(Fraction(point["closure_incidence"]), Fraction(closed, n))
                self.assertEqual(Fraction(point["recorded_reversal_or_remand_incidence"]), Fraction(reversal, n))
            self.assertEqual(data["year_end_all_incoming"]["cohort_count"], n + late)
        deltas = report["fy25_minus_fy24_incidence_differences"]
        self.assertGreater(Fraction(deltas["year_end_all_incoming"]["closure_incidence"]), 0)
        self.assertLess(Fraction(deltas["day_180"]["closure_incidence"]), 0)
        self.assertEqual(report["years"]["2024"]["year_end_excluded_late_only"]["outcomes"]
                         ["closed_without_disposition"], 1)

    def test_source_digest_drift_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "24.csv").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                followup.replay(root)

    @unittest.skipUnless(all((RAW / f"{year}.{extension}").is_file()
                             for year in (24, 25) for extension in ("csv", "xml")),
                         "pinned raw DOJ files not available")
    def test_cli_real_files_reproduce_report_and_refuse_existing_output(self):
        command = [sys.executable, "-m", "empirical.foia_appeal_bridge.fixed_horizon", str(RAW)]
        replay = subprocess.run(command, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(replay, REPORT.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "existing"
            output.write_bytes(b"existing")
            rejected = subprocess.run(command + ["--output", str(output)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(output.read_bytes(), b"existing")


if __name__ == "__main__":
    unittest.main()
