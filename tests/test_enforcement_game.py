import json
from dataclasses import replace
from fractions import Fraction
from itertools import product
from pathlib import Path
import unittest

from institutional_lab.enforcement_game import (
    EnforcementGame, ExecutorPlan, StrategyProfile, available_executor_actions,
    enumerate_pure_nash, executor_best_responses, executor_plans, profile_outcome,
    profiles, solve_subgame_perfect, terminal_outcome,
)

INPUTS = Path(__file__).resolve().parents[1] / 'validation/enforcement_game/frozen_inputs.json'


def cases():
    data = json.loads(INPUTS.read_text())
    return {name: EnforcementGame(**(data['base'] | overrides))
            for name, overrides in data['cases'].items()}


class EnforcementGameTests(unittest.TestCase):
    def test_favorable_strict_spe(self):
        game = cases()['favorable_strict_spe']
        expected = StrategyProfile('comply', ExecutorPlan('stand_down', 'execute_order'))
        self.assertEqual(solve_subgame_perfect(game), (expected,))
        self.assertIn(expected, enumerate_pure_nash(game))
        self.assertFalse(profile_outcome(game, expected).executed_removal)
        offpath = terminal_outcome(game, 'harm', 'execute_order')
        self.assertEqual(offpath.actual_collected_sanction, 3)
        self.assertTrue(offpath.executed_removal)

    def test_noncredible_threat_nash_not_spe(self):
        game = cases()['noncredible_threat']
        threat = StrategyProfile('comply', ExecutorPlan('stand_down', 'execute_order'))
        self.assertIn(threat, enumerate_pure_nash(game))
        self.assertNotIn(threat, solve_subgame_perfect(game))
        self.assertEqual(solve_subgame_perfect(game),
                         (StrategyProfile('harm', ExecutorPlan('stand_down', 'stand_down')),))

    def test_force_budget_and_zero_force_failure(self):
        for name in ('force_failure', 'budget_failure', 'supported_entrenchment'):
            game = cases()[name]
            self.assertTrue(all(p.ruler == 'harm' for p in solve_subgame_perfect(game)))
            self.assertTrue(all(not profile_outcome(game, p).executed_removal for p in solve_subgame_perfect(game)))
        game = cases()['force_failure']
        result = terminal_outcome(game, 'harm', 'execute_order')
        self.assertEqual(result.operation_spent, 2)
        self.assertFalse(result.successful)
        self.assertEqual(result.actual_collected_sanction, 0)
        self.assertFalse(terminal_outcome(replace(game, executor_force=0, ruler_force=0), 'harm', 'execute_order').successful)
        with self.assertRaises(ValueError):
            terminal_outcome(cases()['budget_failure'], 'harm', 'execute_order')

    def test_abuse_after_compliance_is_allowed_and_profitable(self):
        game = cases()['abuse_after_compliance']
        self.assertEqual(executor_best_responses(game, 'comply'), ('execute_order',))
        self.assertTrue(terminal_outcome(game, 'comply', 'execute_order').executed_removal)
        self.assertTrue(all(p.executor_plan.after_comply == 'execute_order' for p in solve_subgame_perfect(game)))

    def test_ties_all_eighteen_pure_profiles(self):
        game = cases()['all_indifferent']
        self.assertEqual(len(enumerate_pure_nash(game)), 18)
        self.assertEqual(len(solve_subgame_perfect(game)), 18)

    def test_rational_ledger_and_seizure_cap(self):
        game = replace(cases()['favorable_strict_spe'], ruler_assets='1/3',
                       executor_budget='7/5', operation_cost='2/7', seized_amount='999/2')
        for profile in profiles(game):
            result = profile_outcome(game, profile)
            self.assertEqual(game.ruler_assets + game.executor_budget,
                             result.ruler_assets_after + result.executor_budget_after + result.operation_spent)
            self.assertGreaterEqual(result.executor_budget_after, 0)
            self.assertGreaterEqual(result.ruler_assets_after, 0)
            self.assertLessEqual(result.actual_collected_sanction, game.ruler_assets)
            self.assertIsInstance(result.ruler_payoff, Fraction)

    def test_unfunded_operations_cannot_use_seizure(self):
        game = replace(cases()['budget_failure'], ruler_assets=1000, seized_amount=1000)
        self.assertEqual(available_executor_actions(game), ('stand_down',))
        self.assertEqual(executor_plans(game), (ExecutorPlan('stand_down', 'stand_down'),))

    def test_capture_is_real_alternative_not_lawful_installation(self):
        game = cases()['profitable_capture']
        self.assertEqual(executor_best_responses(game, 'harm'), ('capture_office',))
        self.assertEqual(executor_best_responses(game, 'comply'), ('capture_office',))
        result = terminal_outcome(game, 'comply', 'capture_office')
        self.assertEqual(result.office_controller, 'executor')
        self.assertTrue(result.executed_removal)
        lawful = terminal_outcome(game, 'comply', 'execute_order')
        self.assertEqual(lawful.office_controller, 'designated_successor')
        self.assertEqual(result.executor_budget_after, lawful.executor_budget_after)
        self.assertEqual(result.executor_payoff - lawful.executor_payoff, 6)
        self.assertTrue(all(p.executor_plan.after_harm == 'capture_office'
                            for p in solve_subgame_perfect(game)))

    def test_lawful_capture_tie_is_not_silently_selected(self):
        game = replace(cases()['favorable_strict_spe'], executor_office_value=0,
                       capture_value_after_comply=0, capture_value_after_harm=0)
        self.assertEqual(executor_best_responses(game, 'harm'), ('execute_order', 'capture_office'))
        results = solve_subgame_perfect(game)
        self.assertEqual(len(results), 2)
        self.assertEqual({p.executor_plan.after_harm for p in results},
                         {'execute_order', 'capture_office'})

    def test_saved_validation_is_exactly_reproducible(self):
        from validation.enforcement_game.run_validation import build_report, exact_json
        result_path = INPUTS.with_name('results.json')
        self.assertEqual(json.loads(json.dumps(build_report(), default=exact_json)),
                         json.loads(result_path.read_text()))

    def test_lean_integer_golden_examples_formula_parity(self):
        # Shared hand-specified cases, NOT a machine-checked Python refinement.
        game = EnforcementGame(ruler_assets=2, seized_amount=2, executor_budget=3,
            operation_cost=3, executor_force=2, ruler_force=1, harm_gain=1,
            office_value=0, enforce_value_after_comply=0, enforce_value_after_harm=2,
            executor_office_value=2)
        lawful = StrategyProfile('comply', ExecutorPlan('stand_down', 'execute_order'))
        self.assertNotIn(lawful, solve_subgame_perfect(game))
        self.assertEqual(terminal_outcome(game, 'comply', 'capture_office').executor_payoff, 1)
        self.assertEqual(terminal_outcome(game, 'harm', 'capture_office').executor_payoff, 3)
        legal_preference = replace(game, capture_value_after_comply=-3, capture_value_after_harm=-3)
        self.assertEqual(solve_subgame_perfect(legal_preference), (lawful,))
        self.assertEqual(terminal_outcome(legal_preference, 'comply', 'capture_office').executor_payoff, -2)
        self.assertEqual(terminal_outcome(legal_preference, 'harm', 'capture_office').executor_payoff, 0)

    def test_invalid_inputs(self):
        base = cases()['favorable_strict_spe']
        for value in (0.1, True, None):
            with self.assertRaises(TypeError):
                replace(base, ruler_assets=value)
        with self.assertRaises(ValueError):
            replace(base, operation_cost=-1)
        with self.assertRaises(ValueError):
            terminal_outcome(base, 'unknown', 'execute_order')
        with self.assertRaises(ValueError):
            terminal_outcome(base, 'comply', 'obey')

    def test_exhaustive_grid_independent_equilibrium_oracle(self):
        # Independent direct 2x3 payoff tables; every complete plan checked.
        base = cases()['favorable_strict_spe']
        for budget, force, cost, gain, vc, vh, premium in product((0, 2), (0, 2), (0, 2), (0, 2), (-3, 0, 3), (-3, 0, 3), (-4, 0, 4)):
            game = replace(base, executor_budget=budget, executor_force=force,
                           operation_cost=cost, harm_gain=gain,
                           enforce_value_after_comply=vc, enforce_value_after_harm=vh,
                           executor_office_value=0, capture_value_after_comply=premium, capture_value_after_harm=premium)
            actions = (0, 1, 2) if budget >= cost else (0,)
            table = {}
            for h, a in product((0, 1), actions):
                success = a != 0 and force > 1
                loss = 3 if success else 0
                table[h, a] = (h*gain + (0 if success else 4) - loss,
                               loss-(cost if a else 0) + ((vh if h else vc) if success else 0) + (premium if success and a == 2 else 0))
            nash, spe = set(), set()
            for h, ac, ah in product((0, 1), actions, actions):
                plan = (ac, ah)
                ruler_ok = all(table[h, plan[h]][0] >= table[k, plan[k]][0] for k in (0, 1))
                local_ok = all(table[h, plan[h]][1] >= table[h, a][1] for a in actions)
                all_ok = all(table[k, plan[k]][1] >= table[k, a][1] for k in (0, 1) for a in actions)
                p = StrategyProfile(('comply', 'harm')[h], ExecutorPlan(('stand_down','execute_order','capture_office')[ac], ('stand_down','execute_order','capture_office')[ah]))
                if ruler_ok and local_ok:
                    nash.add(p)
                if ruler_ok and all_ok:
                    spe.add(p)
            self.assertEqual(set(enumerate_pure_nash(game)), nash)
            self.assertEqual(set(solve_subgame_perfect(game)), spe)
            self.assertTrue(spe <= nash)
            self.assertTrue(spe)


if __name__ == '__main__':
    unittest.main()
