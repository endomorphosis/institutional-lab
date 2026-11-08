"""Exact one-shot simultaneous security game, not dynamic SPE or ESS."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

GUARD_ACTIONS = ('stand_down', 'support_order', 'support_capture')
INCUMBENT_ACTIONS = ('stand_down', 'mobilize')


def _convert(instance, names, nonnegative):
    for name in names:
        value = getattr(instance, name)
        if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
            raise TypeError('Use int, rational string, or Fraction; no floats/bools')
        object.__setattr__(instance, name, Fraction(value))
    if any(getattr(instance, name) < 0 for name in nonnegative):
        raise ValueError('Physical inputs and office value must be nonnegative')


@dataclass(frozen=True)
class Guard:
    actor_id: int
    force: Fraction
    operation_cost: Fraction
    budget: Fraction
    lawful_value: Fraction
    capture_value: Fraction
    available: bool = True

    def __post_init__(self):
        if type(self.actor_id) is not int or self.actor_id < 0:
            raise ValueError('actor_id must be a nonnegative integer')
        if type(self.available) is not bool:
            raise TypeError('available must be bool')
        _convert(self, ('force', 'operation_cost', 'budget', 'lawful_value', 'capture_value'),
                 ('force', 'operation_cost', 'budget'))


@dataclass(frozen=True)
class Incumbent:
    force: Fraction
    mobilization_cost: Fraction
    budget: Fraction
    office_value: Fraction
    available: bool = True

    def __post_init__(self):
        if type(self.available) is not bool:
            raise TypeError('available must be bool')
        names = ('force', 'mobilization_cost', 'budget', 'office_value')
        _convert(self, names, names)


@dataclass(frozen=True)
class MobilizationGame:
    guards: tuple[Guard, ...]
    incumbent: Incumbent
    capture_candidate: int
    lawful_available: bool = True

    def __post_init__(self):
        if type(self.lawful_available) is not bool:
            raise TypeError('lawful_available must be bool')
        object.__setattr__(self, 'guards', tuple(self.guards))
        if not 2 <= len(self.guards) <= 3 or not all(isinstance(g, Guard) for g in self.guards):
            raise ValueError('Exactly 2--3 Guard instances required')
        if not isinstance(self.incumbent, Incumbent):
            raise TypeError('incumbent must be an Incumbent')
        ids = tuple(g.actor_id for g in self.guards)
        if len(set(ids)) != len(ids):
            raise ValueError('Guard IDs must be distinct')
        if type(self.capture_candidate) is not int or self.capture_candidate not in ids:
            raise ValueError('capture_candidate must be a guard ID')


@dataclass(frozen=True)
class Profile:
    incumbent: str
    guards: tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(self, 'guards', tuple(self.guards))


@dataclass(frozen=True)
class Outcome:
    controller: str
    incumbent_force: Fraction
    lawful_force: Fraction
    capture_force: Fraction
    incumbent_spent: Fraction
    guard_spent: tuple[Fraction, ...]
    incumbent_budget_after: Fraction
    guard_budgets_after: tuple[Fraction, ...]
    incumbent_payoff: Fraction
    guard_payoffs: tuple[Fraction, ...]

    @property
    def total_operation_spent(self):
        return self.incumbent_spent + sum(self.guard_spent, Fraction(0))


@dataclass(frozen=True)
class Deviation:
    """Strictly profitable unilateral deviation; None identifies incumbent."""
    guard_id: int | None
    profile: Profile
    gain: Fraction


def incumbent_actions(game):
    return INCUMBENT_ACTIONS if game.incumbent.available and game.incumbent.budget >= game.incumbent.mobilization_cost else ('stand_down',)


def guard_actions(game, index):
    guard = game.guards[index]
    if not guard.available or guard.budget < guard.operation_cost:
        return ('stand_down',)
    return tuple(a for a in GUARD_ACTIONS if a != 'support_order' or game.lawful_available)


def continuation_profiles(game):
    return tuple(Profile(r, g) for r in incumbent_actions(game)
                 for g in product(*(guard_actions(game, i) for i in range(len(game.guards)))))


def terminal_outcome(game, profile):
    if not isinstance(profile, Profile):
        raise TypeError('profile must be a Profile')
    if (profile.incumbent not in incumbent_actions(game) or len(profile.guards) != len(game.guards)
            or any(a not in guard_actions(game, i) for i, a in enumerate(profile.guards))):
        raise ValueError('Unknown, unavailable, or unaffordable action profile')
    zero = Fraction(0)
    active = profile.incumbent == 'mobilize'
    defense = game.incumbent.force if active else zero
    lawful = sum((g.force for g, a in zip(game.guards, profile.guards) if a == 'support_order'), zero)
    capture = sum((g.force for g, a in zip(game.guards, profile.guards) if a == 'support_capture'), zero)
    nominee = any(g.actor_id == game.capture_candidate and a == 'support_capture'
                  for g, a in zip(game.guards, profile.guards))
    controller = ('lawful' if lawful > defense + capture else
                  'capture' if nominee and capture > defense + lawful else 'incumbent')
    ruler_cost = game.incumbent.mobilization_cost if active else zero
    costs = tuple(g.operation_cost if a != 'stand_down' else zero
                  for g, a in zip(game.guards, profile.guards))
    values = tuple(zero if controller == 'incumbent' else getattr(g, controller + '_value')
                   for g in game.guards)
    return Outcome(controller, defense, lawful, capture, ruler_cost, costs,
                   game.incumbent.budget - ruler_cost,
                   tuple(g.budget - c for g, c in zip(game.guards, costs)),
                   (game.incumbent.office_value if controller == 'incumbent' else zero) - ruler_cost,
                   tuple(v - c for v, c in zip(values, costs)))


def profitable_unilateral_deviations(game, profile):
    """Hold all opponents' actions fixed, including incumbent defense choice."""
    actual = terminal_outcome(game, profile)
    result = []
    for action in incumbent_actions(game):
        changed = Profile(action, profile.guards)
        gain = terminal_outcome(game, changed).incumbent_payoff - actual.incumbent_payoff
        if gain > 0:
            result.append(Deviation(None, changed, gain))
    for i, guard in enumerate(game.guards):
        for action in guard_actions(game, i):
            changed = Profile(profile.incumbent, profile.guards[:i] + (action,) + profile.guards[i+1:])
            gain = terminal_outcome(game, changed).guard_payoffs[i] - actual.guard_payoffs[i]
            if gain > 0:
                result.append(Deviation(guard.actor_id, changed, gain))
    return tuple(result)


def continuation_nash(game):
    """All pure continuation NE, retaining ties; () means no PURE equilibrium."""
    return tuple(p for p in continuation_profiles(game) if not profitable_unilateral_deviations(game, p))
