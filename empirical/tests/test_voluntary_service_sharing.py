import json
import unittest
from fractions import Fraction
from pathlib import Path

from validation.matched_exit_oversight.assay import report as matched_report
from validation.voluntary_service_sharing.assay import evaluate_offer, quantity, report


class VoluntaryServiceSharingTests(unittest.TestCase):
    def test_independent_feasible_quantity_and_welfare(self):
        matched = matched_report()
        for price in (0, 99, 100, 101, 102, 110, 300, 499, 500, 501):
            budgets = {0, 1, 3837, 3838}
            budgets.update(max(0, price*q+offset)
                           for q in (1, 37, 38, 49, 50) for offset in (-1, 0, 1))
            for budget in sorted(budgets):
                with self.subTest(price=price, budget=budget):
                    # Enumerate every physical transfer using donor headroom,
                    # recipient overload and the parties' realized cash ledgers.
                    options = [0]
                    for q in range(1, 151):
                        if 200+q > 250 or 200-q < 50:
                            continue
                        payment = price*q
                        if payment <= budget and 100*q < payment < 500*q:
                            options.append(q)
                    q = max(options)
                    roomy_load = (200-q, 200+q)
                    tight_load = (50, 50)
                    caps = (50, 250)
                    burdens = [500*sum(max(0, n-h) for n, h in zip(load, caps))
                               for load in (tight_load, roomy_load)]
                    expected = 30000 + Fraction(burdens[0]-burdens[1]-100*q, 2)
                    out = evaluate_offer(matched, price, budget)
                    self.assertEqual(out["roomy_state_units_transferred"], q)
                    self.assertEqual(out["expected_combined_gain_of_oversight_swap"], expected)
                    self.assertEqual(out["roomy_state_payment"], price*q)
                    self.assertEqual(out["roomy_state_donor_gain_vs_no_trade"]
                                     + out["roomy_state_recipient_gain_vs_no_trade"], 400*q)
                    self.assertEqual(expected > 0, 100 < price < 500 and 38*price <= budget)

    def test_boundary_witnesses_and_report(self):
        doc = report()
        expected = {
            "zero_payment": (0, -7500),
            "indifferent_donor": (0, -7500),
            "quoted_budget_just_short": (37, -100),
            "quoted_budget_first_gain": (38, 100),
            "quoted_full_sharing": (50, 2500),
            "costlier_quote_same_budget": (34, -700),
            "indifferent_recipient": (0, -7500),
        }
        for k, (q, gain) in expected.items():
            self.assertEqual(doc["scenarios"][k]["roomy_state_units_transferred"], q)
            self.assertEqual(doc["scenarios"][k]["expected_combined_gain_of_oversight_swap"], gain)
        retained = Path(__file__).resolve().parents[2] / "validation/voluntary_service_sharing/report.json"
        self.assertEqual(retained.read_text(), json.dumps(doc, indent=2, sort_keys=True, default=str) + "\n")

    def test_price_and_budget_validation(self):
        for bad in (True, -1, 101.0, "101", Fraction(101)):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    quantity(bad, 3838)
                with self.assertRaises(ValueError):
                    quantity(101, bad)
