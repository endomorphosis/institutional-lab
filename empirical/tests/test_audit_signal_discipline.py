"""Enumeration, joint-outcome oracle, and parity with named Lean witnesses."""

from fractions import Fraction as Q
from itertools import product
import unittest

from empirical.audit_monitoring.signal_discipline import AuditGame, RULES, Rule


class AuditSignalDisciplineTests(unittest.TestCase):
    def test_exact_minimum_against_rule_enumeration(self):
        rates = (Q(0), Q(1, 4), Q(1, 2), Q(1))
        for a, t, f, penalty, gain in product(rates, rates, rates, (0, 3), (-1, 0, 2)):
            game = AuditGame(a, t, f, penalty, gain)
            values = [game.assess(rule).deviation_margin for rule in RULES]
            self.assertEqual(game.least_deviation_margin(), min(values))

    def test_probability_oracle_from_uniform_draws(self):
        # Enumerate two independent discrete uniforms; count individual charges.
        for a, t, f in product(range(5), repeat=3):
            game = AuditGame(Q(a, 4), Q(t, 4), Q(f, 4), 7, 3)
            for rule in RULES:
                charges = []
                for rate in (f, t):
                    total = sum(
                        7 for coverage_draw, signal_draw in product(range(4), repeat=2)
                        if coverage_draw < a
                        and (rule.penalize_flag if signal_draw < rate else rule.penalize_clean)
                    )
                    charges.append(Q(total, 16))
                computed = game.assess(rule)
                self.assertEqual((computed.penalty_if_compliant, computed.penalty_if_harmful),
                                 tuple(charges))
                self.assertEqual(computed.deviation_margin, 3 + charges[0] - charges[1])

    def test_lean_witnesses_and_indifference(self):
        for a, t, f, flag, clean, scaled_margin in (
            (5, 8, 1, True, False, -150),
            (5, 8, 5, True, False, 50),
            (10, 8, 8, True, False, 200),
            (5, 1, 8, True, False, 550),
            (5, 1, 8, False, True, -150),
            (5, 8, 4, True, False, 0),
        ):
            game = AuditGame(Q(a, 10), Q(t, 10), Q(f, 10), 10, 2)
            outcome = game.assess(Rule(flag, clean))
            self.assertEqual(outcome.deviation_margin * 100, scaled_margin)
            self.assertEqual(outcome.strictly_deters, scaled_margin < 0)

    def test_bad_inputs_fail_closed(self):
        with self.assertRaises(TypeError):
            AuditGame(.5, 1, 0, 2, 1)
        with self.assertRaises(ValueError):
            AuditGame(1, 1, 2, 2, 1)
        with self.assertRaises(ValueError):
            AuditGame(1, 1, 0, -2, 1)
        with self.assertRaises(TypeError):
            Rule(1, True)
