"""Signed, already-discounted owner-return environments for exact strategy revision.

No empirical identification of the payoff-to-reproduction mapping is asserted.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from .institutional_stationarity import transitions, stationary, fixation
from .empirical_exit_game import _jsonable

INPUT_BITS = 1024
RESULT_BITS = 12000  # below Python's default 4300 decimal digit conversion limit
MAX_N = 4


def exact(value, name):
    if type(value) not in (int, F):
        raise ValueError(f'{name} requires an exact integer or Fraction')
    value = F(value)
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > INPUT_BITS:
        raise ValueError(f'{name} exceeds input bit budget')
    return value


@dataclass(frozen=True)
class DirectPVGame:
    """Matrix-compatible adapter; exit_loss_pv is signed and never discounted again."""
    exit_loss_pv: F
    g: F = F(1)
    L: F = F(10)
    B: F = F(1)
    S: F = F(0)
    fitness_offset: F = F(20)

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            object.__setattr__(self, name, exact(getattr(self, name), name))
        if min(self.g, self.B, self.S) < 0:
            raise ValueError('gain, honor benefit and sanction must be nonnegative')
        if min(v + self.fitness_offset for row in self.matrix for v in row) <= 0:
            raise ValueError('fixed affine offset must make every payoff strictly positive')

    @property
    def matrix(self):
        return ((self.L, self.L+self.B),
                (self.L+self.g-self.S-self.exit_loss_pv, self.L+self.g-self.S))


def _check_results(value):
    if isinstance(value, F):
        if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > RESULT_BITS:
            raise ValueError('exact result exceeds serialization bit budget')
    elif isinstance(value, dict):
        for item in value.values(): _check_results(item)
    elif isinstance(value, (tuple, list)):
        for item in value: _check_results(item)


def revision_assessment(game, *, n=4, mutation=F(1,100)):
    if type(game) is not DirectPVGame:
        raise ValueError('requires validated DirectPVGame')
    if type(n) is not int or not 2 <= n <= MAX_N:
        raise ValueError('bounded exact revision requires integer N in [2,4]')
    mu = exact(mutation, 'mutation')
    if not 0 < mu < 1:
        raise ValueError('stationary assessment requires mutation strictly between zero and one')
    rows = transitions(game,n,mu)
    pi = stationary(game,n,mu)
    fix = fixation(game,n)
    result = dict(N=n, mutation=mu, parameters=vars(game), payoff_matrix=game.matrix,
                  transition_rows_down_stay_up=rows, stationary=pi,
                  mean_honor_strategy_fraction=sum(F(i,n)*p for i,p in enumerate(pi)),
                  zero_mutation_fixation_H=fix)
    _check_results(result)  # before decimal string construction; never disable integer limits
    return _jsonable(result)
