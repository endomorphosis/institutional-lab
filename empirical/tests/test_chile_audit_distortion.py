from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.chile_audit_distortion import benchmark as b


class ChileAuditDistortionTest(unittest.TestCase):
    def test_retained_report_reproduces(self):
        self.assertEqual(b.report(), json.loads(Path(b.__file__).with_name("report.json").read_text()))

    def test_covariance_free_envelope_matches_moment_inversion(self):
        # Test positive, negative, and sign-crossing numerator bands.
        first = F(".181"), F(".069")
        for reduced in ((F("-.069"), F(".032")), (F(".061"), F(".028")), (F(".01"), F(".03"))):
            lo, hi = b.ratio_envelope(first, reduced)
            x, sx = first
            y, sy = reduced
            def accepted(value):
                return abs(y - value*x) <= b.Z * (sy + abs(value)*sx)
            self.assertTrue(accepted(lo))
            self.assertTrue(accepted(hi))
            self.assertFalse(accepted(lo - F("0.0001")))
            self.assertFalse(accepted(hi + F("0.0001")))
            for i in range(-10_000, 10_001, 17):
                value = F(i, 1000)
                self.assertEqual(lo <= value <= hi, accepted(value))

    def test_weak_or_zero_denominator_cannot_report_bounded_set(self):
        self.assertIsNone(b.ratio_envelope((F(".098"), F(".05")), (F(".1"), F(".01"))))
        self.assertIsNone(b.ratio_envelope((F(".05"), F(".1")), (F(".1"), F(".01"))))

    def test_direction_robust_but_balance_unknown(self):
        data = b.report()["rd_columns"]
        for col, (first, second) in (("3", (F(".13"), F("-.008"))),
                                      ("6", (F(".158"), F("-.012")))):
            contrasts = data[col]
            shift = contrasts["direct_minus_auction"]
            balance = contrasts["direct_plus_auction"]
            self.assertEqual(F(shift["estimate"]), first)
            self.assertEqual(F(balance["estimate"]), second)
            self.assertGreater(F(shift["95_envelope"][0]), 0)
            self.assertLess(F(balance["95_envelope"][0]), 0)
            self.assertGreater(F(balance["95_envelope"][1]), 0)
        self.assertFalse(data["3"]["bonferroni_95_both_expected_signs"])
        self.assertTrue(data["6"]["bonferroni_95_both_expected_signs"])

    def test_wald_precision_and_mechanism_are_not_conflated(self):
        report = b.report()
        for c in report["rd_columns"].values():
            self.assertLess(F(c["first_stage_squared_z"]), 7)
            self.assertLess(F(c["ratio_sensitivity"]["auction"]["unknown_covariance_normal_inversion"][0]), -1)
            self.assertGreater(F(c["ratio_sensitivity"]["direct"]["unknown_covariance_normal_inversion"][1]), 1)
        m = report["additional_audits_descriptive_only"]
        self.assertGreater(F(m["adjusted_check_gap_fraction_in_award_stage"]), F(".9"))
        self.assertGreater(F(m["adjusted_infraction_gap_fraction_in_award_stage"]), F(".8"))
        self.assertLess(F(m["adjusted_followup_95_normal_envelope"][0]), 0)
