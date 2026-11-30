from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.cps_fss_adjacency import assay


class CalendarBoundsTests(unittest.TestCase):
    def test_boundary_buckets_and_disagreement_scope(self):
        self.assertEqual(assay.day_range(2023, 7), (7, 7))
        self.assertEqual(assay.day_range(2024, 7), (6, 7))
        with self.assertRaisesRegex(ValueError, "unexpected count"):
            assay.day_range(2024, 6)
        for code, expected in ((1, (0, 0)), (14, (0, 1)), (21, (0, 1)),
                               (30, (1, 1)), (-2, (0, 1))):
            for year in assay.YEARS:
                self.assertEqual(assay.adjacency(*assay.day_range(year, code)), expected)

    def test_constructive_sharpness_all_exact_counts(self):
        for k in range(1, 31):
            clustered = range(k)
            self.assertEqual(int(any(b == a+1 for a, b in zip(clustered, list(clustered)[1:]))),
                             assay.adjacency(k, k)[1])
            if k <= 15:
                alternating = list(range(0, 2*k, 2))
                self.assertTrue(all(b > a+1 for a, b in zip(alternating, alternating[1:])))
                self.assertLess(alternating[-1], 30)
        self.assertEqual(assay.adjacency(15, 15), (0, 1))
        self.assertEqual(assay.adjacency(16, 16), (1, 1))

    def test_uses_exact_weights_and_keeps_unresolved_frequencies(self):
        rows = [(1, 20, 1, 1, 1), (2, 5, 1, 1, 30), (2, 8, 1, 1, -2),
                (2, 7, -1, -1, -1), (3, 10, 1, 2, -1)]
        result = assay.audit_rows(rows, 2024)["all"]
        self.assertEqual(result["adjacent_count_bounds"], (1, 2))
        self.assertEqual(result["adjacent_weighted_share_bounds"], (F(5, 33), F(13, 33)))
        self.assertEqual(result["eligible_households"], 5)
        self.assertEqual(result["unresolved_follow_up"], 1)
        self.assertEqual(result["routing_counts"]["-1,-1"], 1)
        with self.assertRaisesRegex(ValueError, "edited annual universe"):
            assay.audit_rows([(1, 10, -1, 1, 21)], 2024)

    def test_archive_pin_fails_closed(self):
        with TemporaryDirectory() as directory:
            p = Path(directory)/"2024.zip"
            p.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "pinned digest"):
                list(assay.read_records(p, 2024))

    def test_retained_results_partition_and_bound(self):
        report = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        expected = {2023: (9586, 147, [12, 135]), 2024: (10005, 155, [10, 130])}
        for y, values in expected.items():
            scopes = report["releases"][str(y)]["by_tenure"]
            row = scopes["all"]
            self.assertEqual((row["eligible_households"], row["affirmative_households"],
                              row["adjacent_count_bounds"]), values)
            parts = [scopes[name] for name in assay.TENURE.values()]
            self.assertEqual(row["affirmative_households"], sum(p["affirmative_households"] for p in parts))
            for i in (0, 1):
                self.assertEqual(row["adjacent_count_bounds"][i],
                                 sum(p["adjacent_count_bounds"][i] for p in parts))
            lo, hi = map(F, row["adjacent_weighted_share_bounds"])
            self.assertTrue(lo < F(row["at_least_two_days_guaranteed_weighted_share"]) <= hi)
