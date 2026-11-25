from fractions import Fraction as F
import unittest

from validation.audit_belief_equilibrium.assay import report
from validation.informative_audit_silence.assay import RULES, evaluate


class TestAuditBeliefEquilibrium(unittest.TestCase):
    def setUp(self):
        self.result = report()

    def test_uniform_unique_split(self):
        uniform = self.result["main"]["uniform"]
        self.assertEqual(uniform["prior_thresholds"],
                         {"adverse": F(11, 83), "silence": F(11, 20),
                          "favorable": F(209, 317)})
        self.assertEqual([r["split_advantage"] for r in uniform["open_regions"]],
                         [F(4, 5), F(1, 10), F(1, 10), F(4, 5)])
        self.assertEqual([e["split_probability"] for e in uniform["equilibria"]], [1])

    def test_selective_mixed_profiles(self):
        lo, hi, full = self.result["main"]["favorable_only"]["equilibria"]
        self.assertEqual([e["split_probability"] for e in (lo, hi, full)],
                         [F(44, 101), F(209, 317), 1])
        self.assertEqual(lo["apply_probability_by_signal"],
                         {"silence": F(31, 35), "favorable": 0})
        self.assertEqual(hi["apply_probability_by_signal"],
                         {"silence": 1, "favorable": F(4, 35)})
        self.assertEqual([e["receipt_loss_conditional_on_lawful"] for e in (lo, hi, full)],
                         [F(48, 35), F(64, 35), 4])
        for e in (lo, hi):
            self.assertEqual(e["split_advantage"], 0)
            for s, chance in e["apply_probability_by_signal"].items():
                if 0 < chance < 1:
                    self.assertEqual(e["posterior_split_by_signal"][s], F(11, 20))

    def test_reference_discipline_is_not_unique_equilibrium(self):
        self.assertEqual(evaluate(RULES["favorable_only"])["choice"], "lawful")
        full = self.result["main"]["favorable_only"]["equilibria"][-1]
        self.assertEqual(full["split_advantage"], F(4, 5))
        self.assertEqual(full["moves_conditional_on_lawful"], 2)
        self.assertEqual(full["publication_probability"], F(12, 31))

    def test_capacity_control(self):
        for rule in RULES:
            branch = self.result["no_vacancies"][rule]
            self.assertEqual(branch["moves_if_apply"], 0)
            self.assertEqual([e["split_probability"] for e in branch["equilibria"]], [1])

    def test_no_tie_lottery(self):
        for rule in RULES:
            branch = self.result["no_tie_lottery"][rule]
            self.assertEqual([e["split_probability"] for e in branch["equilibria"]], [1])

    def test_profiles_against_direct_joint_probability_oracle(self):
        likelihoods = {
            "uniform": {"adverse": (1, 8), "favorable": (19, 12), "silence": (20, 20)},
            "favorable_only": {"favorable": (19, 12), "silence": (12, 19)},
        }
        for rule, signals in likelihoods.items():
            scale = sum(pair[0] for pair in signals.values())
            self.assertEqual(sum(pair[1] for pair in signals.values()), scale)
            for profile in self.result["main"][rule]["equilibria"]:
                p = F(profile["split_probability"])
                expected_lawful = expected_split = F(0)
                for signal, (l, s) in signals.items():
                    numerator, complement = p * s, (1 - p) * l
                    apply = profile["apply_probability_by_signal"][signal]
                    if 9 * numerator != 11 * complement:
                        self.assertEqual(apply, int(9 * numerator > 11 * complement))
                    expected_lawful += F(4 * l, scale) * apply
                    expected_split += F(4 * s, scale) * apply
                self.assertEqual(profile["receipt_loss_conditional_on_lawful"], expected_lawful)
                self.assertEqual(profile["receipt_loss_conditional_on_split"], expected_split)
                gain = F(4, 5) - expected_split + expected_lawful
                self.assertTrue(gain >= 0 if p else gain <= 0)
                if 0 < p < 1:
                    self.assertEqual(gain, 0)
