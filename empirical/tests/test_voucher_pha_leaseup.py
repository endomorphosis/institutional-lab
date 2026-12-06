"""Witness, attribution, and pinned public-workbook controls."""

from fractions import Fraction
from pathlib import Path
import unittest

from empirical.voucher_pha_leaseup import benchmark as b

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "empirical/voucher_pha_leaseup/report.json"
SOURCE = ROOT.parent / "source" / b.SOURCE["filename"]


class VoucherPhaLeaseupTest(unittest.TestCase):
    def test_nearest_count_interval_both_tie_conventions(self):
        # 45/80 = .5625, so either printed neighbor is compatible.
        self.assertEqual(b.success_counts(b.Row(80, 562)), (45, 45))
        self.assertEqual(b.success_counts(b.Row(80, 563)), (45, 45))
        for n in range(1, 41):
            expected = {}
            for success in range(n + 1):
                q, r = divmod(1000*success, n)
                if 2*r <= n:
                    expected.setdefault(q, []).append(success)
                if 2*r >= n:
                    expected.setdefault(q+1, []).append(success)
            for p, group in expected.items():
                self.assertEqual(b.success_counts(b.Row(n, p)), (min(group), max(group)))
        with self.assertRaises(ValueError):
            b.success_counts(b.Row(3, 500))

    def test_all_rows_bounds_attained_with_missing_outcomes_and_counts(self):
        outcome = b.annual({"a": b.Row(4, 750), "b": b.Row(2, None), "c": b.Row(None, None)}, 750)
        rates = [Fraction(3+u+v, 6+n) for n in range(11) for u in range(3) for v in range(n+1)]
        self.assertEqual(list(map(Fraction, outcome["workbook_all_rows_rate_bounds"])),
                         [min(rates), max(rates)])
        self.assertEqual(outcome["missing_rate_searches_upper"], 12)
        self.assertEqual(outcome["rate_rows_success_count_bounds"], [3, 3])

    def test_common_support_path_and_offset(self):
        data = b.decompose(
            {"a": b.Row(20, 250), "b": b.Row(10, 700), "c": b.Row(10, 1000)},
            {"a": b.Row(10, 100), "b": b.Row(30, 800), "d": b.Row(20, 0)},
        )
        parts = data["components"]
        # Matrix common means: (2/5, 1/3; 47/80, 5/8); full: 11/20, 5/12.
        expected = {
            "within_common_pha_rate": Fraction(-7, 480),
            "common_search_weight_mix": Fraction(23, 96),
            "released_support_offset": Fraction(-43, 120),
            "total_released_change": Fraction(-2, 15),
        }
        self.assertEqual(data["common_released_rate_phas"], 2)
        for key, value in expected.items():
            self.assertEqual(Fraction(parts[key]["point_at_published_rates"]), value)
            self.assertEqual(list(map(Fraction, parts[key]["integer_rounding_bounds"])), [value, value])

    def test_reject_unpinned_bytes(self):
        with self.assertRaisesRegex(ValueError, "exact pinned"):
            b.build(bytes(b.SOURCE["bytes"]))

    @unittest.skipUnless(SOURCE.is_file(), "provide the exact pinned Furman Center XLSX in ../source")
    def test_public_workbook_replay(self):
        rebuild = b.build(SOURCE.read_bytes())
        self.assertEqual(REPORT.read_text(), b.pretty(rebuild))
        years = rebuild["by_issuance_year"]
        self.assertEqual(sum(x["pha_year_rows"] for x in years.values()), 6148)
        self.assertEqual([y for y, r in years.items() if r["paper_rounding_band_disjoint"]], ["2021", "2022"])
        self.assertLess(Fraction(rebuild["change_2022_minus_2018"]["all_workbook_rows_rate_bounds"][1]), 0)


if __name__ == "__main__":
    unittest.main()
