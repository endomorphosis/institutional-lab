import unittest
from fractions import Fraction as F
from itertools import product
from tempfile import TemporaryDirectory
from pathlib import Path

from empirical.v24.mixed_exit_regret import evaluate, expected_regret, mixed_choice


class MixedExitRegretTest(unittest.TestCase):
    def test_exact_benchmark_and_boundary_ties(self):
        self.assertEqual(mixed_choice(0, 4, 1), dict(
            extract_probability=F(1, 4), mixed_worst_regret=F(3, 4),
            pure_worst_regret=F(1), pure_action="retain"))
        self.assertEqual(mixed_choice(1, 4, 1)["extract_probability"], 0)
        self.assertEqual(mixed_choice(1, 4, 4)["extract_probability"], 1)
        self.assertEqual(mixed_choice(1, 1, 1)["extract_probability"], 0)

    def test_endpoint_max_and_rational_grid_oracle(self):
        for lower, width, gain in product(range(-1, 2), range(5), range(-2, 8)):
            upper = lower + width
            choice = mixed_choice(lower, upper, gain)
            p = choice["extract_probability"]
            actual = max(expected_regret(lower, gain, p), expected_regret(upper, gain, p))
            self.assertEqual(actual, choice["mixed_worst_regret"])
            for q in [F(i, 19) for i in range(20)] + [p]:
                candidate = max(expected_regret(lower, gain, q), expected_regret(upper, gain, q))
                self.assertGreaterEqual(candidate, actual)
                for value in (lower, F(lower + upper, 2), upper):
                    self.assertLessEqual(expected_regret(value, gain, q), candidate)
            self.assertEqual(actual < choice["pure_worst_regret"], lower < gain < upper)

    def test_archived_panel_matches_both_scoring_controls(self):
        result = evaluate()
        self.assertEqual(len(result["cases"]), 24 * 3 * 3 * 4 * 7)
        self.assertEqual(len({(c["origin_month"], c["state"], c["method"], c["radius"], c["gain"])
                              for c in result["cases"]}), len(result["cases"]))
        for row in result["cases"]:
            if row["covered"]:
                self.assertLessEqual(row["evaluated_mixed_regret"], row["mixed_worst_regret"])
            if row["radius"] == "0":
                self.assertEqual(row["evaluated_mixed_regret"], row["evaluated_pure_regret"])
                self.assertEqual(row["mixed_worst_regret"], row["pure_worst_regret"])
        for method in ("expanding_pooled", "lagged"):
            row = result["groups"][method]["1/10"]["summary"]["equal_state"]
            self.assertLess(row["mixed_worst_regret"], row["pure_worst_regret"])
            self.assertGreater(row["evaluated_mixed_regret"], row["evaluated_pure_regret"])

    def test_changed_archive_and_invalid_probability_refused(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "changed.json"
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluate(path)
        with self.assertRaisesRegex(ValueError, "outside"):
            expected_regret(1, 0, F(11, 10))
