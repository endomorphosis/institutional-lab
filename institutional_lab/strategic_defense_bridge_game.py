"""History-conditioned adapter for personal incumbent defense in world replay.

Both incumbent and guards choose simultaneously. This does not solve the
incumbent's preceding harm choice or any future-world continuation value.
"""
from dataclasses import dataclass
from fractions import Fraction
from .coalition_enforcement_game import SecurityActor, CoalitionEnforcementGame, Outcome as CoalitionOutcome
from .strategic_defense_game import Guard, Incumbent, MobilizationGame, Profile
from . import strategic_defense_game as defense


@dataclass(frozen=True)
class DefenseCoalitionGame:
    actors: tuple[SecurityActor, ...]
    incumbent: Incumbent
    capture_candidate: int
    lawful_available: bool = True

    def __post_init__(self):
        checked = CoalitionEnforcementGame(self.actors, 0, self.capture_candidate,
                                           lawful_available=self.lawful_available)
        object.__setattr__(self, 'actors', checked.actors)
        if not isinstance(self.incumbent, Incumbent):
            raise TypeError('incumbent must be an Incumbent')

    @property
    def ruler_force(self):
        return self.incumbent.force if self.incumbent.available else Fraction(0)


@dataclass(frozen=True)
class Outcome(CoalitionOutcome):
    incumbent_spent: Fraction
    incumbent_budget_after: Fraction
    incumbent_force: Fraction


def mobilization_game(game, history):
    if history not in ('comply', 'harm'):
        raise ValueError('unknown observed history')
    return MobilizationGame(tuple(Guard(a.actor_id, a.force, a.operation_cost,
        a.budget, getattr(a, 'lawful_value_after_' + history),
        getattr(a, 'capture_value_after_' + history), a.available) for a in game.actors),
        game.incumbent, game.capture_candidate, game.lawful_available)


def continuation_nash(game, history):
    return tuple((p.incumbent,) + p.guards for p in
                 defense.continuation_nash(mobilization_game(game, history)))


def terminal_outcome(game, history, profile):
    if not isinstance(profile, (list, tuple)) or len(profile) != len(game.actors) + 1:
        raise ValueError('profile must contain incumbent then all guards')
    out = defense.terminal_outcome(mobilization_game(game, history), Profile(profile[0], profile[1:]))
    return Outcome(out.controller, out.guard_spent, out.guard_payoffs,
        out.guard_budgets_after, out.lawful_force, out.capture_force,
        out.controller != 'incumbent', out.incumbent_payoff,
        out.total_operation_spent, out.incumbent_spent,
        out.incumbent_budget_after, out.incumbent_force)
