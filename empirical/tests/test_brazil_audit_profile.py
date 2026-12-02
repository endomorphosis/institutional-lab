from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.brazil_audit_covariance import profile as assay


class AuditProfileTests(unittest.TestCase):
    def test_diagonal_is_inverse_variance_weighted_profile(self):
        rows = [[1, 0, 0], [0, 2, 0], [0, 0, 4]]
        fit = assay.profile(rows, (1, 2, 3))
        self.assertIsInstance(fit["best_common_effect"], F)
        self.assertEqual(fit["best_common_effect"], F(11, 7))
        self.assertEqual(fit["profiled_minimum_score"], F(13, 14))
        self.assertEqual(assay.evaluate(fit, 2), F(5, 4))

    def test_integer_covariance_with_off_diagonal_entry_stays_exact(self):
        fit = assay.profile([[2, 1, 0], [1, 2, 0], [0, 0, 1]], (1, 2, 3))
        self.assertIsInstance(fit["best_common_effect"], F)
        self.assertEqual(fit["best_common_effect"], F(12, 5))
        self.assertEqual(fit["profiled_minimum_score"], F(7, 5))

    def test_rejects_nonsymmetric_and_non_positive_definite_covariance(self):
        point = (F(1), F(1), F(1))
        with self.assertRaisesRegex(ValueError, "symmetric"):
            assay.profile([[1, 1, 0], [0, 1, 0], [0, 0, 1]], point)
        for matrix in ([[F(1), F(1), 0], [F(1), F(1), 0], [0, 0, F(1)]],
                       [[F(1), F(2), 0], [F(2), F(1), 0], [0, 0, F(1)]]):
            with self.assertRaisesRegex(ValueError, "positive definite"):
                assay.profile(matrix, point)

    def test_pinned_replay_reverses_two_candidate_scores(self):
        raw = assay.SOURCE.read_bytes()
        result = assay.build(raw)
        self.assertEqual(json.loads(json.dumps(result, default=str)),
                         json.loads(Path(assay.__file__).with_name("profile_report.json").read_text()))
        for row in result["by_estimator"].values():
            f, d = (row[k] for k in ("full", "diagonal_only"))
            self.assertLess(f["zero_effect_score"], d["zero_effect_score"])
            self.assertGreater(f["profiled_minimum_score"], d["profiled_minimum_score"])
            self.assertLess(d["profiled_minimum_score"], d["zero_effect_score"])
            self.assertGreater(row["diagonal_optimum_scored_with_full_covariance"],
                               f["zero_effect_score"])
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(raw + b"\n")
