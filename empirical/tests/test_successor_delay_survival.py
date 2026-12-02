from fractions import Fraction as F
import json
import unittest

from empirical.succession import successor_delay_survival as assay


class SuccessorDelaySurvivalTests(unittest.TestCase):
    def test_arrears_use_cash_date_and_do_not_restart_survival(self):
        # Three successor-eligible dates, fiscal indices 2, 3, 4, ages 1, 2, 3.
        hist = {(2, 1): 1, (3, 2): 1, (4, 3): 1}
        q, p = F(9, 10), F(1, 2)
        forfeit, catch_up = assay.cash_coefficients(hist, 1, q, F(1), 1)
        loss = assay.prior.polynomial
        self.assertEqual(loss(forfeit, p), q**3*p**2 + q**4*p**3)
        self.assertEqual(loss(catch_up, p), 2*q**3*p**2 + q**4*p**3)
        self.assertEqual(loss(catch_up, p) - loss(forfeit, p), q**3*p**2)

    def test_eligibility_ends_before_first_collection(self):
        hist = {(2, 1): 1, (3, 2): 1}
        for policy in assay.cash_coefficients(hist, 2, F(99, 100), F(1), 1):
            self.assertEqual(sum(policy), 0)

    def test_receipt_and_boundaries(self):
        report = assay.report()
        raw = (assay.prior.HERE / "successor_delay_survival_report.json").read_bytes()
        self.assertEqual((json.dumps(report, default=str, sort_keys=True, indent=2) + "\n").encode(), raw)
        for label, high in (("same_or_next_year", 5), ("same_year", 2)):
            case = report["cases"][label]
            self.assertEqual(case["accession_reigns"], 716)
            frontier = case["latest_tested_strict_delay"]["catch_up_if_still_eligible"]
            self.assertEqual(frontier["1"], high)
            self.assertIsNone(frontier[".99"])
            self.assertIsNone(frontier["0"])
            for row in case["by_delay"].values():
                policies = [row[m] for m in assay.delay_prior.MODES]
                for p in assay.PROBES:
                    a, b = (r["probes"][p]["loss_minus_gain_bounds"] for r in policies)
                    self.assertTrue(all(x <= y for x, y in zip(a, b, strict=True)))
