from copy import deepcopy
from fractions import Fraction
from itertools import groupby, product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.cps_fss_longest_run import assay


class CpsFssLongestRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retained = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        cls.parent = json.loads(assay.SOURCE.read_text())

    def test_all_small_calendars_and_counts_enumerate_sharp_bounds(self):
        for n in range(1, 9):
            runs = {k: set() for k in range(n + 1)}
            for calendar in product((0, 1), repeat=n):
                longest = max((sum(group) for positive, group in groupby(calendar) if positive),
                              default=0)
                runs[sum(calendar)].add(longest)
            for lo in range(n + 1):
                for hi in range(lo, n + 1):
                    possible = set.union(*(runs[k] for k in range(lo, hi + 1)))
                    self.assertEqual(assay.longest_bounds(n, lo, hi), (min(possible), max(possible)))

    def test_threshold_capacity_and_all_shortfall_days(self):
        for run, first_forced_n in ((2, 16), (3, 21), (5, 25), (7, 27), (14, 29)):
            n = first_forced_n
            self.assertLess(assay.longest_bounds(30, n-1, n-1)[0], run)
            self.assertGreaterEqual(assay.longest_bounds(30, n, n)[0], run)
        self.assertEqual(assay.longest_bounds(30, 30, 30), (30, 30))
        self.assertEqual(assay.longest_bounds(30, 1, 30), (1, 30))

    def test_full_replay_and_affirmative_denominators(self):
        self.assertEqual(assay.report(), self.retained)
        for year, release in self.retained["releases"].items():
            groups = release["by_tenure"]
            self.assertEqual(sum(w["affirmative_weight_units"] for k, w in groups.items() if k != "all"),
                             groups["all"]["affirmative_weight_units"])
            for name, g in groups.items():
                old = self.parent["releases"][year]["by_tenure"][name]
                self.assertEqual(g["thresholds"]["2"]["longest_run_share"]["weighted_bounds"],
                                 old["adjacent_weighted_share_bounds"])
                k5 = g["thresholds"]["5"]
                self.assertEqual(Fraction(k5["longest_run_share"]["weighted_bounds"][0]), 0)
                self.assertEqual(k5["longest_run_share"]["weighted_bounds"][1],
                                 k5["total_days_share"]["weighted_bounds"][1])
                self.assertGreater(Fraction(k5["total_days_share"]["weighted_bounds"][0]), 0)

    def test_missing_follow_up_and_2024_field_specific_bucket(self):
        for year, release in self.retained["releases"].items():
            buckets = release["by_tenure"]["all"]["by_count_code"]
            for k in ("-3", "-2"):
                self.assertEqual(buckets[k], {"total_days": [1, 30], "longest_run": [1, 30]})
            self.assertEqual(buckets["7"]["total_days"], [7, 7] if year == "2023" else [6, 7])
            self.assertEqual(buckets["7"]["longest_run"], [1, 7])

    def test_rejects_inconsistent_aggregate_or_unpinned_source(self):
        group = deepcopy(self.parent["releases"]["2023"]["by_tenure"]["all"])
        group["count_code_weight_units"]["1"] = 0
        with self.assertRaisesRegex(ValueError, "denominator"):
            assay.summarize(2023, group)
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "hist.json"
            f.write_text("{}")
            with self.assertRaisesRegex(ValueError, "checksum"):
                assay.report(f)
        for args in ((30, 6, 5), (30, 0, 31), (30, False, 1), (0, 0, 0)):
            with self.assertRaises(ValueError):
                assay.longest_bounds(*args)
