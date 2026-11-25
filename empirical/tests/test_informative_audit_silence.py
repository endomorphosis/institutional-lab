from fractions import Fraction as F
from itertools import product
import unittest

from validation.informative_audit_silence.assay import RULES, evaluate, observed, posterior


class InformativeAuditSilenceTests(unittest.TestCase):
    def test_same_coverage_changes_the_observation_that_triggers_exit(self):
        u = evaluate(RULES["uniform"])
        f = evaluate(RULES["favorable_only"])
        self.assertEqual(u["reference_report_rate"], f["reference_report_rate"])
        self.assertEqual(uniform := u["signals"]["silence"]["posterior_split"], F("1/2"))
        self.assertEqual(u["signals"]["adverse"]["posterior_split"], F("8/9"))
        self.assertEqual(f["signals"]["silence"]["posterior_split"], F("19/31"))
        self.assertGreater(f["signals"]["silence"]["posterior_split"], uniform)
        self.assertEqual(f["signals"]["favorable"]["posterior_split"], F("12/31"))
        self.assertIsNone(f["signals"]["adverse"]["posterior_split"])
        self.assertEqual((u["split_advantage"], f["split_advantage"]), (F("1/10"), F("-16/155")))
        self.assertEqual((u["expected_loss"]["lawful"], f["expected_loss"]["lawful"]),
                         (F("1/10"), F("48/31")))

    def test_matched_case_requires_usable_exit_and_interpreting_silence(self):
        vals = [(F("13/20"), (1, 1), True), (F("19/31"), (1, 1), True),
                (F("11/20"), (0, 0), True), (F("11/20"), (1, 1), False)]
        for t, cap, interpret in vals:
            row = evaluate(RULES["favorable_only"], t, cap, use_silence=interpret)
            self.assertEqual(row["split_advantage"], F("4/5"))
            self.assertEqual(row["expected_moves"], {"lawful": 0, "split": 0})
        row = evaluate(RULES["favorable_only"], capacity=(0, 0))
        self.assertTrue(row["signals"]["silence"]["apply"])

    def test_rates_bayes_plausibility_and_source_ledger(self):
        grid = (F(0), F("1/3"), F(1))
        for rates, rule, prior in product(product(grid, repeat=2), product(grid, repeat=2),
                                         (F("1/5"), F("4/5"))):
            result = evaluate(rule, prior=prior, rates=rates)
            paths = result["signals"]
            total, split_joint = 0, 0
            for history in paths.values():
                l, f = history["lawful_likelihood"], history["split_likelihood"]
                mass = (1 - prior) * l + prior * f
                belief = history["posterior_split"]
                total += mass
                if belief is not None:
                    split_joint += mass * belief
                    self.assertEqual(mass * belief, prior * f)
                else:
                    self.assertEqual(mass, 0)
                    self.assertFalse(history["apply"])
                alloc = history["allocation"]
                self.assertEqual(alloc["source_receipts"] + sum(alloc["destination_receipts"].values()), 6)
            self.assertEqual(total, 1)
            self.assertEqual(split_joint, prior)

    def test_equal_likelihood_preserves_belief(self):
        for prior, mass in product((0, F("2/7"), 1), (F("1/10"), 1)):
            self.assertEqual(posterior(prior, mass, mass), prior)
        self.assertIsNone(posterior(F("1/2"), 0, 0))

    def test_no_flag_discrimination_cannot_deter(self):
        for rule in RULES.values():
            row = evaluate(rule, rates=(F("1/5"), F("1/5")))
            self.assertEqual(row["split_advantage"], F("4/5"))

    def test_input_guards(self):
        with self.assertRaises(ValueError):
            observed(F("1/2"), 2, 0)
        with self.assertRaisesRegex(ValueError, "Off-support"):
            evaluate((1, 1), prior=0, rates=(0, 1))
