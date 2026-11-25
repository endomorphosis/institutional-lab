from pathlib import Path
from statistics import stdev
from tempfile import TemporaryDirectory
import unittest

from empirical.brazil_audit_covariance.replay import BASELINE, WEIGHTS, contrast, verified_bytes


class BrazilAuditCovarianceTests(unittest.TestCase):
    # The two draws share a large shock; the contrast has only their small difference.
    draws = [(9.0, 10.0), (11.0, 12.0), (10.0, 10.0)]
    covariance = [(1.0, 1.0), (1.0, 4 / 3)]

    def test_difference_uses_joint_draws_not_independence(self):
        row = contrast((2, 3), self.draws, self.covariance, (-1, 1))
        self.assertEqual(row["point"], 1)
        self.assertAlmostEqual(row["paired_se"], stdev([1, 1, 0]))
        self.assertAlmostEqual(row["draw_se"], row["paired_se"])
        self.assertAlmostEqual(row["zero_offdiagonal_se_diagnostic"] ** 2, 7 / 3)
        self.assertLess(row["normal_95_pointwise"][0], 0)

    def test_average_moves_in_other_direction(self):
        row = contrast((2, 3), self.draws, self.covariance, (0.5, 0.5))
        self.assertEqual(row["point"], 2.5)
        self.assertGreater(row["paired_se"], row["zero_offdiagonal_se_diagnostic"])

    def test_wrong_covariance_does_not_silently_approximate_draws(self):
        with self.assertRaisesRegex(ValueError, "disagree"):
            contrast((2, 3), self.draws, [(1, 0), (0, 4 / 3)], (-1, 1))

    def test_valid_zero_variance_contrast(self):
        row = contrast((2, 3), [(1, 2), (2, 3)], [(0.5, 0.5), (0.5, 0.5)], (-1, 1))
        self.assertEqual(row["paired_se"], 0)
        self.assertIsNone(row["zero_offdiagonal_to_paired_se_ratio"])

    def test_bad_external_file_rejected_before_parsing(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "S05-B01.npz"
            p.write_bytes(b"not an archive")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verified_bytes(p)

    def test_coordinate_order_and_normalized_contrasts(self):
        self.assertEqual(BASELINE, {"TWFE": (0, 6, 12), "CSA": (1, 7, 13), "BJS": (4, 10, 16)})
        self.assertEqual(WEIGHTS["legal_action_minus_conviction"], (0, -1, 1))
        self.assertNotIn((1, 1, -1), WEIGHTS.values())
