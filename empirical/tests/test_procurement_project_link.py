from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.procurement_project_link import assay as a


class ProcurementProjectLinkTest(unittest.TestCase):
    def test_same_prices_distinct_legality_exhaustive(self):
        checked = 0
        for cap in range(1, 18):
            for left in range(1, cap + 1):
                for right in range(1, cap + 1):
                    distinct = ((0, left), (1, right))
                    split = ((0, left), (0, right))
                    self.assertEqual(a.ledger(distinct), a.ledger(split))
                    self.assertTrue(a.compliance(cap, distinct)["project_eligible"])
                    self.assertTrue(a.compliance(cap, split)["line_eligible"])
                    self.assertEqual(a.compliance(cap, split)["project_eligible"], left + right <= cap)
                    checked += 1
        self.assertEqual(checked, 1785)

    def test_expected_payoffs_by_independent_outcome_enumeration(self):
        # Each of 700 sample/measurement combinations is equally likely.
        for name, policy in a.report()["policies"].items():
            p = policy["parameters"]
            q = F(p["coverage"])
            # lcm of coverage and flag denominators divides 70 and 10 respectively;
            # draw two independent rational grids to avoid relying on the formula.
            for event, numerator, base in (("honest", "conditional_false_flag", 0),
                                           ("split", "conditional_true_flag", 3)):
                rate = F(p[numerator])
                values = [base - 10 * (F(sample, 70) < q and F(flag, 10) < rate)
                          for sample in range(70) for flag in range(10)]
                with self.subTest(name=name, event=event):
                    self.assertEqual(F(sum(values), len(values)), F(policy[event + "_payoff"]))

    def test_more_detection_is_not_the_only_requirement(self):
        cases = a.report()["policies"]
        self.assertEqual(F(cases["public_ledger_only"]["split_advantage"]), 3)
        self.assertEqual(cases["project_link_tie"]["response"], "tie")
        self.assertEqual(F(cases["project_link_deters"]["split_advantage"]), F(-1, 2))
        self.assertEqual(F(cases["same_detection_noisier_link"]["split_advantage"]), F(1, 2))

    def test_coverage_under_false_flag_budget(self):
        for t in (F(".3"), F(".8")):
            for f in (F(0), F(".1"), F(".3")):
                result = a.feasible_coverage(3, 10, t, f, F(".05"))
                weak = []
                strict = []
                # Grid includes all relevant exact boundary points in these cases.
                for q in (F(i, 840) for i in range(841)):
                    if q * f <= F(".05"):
                        response = a.compare(3, 10, q, t, f)["response"]
                        if response != "split":
                            weak.append(q)
                        if response == "honest":
                            strict.append(q)
                self.assertEqual(bool(weak), result["weak_feasible"])
                self.assertEqual(bool(strict), result["strict_feasible"])
                if weak:
                    self.assertEqual(min(weak), F(result["min_weak_coverage"]))
                    self.assertEqual(max(weak), F(result["max_coverage_under_false_budget"]))

    def test_validation_and_retained_report(self):
        with self.assertRaises(ValueError):
            a.compare(3, 10, 2, 1, 0)
        with self.assertRaises(ValueError):
            a.feasible_coverage(3, 10, 1, 0, -1)
        self.assertEqual(json.dumps(a.report(), indent=2, sort_keys=True) + "\n",
                         Path(a.__file__).with_name("report.json").read_text())
