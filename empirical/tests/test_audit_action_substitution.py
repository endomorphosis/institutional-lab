import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from validation.audit_action_substitution.assay import CAP, charges, margins, report, select


class AuditActionSubstitutionTests(unittest.TestCase):
    def test_pinned_report(self):
        path = Path(__file__).resolve().parents[2] / "validation/audit_action_substitution/report.json"
        self.assertEqual(json.loads(path.read_text()), report())

    def test_original_deterrence_is_not_equilibrium_compliance(self):
        cases = report()["at_15_percent"]
        self.assertEqual(cases["no_charges"]["best_responses"], ["visible_deviation"])
        self.assertEqual(cases["only_original_deviation"]["best_responses"], ["quiet_deviation"])
        self.assertEqual(cases["equal_weight_mean"]["relative_payoffs"], ["0", "-3", "1/4"])
        self.assertEqual(cases["equal_weight_mean"]["best_responses"], ["quiet_deviation"])
        self.assertEqual(cases["randomized_worst_deviation"]["best_responses"], ["compliance"])

    def test_optima_match_independent_full_rule_grid(self):
        # Include the ordinary-signal probability and enumerate all count triples.
        d = 34
        admissible = [(x, y, z) for x, y, z in product(range(d + 1), repeat=3)
                      if 2*(8*x + y + z) <= 3*d]
        scores = [(30*d + 60*(x-y), 15*d + 25*(x-z)) for x, y, z in admissible]
        oracle_worst = F(min(max(a, b) for a, b in scores), 10*d)
        oracle_mean = F(min(a+b for a, b in scores), 20*d)
        self.assertEqual(oracle_worst, F(-12, 17))
        self.assertEqual(oracle_mean, F(-11, 8))
        rule = select(CAP, "worst_deviation")
        self.assertEqual(rule, (0, F(21, 34), F(15, 17)))
        self.assertEqual(max(margins(rule)[1:]), oracle_worst)
        mean = select(CAP, "equal_weight_mean")
        self.assertEqual(sum(margins(mean)[1:])/2, oracle_mean)
        self.assertEqual(charges(rule)[0], CAP)
        self.assertEqual(charges(mean)[0], CAP)

    def test_piecewise_frontier_against_independent_formula(self):
        for cap in [F(i, 200) for i in range(201)] + [F(1, 40), F(1, 6)]:
            total = 10 * cap
            if total <= F(1, 4):
                want = 3 - 6*total
            elif total <= F(5, 3):
                want = 3 - 6*(3 + 5*total)/17
            else:
                want = F(-1)
            rule = select(cap, "worst_deviation")
            self.assertLessEqual(charges(rule)[0], cap)
            self.assertEqual(max(margins(rule)[1:]), want)
            self.assertEqual(want <= 0, cap >= F(11, 100))
            self.assertEqual(want < 0, cap > F(11, 100))

    def test_deterministic_threshold(self):
        for i in range(101):
            cap = F(i, 100)
            rule = select(cap, "worst_deviation", deterministic=True)
            self.assertEqual(max(margins(rule)[1:]) < 0, cap >= F(1, 5))

    def test_validation_rejects_unusable_policy_inputs(self):
        with self.assertRaises(ValueError):
            charges((F(0), F(3, 2), F(0)))
        with self.assertRaises(ValueError):
            select(F(-1, 20), "worst_deviation")
        with self.assertRaises(ValueError):
            select(CAP, "unknown")
