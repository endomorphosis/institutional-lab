"""Exact bounded simultaneous security-coalition game, not a society equilibrium.

After each observed ruler action, 2--3 existing security actors simultaneously
refuse, support a designated installation, or support one declared captor.
Outcome utility is noncash and accrues even to nonparticipants: cooperation is
never imposed. Personal costs are paid up front even on failure; there are no
seizures, credit, pooled resources, side payments, or binding future promises.
A bloc wins only with strictly more force than incumbent plus rival bloc.
This additive contest resolver and preferences are synthetic primitives.

All PURE continuation Nash equilibria and complete-plan Nash/SPE are enumerated.
Empty pure solution sets do not imply no mixed equilibrium. Joint-deviation
checks concern strong Nash only, not recursive coalition-proofness or ESS.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product

from .enforcement_game import _exact, _check_ruler, RULER_ACTIONS

ACTIONS = ('stand_down', 'support_order', 'support_capture')


@dataclass(frozen=True)
class SecurityActor:
    actor_id: int
    budget: Fraction
    force: Fraction
    operation_cost: Fraction
    lawful_value_after_comply: Fraction = Fraction(0)
    lawful_value_after_harm: Fraction = Fraction(0)
    capture_value_after_comply: Fraction = Fraction(0)
    capture_value_after_harm: Fraction = Fraction(0)
    available: bool = True

    def __post_init__(self):
        if type(self.actor_id) is not int or self.actor_id < 0:
            raise ValueError('actor_id must be a nonnegative integer')
        if type(self.available) is not bool:
            raise TypeError('available must be bool')
        for name in ('budget', 'force', 'operation_cost', 'lawful_value_after_comply',
                     'lawful_value_after_harm', 'capture_value_after_comply', 'capture_value_after_harm'):
            object.__setattr__(self, name, _exact(getattr(self, name)))
        if min(self.budget, self.force, self.operation_cost) < 0:
            raise ValueError('physical inputs must be nonnegative')


@dataclass(frozen=True)
class CoalitionEnforcementGame:
    actors: tuple[SecurityActor, ...]
    ruler_force: Fraction
    capture_candidate: int
    harm_gain: Fraction = Fraction(0)
    office_value: Fraction = Fraction(0)
    lawful_available: bool = True
    capture_available: bool = True

    def __post_init__(self):
        object.__setattr__(self, 'actors', tuple(self.actors))
        if not 2 <= len(self.actors) <= 3 or not all(isinstance(a, SecurityActor) for a in self.actors):
            raise ValueError('exactly 2--3 SecurityActor instances required')
        ids = [a.actor_id for a in self.actors]
        if len(set(ids)) != len(ids):
            raise ValueError('security actors must be distinct')
        if type(self.capture_candidate) is not int or self.capture_candidate not in ids:
            raise ValueError('capture candidate must be a security actor')
        for name in ('ruler_force', 'harm_gain', 'office_value'):
            object.__setattr__(self, name, _exact(getattr(self, name)))
            if getattr(self, name) < 0:
                raise ValueError(f'{name} must be nonnegative')
        if type(self.lawful_available) is not bool or type(self.capture_available) is not bool:
            raise TypeError('availability flags must be bool')


@dataclass(frozen=True)
class CoalitionPlan:
    after_comply: tuple[str, ...]
    after_harm: tuple[str, ...]

    def action(self, history):
        _check_ruler(history)
        return self.after_comply if history == 'comply' else self.after_harm


@dataclass(frozen=True)
class StrategyProfile:
    ruler: str
    plan: CoalitionPlan


@dataclass(frozen=True)
class Outcome:
    controller: str
    operation_spent: tuple[Fraction, ...]
    actor_payoffs: tuple[Fraction, ...]
    actor_budgets_after: tuple[Fraction, ...]
    lawful_force: Fraction
    capture_force: Fraction
    successful: bool
    ruler_payoff: Fraction
    total_operation_spent: Fraction


@dataclass(frozen=True)
class CoalitionDeviation:
    members: tuple[int, ...]  # actor IDs, not vector indices
    actions: tuple[str, ...]


def available_actor_actions(game, index):
    actor = game.actors[index]
    if not actor.available or actor.budget < actor.operation_cost:
        return ('stand_down',)
    return tuple(a for a in ACTIONS if a == 'stand_down' or
                 (a == 'support_order' and game.lawful_available) or
                 (a == 'support_capture' and game.capture_available))


def continuation_profiles(game):
    return tuple(product(*(available_actor_actions(game, i) for i in range(len(game.actors)))))


def _check_actions(game, actions):
    if len(actions) != len(game.actors) or any(a not in available_actor_actions(game, i)
                                               for i, a in enumerate(actions)):
        raise ValueError('Unknown, unavailable, or unaffordable action profile')


def terminal_outcome(game, history, actions):
    _check_ruler(history)
    _check_actions(game, actions)
    lawful = sum((a.force for a, act in zip(game.actors, actions) if act == 'support_order'), Fraction(0))
    capture = sum((a.force for a, act in zip(game.actors, actions) if act == 'support_capture'), Fraction(0))
    nominee_supports = any(a.actor_id == game.capture_candidate and act == 'support_capture'
                           for a, act in zip(game.actors, actions))
    controller = ('lawful' if lawful > game.ruler_force + capture else
                  'capture' if nominee_supports and capture > game.ruler_force + lawful else 'incumbent')
    costs = tuple(a.operation_cost if act != 'stand_down' else Fraction(0)
                  for a, act in zip(game.actors, actions))
    values = tuple(Fraction(0) if controller == 'incumbent' else
                   getattr(a, f'{controller}_value_after_{history}') for a in game.actors)
    return Outcome(controller, costs, tuple(v-c for v, c in zip(values, costs)),
                   tuple(a.budget-c for a, c in zip(game.actors, costs)), lawful, capture,
                   controller != 'incumbent',
                   (game.harm_gain if history == 'harm' else Fraction(0)) +
                   (game.office_value if controller == 'incumbent' else Fraction(0)), sum(costs, Fraction(0)))


def _tables(game):
    return {h: {p: terminal_outcome(game, h, p) for p in continuation_profiles(game)} for h in RULER_ACTIONS}


def _nash_from_table(game, table):
    return tuple(p for p, out in table.items() if all(
        out.actor_payoffs[i] >= table[p[:i]+(a,)+p[i+1:]].actor_payoffs[i]
        for i in range(len(game.actors)) for a in available_actor_actions(game, i)))


def continuation_nash(game, history):
    _check_ruler(history)
    return _nash_from_table(game, {p: terminal_outcome(game, history, p) for p in continuation_profiles(game)})


def profiles(game):
    return tuple(StrategyProfile(h, CoalitionPlan(c, d)) for c, d in product(continuation_profiles(game), repeat=2)
                 for h in RULER_ACTIONS)


def profile_outcome(game, profile):
    _check_actions(game, profile.plan.after_comply)
    _check_actions(game, profile.plan.after_harm)
    return terminal_outcome(game, profile.ruler, profile.plan.action(profile.ruler))


def _solutions(game, require_all_histories):
    tables = _tables(game)
    ne = {h: set(_nash_from_table(game, tables[h])) for h in RULER_ACTIONS}
    continuations = tuple(tables['comply'])
    result = []
    for c, d in product(continuations, repeat=2):
        plan = CoalitionPlan(c, d)
        if require_all_histories and not (c in ne['comply'] and d in ne['harm']):
            continue
        for h in RULER_ACTIONS:
            if plan.action(h) in ne[h] and all(
                tables[h][plan.action(h)].ruler_payoff >= tables[k][plan.action(k)].ruler_payoff
                for k in RULER_ACTIONS):
                result.append(StrategyProfile(h, plan))
    return tuple(result)


def enumerate_pure_nash(game):
    """Complete contingent-plan normal form; off-path actors need not optimize."""
    return _solutions(game, False)


def solve_subgame_perfect(game):
    """All pairs of simultaneous continuation NE, followed by ruler best responses."""
    return _solutions(game, True)


def profitable_coalition_deviations(game, history, actions):
    """Joint feasible changes strictly improving EVERY coalition member.

    No transfers or commitments are added. Absence certifies strong Nash in this
    one continuation only, not coalition-proof equilibrium or evolutionary stability.
    """
    actions = tuple(actions)
    actual = terminal_outcome(game, history, actions)
    result = []
    for size in range(1, len(game.actors)+1):
        for members in combinations(range(len(game.actors)), size):
            for moves in product(*(available_actor_actions(game, i) for i in members)):
                changed = list(actions)
                for i, a in zip(members, moves):
                    changed[i] = a
                changed = tuple(changed)
                out = terminal_outcome(game, history, changed)
                if all(out.actor_payoffs[i] > actual.actor_payoffs[i] for i in members):
                    result.append(CoalitionDeviation(tuple(game.actors[i].actor_id for i in members), changed))
    return tuple(result)
