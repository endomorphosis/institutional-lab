"""Test observation-window profile transfer and exact chart reconstruction."""

from fractions import Fraction
from itertools import product
from pathlib import Path
import json
import shutil
import unittest

from empirical.voucher_pha_leaseup import timing

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "empirical/voucher_pha_leaseup/timing_report.json"
SOURCE = ROOT.parent / "source" / timing.PDF["filename"]
ROWS = {2018: (336, 466, 626, 657), 2022: (224, 326, 501, 573)}


class VoucherLeaseupTimingTest(unittest.TestCase):
    def test_forward_and_inverse_using_one_shape(self):
        m = timing.assess(ROWS)["metrics"]
        self.assertEqual(m["forecast_anchored_to_late_day_365"]["point"][1], str(Fraction(573*466, 1000*657)))
        self.assertEqual(m["late_day_365_implied_by_each_checkpoint"]["point"][1], str(Fraction(326*657, 1000*466)))
        self.assertEqual(m["forecast_minus_observed"]["point"][-1], "0")
        self.assertEqual(m["implied_day_365_minus_observed"]["point"][-1], "0")
        for band in m["forecast_minus_observed"]["closed_rounding_bounds"][:-1]:
            self.assertGreater(Fraction(band[0]), 0)
        for band in m["implied_day_365_minus_observed"]["closed_rounding_bounds"][:-1]:
            self.assertLess(Fraction(band[1]), 0)

    def test_sharp_drop_bound_and_binned_tv(self):
        m = timing.assess(ROWS)["metrics"]
        low = Fraction(931, 1315) - Fraction(653, 1145)
        high = Fraction(933, 1313) - Fraction(651, 1147)
        self.assertEqual(m["conditional_binned_tv"]["closed_rounding_bounds"], [str(low), str(high)])
        self.assertEqual(m["conditional_binned_tv"], m["threshold_90_cdf_gap"])
        # Include interior printed values as well as endpoints, with the
        # same annual denominators shared across all four bins.
        for a90, a365, b90, b365 in product(range(931, 934), range(1313, 1316),
                                           range(651, 654), range(1145, 1148)):
            self.assertTrue(low <= Fraction(a90, a365) - Fraction(b90, b365) <= high)

    def test_overlapping_bands_or_unsupported_signs_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "cannot cross"):
            timing.assess({2018: (336, 337, 626, 657), 2022: ROWS[2022]})
        with self.assertRaisesRegex(ValueError, "bin separation"):
            timing.assess({2018: ROWS[2022], 2022: ROWS[2018]})
        with self.assertRaisesRegex(ValueError, "PDF pin"):
            timing.exhibit_rows(b"%PDF-1.7\n")

    def test_retained_report_equals_checkpoint_replay(self):
        self.assertEqual(json.loads(REPORT.read_text()), json.loads(timing.pretty(timing.assess(ROWS))))

    @unittest.skipUnless(SOURCE.is_file() and shutil.which("pdftotext"),
                         "provide the exact Furman Center PDF in ../source and Poppler pdftotext")
    def test_raw_exhibit_rebuilds_exact_report(self):
        rows = timing.exhibit_rows(SOURCE.read_bytes())
        self.assertEqual(rows, ROWS)
        self.assertEqual(timing.pretty(timing.assess(rows)), REPORT.read_text())


if __name__ == "__main__":
    unittest.main()
