"""Exact margins, permutation sensitivity and replay of report-week claims."""
import csv
from datetime import date, timedelta
from fractions import Fraction
from itertools import permutations, product
import io
import json
from pathlib import Path
import unittest

from empirical.ui_claim_week_coupling import freeze, replay


RAW = replay.OBS.read_bytes()


class UiClaimWeekCouplingTest(unittest.TestCase):
    def test_marginal_extrema_and_product_against_all_assignments(self):
        for a, b in (((0, 4, 4, 7), (1, 0, 4, 6)), ((2, 1, 0), (0, 0, 7))):
            for cap in range(16):
                means = [Fraction(sum(max(0, i + j - cap)
                                      for i, j in zip(a, p, strict=True)), len(a))
                         for p in permutations(b)]
                got = replay.coupling_excess(a, b, cap)
                self.assertEqual(got["sharp_permutation_range"],
                                 [str(min(means)), str(max(means))])
                self.assertEqual(Fraction(got["independent_empirical_product"]),
                                 sum(means)/len(means))

    def test_2020_observed_weeks_and_excess(self):
        r = replay.build(RAW)["years"]["2020"]
        self.assertEqual(r["matched_peak_week"], {"week_ending": "2020-04-04",
                                                  "OR": 62650, "WA": 170063})
        self.assertEqual(r["matched_peak_combined_count"], 232713)
        self.assertEqual(r["sum_of_separate_peaks"], 244625)
        self.assertEqual(r["capacity_sensitivity"]["60000"], {
            "date_aligned": "1054797/52",
            "independent_empirical_product": "21897331/1352",
            "sharp_permutation_range": ["174561/13", "265129/13"],
            "observed_weeks_with_excess": 10,
        })

    def test_invalid_margins(self):
        for a, b, c in (([], [], 0), ([0], [0, 1], 1), ([True], [0], 1), ([-1], [0], 1),
                        ([0], [0], -1)):
            with self.assertRaises(ValueError):
                replay.coupling_excess(a, b, c)

    def test_report_and_reflected_clocks_not_interchangeable(self):
        projected = json.loads(RAW)["rows"]
        source = [(s, r["week_ending"],
                   (date.fromisoformat(r["week_ending"])-timedelta(days=7)).isoformat(), r[s])
                  for s, r in product(freeze.STATES, projected)]

        def raw_csv(rows):
            buf = io.StringIO()
            csv.writer(buf).writerows([("st", "rptdate", "c2", "c3"), *rows])
            return buf.getvalue().encode()

        self.assertEqual(freeze.project(raw_csv(source))["rows"], projected)
        for rows, error in ((source[1:], "missing"), (source[:1] + source, "duplicate"),
                            ([(source[0][0], source[0][1], source[0][1], 9), *source[1:]], "clock")):
            with self.assertRaisesRegex(ValueError, error):
                freeze.project(raw_csv(rows))

    def test_byte_replay(self):
        self.assertEqual(freeze.render(replay.build(RAW)),
                         Path(replay.__file__).with_name("report.json").read_text())
