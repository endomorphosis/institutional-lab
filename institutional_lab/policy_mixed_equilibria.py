"""Exact independent mixed Nash sets for two rulers with policies R and X.

Support cells retain degenerate equilibrium continua instead of selecting a
point. Mixing assumes expected cardinal utility and is not observed frequency.
"""
from fractions import Fraction
from itertools import product

from .bilateral_policy_competition import evaluate_bilateral_competition, _exact, RESULT_BITS
from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/two-policy-nash-set/v1'
PROFILES = ('RR', 'RX', 'XR', 'XX')
SUPPORTS = ('R', 'X', 'RX')


def _bounded(value):
    return _exact(value, 'payoff or equilibrium arithmetic', RESULT_BITS)


def _domain(support):
    if support == 'R':
        return (Fraction(0), Fraction(0), True, True)
    if support == 'X':
        return (Fraction(1), Fraction(1), True, True)
    return (Fraction(0), Fraction(1), False, False)


def _intersect(left, right):
    low, high = max(left[0], right[0]), min(left[1], right[1])
    low_closed = all(low != x[0] or x[2] for x in (left, right))
    high_closed = all(high != x[1] or x[3] for x in (left, right))
    if low > high or (low == high and not (low_closed and high_closed)):
        return None
    return low, high, low_closed, high_closed


def _best_response_region(at_zero, at_one, support):
    """Opponent's X probabilities that make this exact support optimal."""
    slope = _bounded(at_one - at_zero)
    unit = (Fraction(0), Fraction(1), True, True)
    if slope == 0:
        permitted = (at_zero <= 0 if support == 'R' else
                     at_zero >= 0 if support == 'X' else at_zero == 0)
        return unit if permitted else None
    root = _bounded(-at_zero / slope)
    if support == 'RX':
        return _intersect(unit, (root, root, True, True))
    # R needs delta <= 0; X needs delta >= 0. Indifference is allowed.
    below = (slope > 0) == (support == 'R')
    half = (Fraction(0), root, True, True) if below else (root, Fraction(1), True, True)
    return _intersect(unit, half)


def _interval_json(interval):
    return dict(lower=interval[0], upper=interval[1],
                lower_closed=interval[2], upper_closed=interval[3])


def solve_two_policy_game(payoffs):
    """Return the complete Nash set as disjoint products of exact intervals.

    ``payoffs`` maps exactly RR, RX, XR, XX to two cardinal owner utilities.
    Only int/Fraction values are accepted. Inputs and arithmetic are bounded
    to 8,192 numerator/denominator bits; overflow raises ValueError. Probability
    coordinates are Pr(owner 0 chooses X), Pr(owner 1 chooses X), independently.
    """
    if type(payoffs) is not dict or set(payoffs) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX payoff mapping required')
    values = {}
    for profile in PROFILES:
        row = payoffs[profile]
        if type(row) not in (list, tuple) or len(row) != 2:
            raise ValueError('each profile requires two owner payoffs')
        values[profile] = tuple(_bounded(x) for x in row)
    # Delta is utility(X) - utility(R), as a function of the OTHER ruler's mix.
    deltas = (
        (_bounded(values['XR'][0]-values['RR'][0]),
         _bounded(values['XX'][0]-values['RX'][0])),
        (_bounded(values['RX'][1]-values['RR'][1]),
         _bounded(values['XX'][1]-values['XR'][1])))
    cells, pure = [], []
    for supports in product(SUPPORTS, repeat=2):
        required = tuple(_best_response_region(*deltas[i], supports[i]) for i in (0, 1))
        if any(r is None for r in required):
            continue
        intervals = tuple(_intersect(_domain(supports[i]), required[1-i]) for i in (0, 1))
        if any(r is None for r in intervals):
            continue
        dimension = sum(r[0] != r[1] for r in intervals)
        cell = dict(supports=[list(s) for s in supports],
                    extraction_probability_intervals=[_interval_json(r) for r in intervals],
                    dimension=dimension)
        if dimension == 0:
            p, q = (r[0] for r in intervals)
            weights = tuple(_bounded(x) for x in ((1-p)*(1-q), (1-p)*q, p*(1-q), p*q))
            expected = []
            for i in (0, 1):
                total = Fraction(0)
                for profile, weight in zip(PROFILES, weights):
                    term = _bounded(values[profile][i]*weight)
                    total = _bounded(total+term)
                expected.append(total)
            cell['point_outcome'] = dict(extraction_probabilities=(p, q),
                profile_probabilities=dict(zip(PROFILES, weights)), expected_owner_payoffs=expected)
        cells.append(cell)
        if all(len(s) == 1 for s in supports):
            pure.append(''.join(supports))
    # Every finite two-player game has a Nash equilibrium. This is a runtime
    # invariant of this implementation, not a new formal proof of existence.
    if not cells:
        raise RuntimeError('support enumeration unexpectedly produced an empty Nash set')
    return _jsonable(dict(schema=SCHEMA, payoffs=values, payoff_sha256=_hash(values),
        deviation_endpoints=[dict(against_R=x[0], against_X=x[1]) for x in deltas],
        equilibrium_cells=cells, pure_nash_profiles=pure,
        has_continuum=any(c['dimension'] > 0 for c in cells),
        representation='Union of disjoint Cartesian support cells; endpoints have explicit inclusion flags.',
        assumptions=[
            'Two simultaneous policies R or X, independent ruler randomization and expected cardinal utility.',
            'Residents observe realized policies before the bilateral movement continuation, if that model supplies the payoffs.'],
        limitations=[
            'All pure and mixed Nash equilibria are represented; no selection, coordination, correlated equilibrium, dynamic stability or ESS is established.',
            'Positive-dimensional cells are continua, not single equilibria. Cell counts and mixing probabilities are not empirical frequencies or uncertainty intervals.',
            'Exact Python arithmetic is not a Lean theorem, empirical evidence, causal institutional ranking or integrated-engine refinement.'],
        whole_society_validated=False))


def evaluate_bilateral_mixed_competition(residents, *, admission_slots,
                                         extraction_gains, exposures=(1, 1),
                                         policy_biases=(0, 0)):
    """Solve mixed ruler policies after the unchanged bilateral continuation."""
    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases)
    payoffs = {p: tuple(Fraction(x) for x in continuation['outcomes'][p]['owner_payoffs'])
               for p in PROFILES}
    nash_set = solve_two_policy_game(payoffs)
    if nash_set['pure_nash_profiles'] != continuation['pure_nash_profiles']:
        raise RuntimeError('mixed and continuation pure equilibrium sets disagree')
    return dict(schema='institutional-lab/bilateral-mixed-policy-competition/v1',
                continuation=continuation, nash_set=nash_set,
                empirical_data_used=False, preferences_estimated=False,
                whole_society_validated=False)
