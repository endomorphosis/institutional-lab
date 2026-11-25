from fractions import Fraction as F
import unittest

from validation.audit_exit_joint_demand.assay import (
    RESTRICTED_FIRST, SUBSETS, common, evaluate, iid, minimum_overlap, report,
)


class TestAuditExitJointDemand(unittest.TestCase):
    def test_eight_subsets_against_independent_formulas(self):
        for a, b, c in SUBSETS:
            point = {(a, b, c): 1}
            self.assertEqual(evaluate(point)["moves_given_silence"], b + max(a, c))
            self.assertEqual(evaluate(point, RESTRICTED_FIRST)["moves_given_silence"],
                             a + b + c - a * b * c)

    def test_sharp_envelope_grid(self):
        for n in range(41):
            q = F(n, 40)
            for d, oracle in ((common(q), 2*q), (minimum_overlap(q), min(3*q, q+1)),
                              (iid(q), 3*q-q*q)):
                outcome = evaluate(d)
                self.assertEqual(set(outcome["marginal_apply_given_silence"].values()), {q})
                self.assertEqual(outcome["moves_given_silence"], oracle)

    def test_boundary_ties(self):
        for f, q in ((minimum_overlap, F(27, 35)), (common, F(31, 35))):
            step = F(1, 1000)
            self.assertEqual(evaluate(f(q-step))["strict_choice"], "split")
            self.assertEqual(evaluate(f(q))["strict_choice"], "tie")
            self.assertEqual(evaluate(f(q+step))["strict_choice"], "lawful")

    def test_same_marginals_opposite_choices(self):
        rows = report()["controls"]
        expected = {"common": (F(8, 5), F(12, 155), "split"),
                    "independent": (F(44, 25), F(4, 775), "split"),
                    "minimum_overlap": (F(9, 5), F(-2, 155), "lawful"),
                    "independent_restricted_first": (F(236, 125), F(-204, 3875), "lawful")}
        for k, (moves, gain, choice) in expected.items():
            x = rows[k]
            self.assertEqual(set(x["marginal_apply_given_silence"].values()), {F(4, 5)})
            self.assertEqual(x["moves_given_silence"], moves)
            self.assertEqual(x["split_advantage"], gain)
            self.assertEqual(x["strict_choice"], choice)
            self.assertEqual(x["lawful_split_receipt_losses"],
                             [F(24, 31)*moves, F(38, 31)*moves])

    def test_priority_changes_incidence_not_marginal_applications(self):
        rows = report()["controls"]
        a, b = rows["independent"], rows["independent_restricted_first"]
        self.assertEqual(a["moves_by_household_given_silence"],
                         {"h1": F(4, 5), "h2": F(4, 5), "h3": F(4, 25)})
        self.assertEqual(b["moves_by_household_given_silence"],
                         {"h1": F(4, 5), "h2": F(36, 125), "h3": F(4, 5)})
        self.assertEqual(b["blocked_by_household_given_silence"]["h2"], F(64, 125))

    def test_zero_vacancy_control(self):
        x = report()["controls"]["minimum_overlap_zero_vacancies"]
        self.assertEqual(x["moves_given_silence"], 0)
        self.assertEqual(x["split_advantage"], F(4, 5))
