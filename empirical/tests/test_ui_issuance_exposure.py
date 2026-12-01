import ast
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.ui_issuance_exposure import assay


class IssuanceExposureTests(unittest.TestCase):
    def test_window_partition_uses_same_delay(self):
        for delay in range(0, 120):
            full = assay.window_days(delay, 0, 90)
            pieces = sum(assay.window_days(delay, a, b) for a, b in ((0, 30), (30, 70), (70, 90)))
            self.assertEqual(full, pieces)
            delta = assay.window_days(delay, 14, 70) - assay.window_days(delay, 30, 70)
            self.assertEqual(delta, assay.window_days(delay, 14, 30))

    def test_sharp_bins_and_late_clipping_against_enumeration(self):
        record = [1 if lo in (8, 29, 71) else 0 for lo, _ in assay.BINS]
        supports = (range(8, 15), range(29, 36), range(71, 96))
        for begin, end in assay.WINDOWS:
            direct = [sum(sum(t < delay for t in range(begin, end)) for delay in comb)
                      for comb in product(*supports)]
            self.assertEqual(assay.exposure_bounds(record, begin, end), (min(direct), max(direct)))
        last_bin = [0] * (len(assay.BINS) - 1) + [100]
        self.assertEqual(assay.exposure_bounds(last_bin, 30, 70), (4000, 4000))
        self.assertEqual(assay.exposure_bounds(last_bin, 70, 90), (100, 2000))

    def test_replay_all_and_partitioned_endpoints(self):
        expected = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(assay.report(), expected)
        for year in expected["years"].values():
            for row in year.values():
                windows = row["windows"]
                for field in ("observed_event_day_total_bounds", "observed_event_mix_mean_days",
                              "fixed_2019_state_mix_mean_days"):
                    parts = [list(map(Fraction, windows[k][field])) for k in ("0_30", "30_70", "70_90")]
                    self.assertEqual([sum(x) for x in zip(*parts)], list(map(Fraction, windows["0_90"][field])))

    def test_retained_late_slice_signs_without_total_delay_sign(self):
        r = assay.report()
        comparisons = [*r["later_vs_2019"]["2025"].values(), r["interstate_minus_intrastate"]["2025"]]
        for contrast in comparisons:
            for method in ("observed_event_mix", "fixed_2019_state_mix"):
                name = f"{method}_mean_day_difference"
                self.assertGreater(Fraction(contrast["30_70"][name][0]), 0)
                lo, hi = map(Fraction, contrast["0_70"][name])
                self.assertLess(lo, 0)
                self.assertGreater(hi, 0)

    def test_guard_input_and_python_310(self):
        with TemporaryDirectory() as tmp:
            corrupt = Path(tmp) / "input.csv"
            corrupt.write_text("year")
            with self.assertRaisesRegex(ValueError, "checksum"):
                assay.report(corrupt)
        for args in ((-1, 0, 10), (5, 10, 9), (True, 0, 10)):
            with self.assertRaises(ValueError):
                assay.window_days(*args)
        with self.assertRaises(ValueError):
            assay.exposure_bounds([1], 30, 70)
        with self.assertRaises(ValueError):
            assay.mean_bounds([0] * 12, 30, 70)
        ast.parse(Path(assay.__file__).read_text(), feature_version=(3, 10))
