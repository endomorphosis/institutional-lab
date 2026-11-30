import json
import subprocess
import sys
import unittest

from empirical.civil_docket.extract import tenths
from empirical.civil_docket.replay import A, HERE, M, N, build, compare


class CivilDocketTests(unittest.TestCase):
    def setUp(self):
        self.raw = json.loads((HERE / "observations.json").read_text())

    def test_replay_is_byte_identical(self):
        expected = (HERE / "report.json").read_bytes()
        self.assertEqual(build(self.raw), json.loads(expected))
        self.assertEqual(subprocess.check_output([sys.executable, "-m", "empirical.civil_docket.replay"]),
                         expected)

    def test_exhaustive_cross_district_partition(self):
        report = build(self.raw)
        self.assertEqual(report["districts_in_each_period"], 93)
        for year, count, robust in (("2025", 1511, 1441), ("2026", 1636, 1562)):
            pairs = report["cross_sectional_order_comparisons"][year]["all_pairs"]
            self.assertEqual(sum(pairs[k] for k in ("agree", "opposite", "tie_on_at_least_one", "unreported")),
                             93 * 92 // 2)
            self.assertEqual((pairs["opposite"], pairs["opposite_robust_to_half_unit_each"]), (count, robust))

    def test_within_circuit_scope(self):
        pairs = build(self.raw)["cross_sectional_order_comparisons"]["2026"]["within_circuit_only"]
        self.assertEqual((pairs["agree"], pairs["opposite"], pairs["tie_on_at_least_one"]), (231, 145, 7))

    def test_time_panel_and_case_example(self):
        a, b = (self.raw[y]["districts"]["IL,S"] for y in ("2025", "2026"))
        self.assertEqual((a[M], a[A], a[N]), (136, 176, 1372))
        self.assertEqual((b[M], b[A], b[N]), (93, 423, 3530))
        report = build(self.raw)
        delta = report["district_time_comparisons"]
        self.assertEqual((len(delta["median_lower_aged_share_higher"]),
                          len(delta["median_higher_aged_share_lower"])), (11, 30))
        self.assertIn("IL,S", report["district_time_opposite_robust_to_half_unit_each"])
        self.assertEqual(len(report["district_time_opposite_robust_to_half_unit_each"]), 33)
        self.assertEqual(sum(map(len, delta.values())), 93)

    def test_missing_rounded_tie_and_strict_flip_are_distinct(self):
        self.assertIsNone(tenths("-"))
        self.assertEqual(tenths(".0"), 0)
        self.assertEqual(compare({M: 10, A: 20}, {M: None, A: 23}), ("unreported", False))
        self.assertEqual(compare({M: 10, A: 20}, {M: 10, A: 23}), ("tie_on_at_least_one", False))
        self.assertEqual(compare({M: 10, A: 20}, {M: 9, A: 23}),
                         ("median_lower_aged_share_higher", False))
        self.assertEqual(compare({M: 10, A: 20}, {M: 8, A: 22}),
                         ("median_lower_aged_share_higher", True))

    def test_key_drift_and_fractional_percent_rejected(self):
        d = self.raw["2025"]["districts"]
        d["XX"] = d.pop("IL,S")
        with self.assertRaisesRegex(ValueError, "keys or circuit"):
            build(self.raw)
        d["IL,S"] = d.pop("XX")
        d["IL,S"][A] = 17.6
        with self.assertRaisesRegex(ValueError, "invalid measure"):
            build(self.raw)

    def test_unreported_does_not_become_a_tie(self):
        self.raw["2025"]["districts"]["IL,S"][M] = None
        report = build(self.raw)
        self.assertEqual(report["district_time_comparisons"]["unreported"], ["IL,S"])
        self.assertEqual(report["cross_sectional_order_comparisons"]["2025"]["all_pairs"]["unreported"], 92)
