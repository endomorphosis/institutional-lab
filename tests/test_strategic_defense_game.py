from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.strategic_defense_game import (
    Guard, Incumbent, MobilizationGame, Profile, continuation_profiles,
    continuation_nash, terminal_outcome, profitable_unilateral_deviations,
)


def no_pure_game():
    return MobilizationGame(tuple(Guard(i, 1, 1, 1, 4, -5) for i in (10, 20)), Incumbent(2, 1, 1, 5), 20)


def rival_game():
    return MobilizationGame((Guard(10, 3, 1, 1, 2, -3), Guard(20, 2, 1, 1, -3, 2)), Incumbent(1, 1, 1, 5), 20)


def oracle(game):
    # Independent numeric action encoding, payoff formula, and pairwise NE test.
    axes = [(0, 1) if game.incumbent.budget >= game.incumbent.mobilization_cost else (0,)]
    axes += [(0, 1, 2) if g.budget >= g.operation_cost else (0,) for g in game.guards]
    table = {}
    for row in product(*axes):
        defense = row[0] * game.incumbent.force
        order = sum(g.force for g, a in zip(game.guards, row[1:]) if a == 1)
        capture = sum(g.force for g, a in zip(game.guards, row[1:]) if a == 2)
        nominee = row[1 + next(i for i, g in enumerate(game.guards) if g.actor_id == game.capture_candidate)] == 2
        winner = 0
        if order - capture > defense:
            winner = 1
        if nominee and capture - order > defense:
            winner = 2
        table[row] = ((game.incumbent.office_value if winner == 0 else 0) - row[0] * game.incumbent.mobilization_cost,) + tuple(
            (0, g.lawful_value, g.capture_value)[winner] - (g.operation_cost if a else 0)
            for g, a in zip(game.guards, row[1:]))
    equilibria = []
    for row, payoffs in table.items():
        stable = True
        for other, other_payoffs in table.items():
            changed = [i for i in range(len(row)) if row[i] != other[i]]
            if len(changed) == 1 and other_payoffs[changed[0]] > payoffs[changed[0]]:
                stable = False
        if stable:
            equilibria.append(as_profile(row))
    return set(equilibria), table


def as_profile(row):
    return Profile(('stand_down', 'mobilize')[row[0]], tuple(
        ('stand_down', 'support_order', 'support_capture')[a] for a in row[1:]))


class StrategicDefenseTests(unittest.TestCase):
    def test_no_pure_and_witnesses(self):
        game = no_pure_game()
        self.assertEqual(len(continuation_profiles(game)), 18)
        self.assertEqual(continuation_nash(game), ())
        for p in continuation_profiles(game):
            self.assertTrue(profitable_unilateral_deviations(game, p))
        self.assertEqual(terminal_outcome(game, Profile('stand_down', ('support_order', 'stand_down'))).guard_payoffs, (3, 4))
        out = terminal_outcome(game, Profile('mobilize', ('support_order', 'stand_down')))
        self.assertEqual((out.incumbent_payoff, out.guard_payoffs), (4, (-1, 0)))

    def test_exactly_two_rival_equilibria(self):
        game = rival_game()
        lawful = Profile('stand_down', ('support_order', 'stand_down'))
        preserve = Profile('mobilize', ('support_order', 'support_capture'))
        self.assertEqual(set(continuation_nash(game)), {lawful, preserve})
        a, b = (terminal_outcome(game, p) for p in (lawful, preserve))
        self.assertEqual((a.controller, a.incumbent_payoff, a.guard_payoffs), ('lawful', 0, (1, -3)))
        self.assertEqual((b.controller, b.incumbent_payoff, b.guard_payoffs), ('incumbent', 4, (-1, -1)))
        self.assertEqual(b.total_operation_spent, 3)
        self.assertEqual(terminal_outcome(game, replace(preserve, incumbent='stand_down')).controller, 'lawful')

    def test_independent_oracle_twenty_games(self):
        games = [no_pure_game(), rival_game()]
        for force, cost, value in product((0, 1, 3), (0, 1), (-2, 0, 3)):
            games.append(MobilizationGame((Guard(4, force, cost, 1, value, -value),
                                           Guard(9, 2, 1, 1, -1, 2), Guard(12, 1, 1, 0, 2, -2)),
                                          Incumbent(1, cost, 1, 3), 9))
        self.assertEqual(len(games), 20)
        for game in games:
            expected, table = oracle(game)
            self.assertEqual(set(continuation_nash(game)), expected)
            for row, payoffs in table.items():
                out = terminal_outcome(game, as_profile(row))
                self.assertEqual((out.incumbent_payoff,) + out.guard_payoffs, payoffs)

    def test_three_guard_all_ties(self):
        game = MobilizationGame(tuple(Guard(i, 0, 0, 0, 0, 0) for i in range(3)), Incumbent(0, 0, 0, 0), 2)
        self.assertEqual(len(continuation_nash(game)), 54)

    def test_force_tie_nominee_and_sunk_costs(self):
        game = no_pure_game()
        out = terminal_outcome(game, Profile('mobilize', ('support_order', 'support_order')))
        self.assertEqual(out.controller, 'incumbent')
        self.assertEqual(out.guard_payoffs, (-1, -1))
        self.assertEqual((out.incumbent_budget_after, out.guard_budgets_after), (0, (0, 0)))
        self.assertEqual(terminal_outcome(game, Profile('stand_down', ('support_capture', 'stand_down'))).controller, 'incumbent')
        out = terminal_outcome(game, Profile('stand_down', ('stand_down', 'support_capture')))
        self.assertEqual((out.controller, out.guard_payoffs, out.incumbent_payoff), ('capture', (-5, -6), 0))

    def test_funding_fractions_and_conservation(self):
        game = no_pure_game()
        game = replace(game, incumbent=replace(game.incumbent, budget=0),
                       guards=(replace(game.guards[0], budget=0), game.guards[1]))
        self.assertEqual(len(continuation_profiles(game)), 3)
        for p in (Profile('mobilize', ('stand_down', 'stand_down')), Profile('stand_down', ('support_order', 'stand_down'))):
            with self.assertRaises(ValueError):
                terminal_outcome(game, p)
        game = replace(no_pure_game(), incumbent=Incumbent('1/3', '1/7', '2/7', 5))
        out = terminal_outcome(game, Profile('mobilize', ('support_order', 'stand_down')))
        self.assertEqual(out.incumbent_payoff, F(-1, 7))
        self.assertEqual(out.incumbent_budget_after + out.incumbent_spent, F(2, 7))
        self.assertEqual(out.total_operation_spent, F(8, 7))
        for g, after, cost in zip(game.guards, out.guard_budgets_after, out.guard_spent):
            self.assertEqual(after + cost, g.budget)

    def test_invalid_inputs(self):
        for bad in (0.5, True, float('nan')):
            with self.assertRaises(TypeError):
                Incumbent(bad, 1, 1, 5)
        with self.assertRaises(ValueError):
            Incumbent(1, -1, 1, 5)
        for kwargs in ({'guards': no_pure_game().guards[:1]}, {'capture_candidate': True},
                       {'guards': (no_pure_game().guards[0],) * 2}):
            with self.assertRaises(ValueError):
                replace(no_pure_game(), **kwargs)
        for p in (Profile('wait', ('stand_down',) * 2), Profile('stand_down', ('wait',) * 2),
                  Profile('stand_down', ('stand_down',))):
            with self.assertRaises(ValueError):
                terminal_outcome(no_pure_game(), p)


if __name__ == '__main__':
    unittest.main()
