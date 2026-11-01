"""Exact, finite, perfect-information two-player enforcement game.

This is a bounded structural model, not an empirical claim. The executor can
execute an order OR capture office after *either* ruler action: no legality, authenticated order, or
promised future wage compels it. Force and liquid resources are primitives.
History-specific success values encode unmeasured preferences (including loyalty
or disapproval), not collectible money. ``harm_gain`` and ``office_value`` are
noncash utility. The cash ledger covers only current ruler/executor assets;
Capture values are signed utility increments over order execution; executor office
value is nonspendable. Success of execute_order installs a designated successor;
capture_office installs the executor instead. Both are physically available.
Funded harm transfers, if any, belong to the caller's prior physical transition.

Solutions are ALL PURE strategy equilibria, including ties; mixed-strategy
continua are not enumerated. Nash tests complete contingent plans, but only SPE
requires executor optimality at both reached and unreached histories.
"""
from dataclasses import dataclass, fields
from fractions import Fraction
from itertools import product
from typing import Literal

RulerAction = Literal['comply', 'harm']
ExecutorAction = Literal['stand_down', 'execute_order', 'capture_office']
RULER_ACTIONS = ('comply', 'harm')


def _exact(value: object) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
        raise TypeError('Use exact int, rational string, or Fraction; no floats/bools')
    return Fraction(value)


@dataclass(frozen=True)
class EnforcementGame:
    ruler_assets: Fraction
    executor_budget: Fraction
    harm_gain: Fraction
    office_value: Fraction
    seized_amount: Fraction
    operation_cost: Fraction
    executor_force: Fraction
    ruler_force: Fraction
    enforce_value_after_comply: Fraction
    enforce_value_after_harm: Fraction
    executor_office_value: Fraction = Fraction(0)
    capture_value_after_comply: Fraction = Fraction(0)
    capture_value_after_harm: Fraction = Fraction(0)

    def __post_init__(self):
        for field in fields(self):
            object.__setattr__(self, field.name, _exact(getattr(self, field.name)))
        for name in ('ruler_assets', 'executor_budget', 'harm_gain', 'office_value',
                     'seized_amount', 'operation_cost', 'executor_force', 'ruler_force', 'executor_office_value'):
            if getattr(self, name) < 0:
                raise ValueError(f'{name} must be nonnegative')


@dataclass(frozen=True)
class ExecutorPlan:
    after_comply: ExecutorAction
    after_harm: ExecutorAction

    def action(self, ruler_action: RulerAction) -> ExecutorAction:
        _check_ruler(ruler_action)
        return self.after_comply if ruler_action == 'comply' else self.after_harm


@dataclass(frozen=True)
class StrategyProfile:
    ruler: RulerAction
    executor_plan: ExecutorPlan


@dataclass(frozen=True)
class Outcome:
    ruler_payoff: Fraction
    executor_payoff: Fraction
    attempted: bool
    affordable: bool
    force_sufficient: bool
    successful: bool
    actual_collected_sanction: Fraction
    executed_removal: bool
    operation_spent: Fraction
    ruler_assets_after: Fraction
    executor_budget_after: Fraction
    office_controller: str


def _check_ruler(action):
    if action not in RULER_ACTIONS:
        raise ValueError(f'Unknown ruler action: {action!r}')


def available_executor_actions(game: EnforcementGame) -> tuple[ExecutorAction, ...]:
    # Seizure proceeds cannot finance an operation in advance.
    return (('stand_down', 'execute_order', 'capture_office') if game.executor_budget >= game.operation_cost
            else ('stand_down',))


def terminal_outcome(game: EnforcementGame, ruler_action: RulerAction,
                     executor_action: ExecutorAction) -> Outcome:
    _check_ruler(ruler_action)
    if executor_action not in available_executor_actions(game):
        raise ValueError(f'Unknown or unaffordable executor action: {executor_action!r}')
    attempted = executor_action != 'stand_down'
    affordable = game.executor_budget >= game.operation_cost
    force_sufficient = game.executor_force > game.ruler_force
    successful = attempted and affordable and force_sufficient
    collected = min(game.seized_amount, game.ruler_assets) if successful else Fraction(0)
    spent = game.operation_cost if attempted else Fraction(0)
    value = (game.enforce_value_after_comply if ruler_action == 'comply'
             else game.enforce_value_after_harm)
    if executor_action == 'capture_office':
        value += game.executor_office_value + (game.capture_value_after_comply
                 if ruler_action == 'comply' else game.capture_value_after_harm)
    controller = ('incumbent' if not successful else
                  'executor' if executor_action == 'capture_office' else 'designated_successor')
    return Outcome(
        ruler_payoff=(game.harm_gain if ruler_action == 'harm' else Fraction(0))
                     + (Fraction(0) if successful else game.office_value) - collected,
        executor_payoff=collected - spent + (value if successful else Fraction(0)),
        attempted=attempted, affordable=affordable, force_sufficient=force_sufficient,
        successful=successful, actual_collected_sanction=collected,
        executed_removal=successful, operation_spent=spent,
        ruler_assets_after=game.ruler_assets-collected,
        executor_budget_after=game.executor_budget-spent+collected, office_controller=controller)


def executor_plans(game: EnforcementGame) -> tuple[ExecutorPlan, ...]:
    return tuple(ExecutorPlan(a, b) for a, b in product(available_executor_actions(game), repeat=2))


def profiles(game: EnforcementGame) -> tuple[StrategyProfile, ...]:
    return tuple(StrategyProfile(a, p) for a, p in product(RULER_ACTIONS, executor_plans(game)))


def profile_outcome(game: EnforcementGame, profile: StrategyProfile) -> Outcome:
    return terminal_outcome(game, profile.ruler, profile.executor_plan.action(profile.ruler))


def executor_best_responses(game: EnforcementGame, ruler_action: RulerAction) -> tuple[ExecutorAction, ...]:
    actions = available_executor_actions(game)
    best = max(terminal_outcome(game, ruler_action, a).executor_payoff for a in actions)
    return tuple(a for a in actions if terminal_outcome(game, ruler_action, a).executor_payoff == best)


def ruler_best_responses(game: EnforcementGame, plan: ExecutorPlan) -> tuple[RulerAction, ...]:
    if plan not in executor_plans(game):
        raise ValueError('Infeasible executor plan')
    best = max(terminal_outcome(game, a, plan.action(a)).ruler_payoff for a in RULER_ACTIONS)
    return tuple(a for a in RULER_ACTIONS
                 if terminal_outcome(game, a, plan.action(a)).ruler_payoff == best)


def enumerate_pure_nash(game: EnforcementGame) -> tuple[StrategyProfile, ...]:
    """Exhaustive normal-form unilateral deviations, including all tied profiles."""
    result = []
    for profile in profiles(game):
        actual = profile_outcome(game, profile)
        ruler_ok = all(actual.ruler_payoff >= terminal_outcome(game, a, profile.executor_plan.action(a)).ruler_payoff
                       for a in RULER_ACTIONS)
        executor_ok = all(actual.executor_payoff >= terminal_outcome(game, profile.ruler, p.action(profile.ruler)).executor_payoff
                          for p in executor_plans(game))
        if ruler_ok and executor_ok:
            result.append(profile)
    return tuple(result)


def solve_subgame_perfect(game: EnforcementGame) -> tuple[StrategyProfile, ...]:
    """Backward induction, checking both executor histories without tie selection."""
    return tuple(StrategyProfile(a, plan)
                 for plan in executor_plans(game)
                 if all(plan.action(h) in executor_best_responses(game, h) for h in RULER_ACTIONS)
                 for a in ruler_best_responses(game, plan))
