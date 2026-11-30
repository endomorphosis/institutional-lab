"""Exact correlated policy recommendations for two rulers with R/X actions.

All extreme distributions are retained; their convex hull is the equilibrium
set. A trusted private recommendation device is assumed, not implemented.
"""
from fractions import Fraction
from itertools import combinations

from .bilateral_policy_competition import evaluate_bilateral_competition, _exact, RESULT_BITS
from .empirical_exit_game import _hash, _jsonable

SCHEMA = 'institutional-lab/correlated-policy-set/v1'
PROFILES = ('RR', 'RX', 'XR', 'XX')


def _bounded(value):
    return _exact(value, 'correlated payoff or arithmetic', RESULT_BITS)


def _dot(left, right):
    total = Fraction(0)
    for a, b in zip(left, right):
        total = _bounded(total + _bounded(a*b))
    return total


def _unique_solution(rows):
    """Solve four augmented equations; dependent systems are not vertices."""
    matrix = [list(row) for row in rows]
    for column in range(4):
        pivot = next((i for i in range(column, 4) if matrix[i][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        divisor = matrix[column][column]
        matrix[column] = [_bounded(x/divisor) for x in matrix[column]]
        for i in range(4):
            if i != column and matrix[i][column]:
                factor = matrix[i][column]
                matrix[i] = [_bounded(a - _bounded(factor*b))
                             for a, b in zip(matrix[i], matrix[column])]
    return tuple(row[4] for row in matrix)


def _range(values):
    lower, upper = min(values), max(values)
    return dict(minimum=lower, maximum=upper,
                minimizing_vertex_indices=[i for i, x in enumerate(values) if x == lower],
                maximizing_vertex_indices=[i for i, x in enumerate(values) if x == upper])


def _normalize_payoffs(payoffs):
    if type(payoffs) is not dict or set(payoffs) != set(PROFILES):
        raise ValueError('exact RR, RX, XR, XX payoff mapping required')
    values = {}
    for profile in PROFILES:
        row = payoffs[profile]
        if type(row) not in (list, tuple) or len(row) != 2:
            raise ValueError('each profile requires two owner payoffs')
        values[profile] = tuple(_bounded(x) for x in row)
    return values


def _probability_constraints():
    return [(p+'_nonnegative', tuple(Fraction(q == p) for q in PROFILES))
            for p in PROFILES]


def _obedience_constraints(values):
    for owner in (0, 1):
        for recommended in ('R', 'X'):
            coefficients = []
            for profile in PROFILES:
                if profile[owner] != recommended:
                    coefficients.append(Fraction(0))
                    continue
                alternate = list(profile)
                alternate[owner] = 'X' if recommended == 'R' else 'R'
                coefficients.append(_bounded(values[profile][owner]
                                             - values[''.join(alternate)][owner]))
            yield owner, recommended, tuple(coefficients)


def _vertices(constraints):
    candidates = set()
    for active in combinations(constraints, 3):
        rows = [(Fraction(1),)*5] + [coefficients+(Fraction(0),) for _, coefficients in active]
        point = _unique_solution(rows)
        if point is not None and all(_dot(coefficients, point) >= 0 for _, coefficients in constraints):
            candidates.add(point)
    return sorted(candidates)


def solve_correlated_policy_game(payoffs):
    """Enumerate the full CE polytope as the convex hull of exact vertices.

    A mediator draws RR/RX/XR/XX, privately recommends each ruler's own action,
    and rulers may deviate after seeing only their own recommendation. This is
    recommendation-contingent correlated equilibrium. For this two-action game,
    the coarse-CE inequalities happen to coincide. Only int/Fraction
    payoffs are accepted, with an 8,192-bit input/intermediate arithmetic budget.
    """
    values = _normalize_payoffs(payoffs)
    constraints = _probability_constraints() + [
        (f'owner_{i}_obey_{a}', gains) for i, a, gains in _obedience_constraints(values)]
    candidates = _vertices(constraints)
    if not candidates:
        raise RuntimeError('vertex enumeration unexpectedly produced an empty CE set')
    vertices = []
    for point in candidates:
        slacks = {name: _dot(coefficients, point) for name, coefficients in constraints}
        expected = [_dot(point, [values[p][i] for p in PROFILES]) for i in (0, 1)]
        vertices.append(dict(profile_probabilities=dict(zip(PROFILES, point)),
            expected_owner_payoffs=expected,
            obedience_slacks={name: slacks[name] for name, _ in constraints[4:]},
            binding_constraints=[name for name, _ in constraints if slacks[name] == 0],
            is_independent_distribution=(_bounded(point[0]*point[3]) == _bounded(point[1]*point[2]))))
    return _jsonable(dict(schema=SCHEMA, payoffs=values, payoff_sha256=_hash(values),
        profile_order=PROFILES,
        constraints=[dict(name=name, coefficients=dict(zip(PROFILES, coefficients)),
                          relation='>=', right_hand_side=Fraction(0)) for name, coefficients in constraints],
        normalization='Profile probabilities sum to one.', vertices=vertices,
        owner_payoff_ranges=[_range([v['expected_owner_payoffs'][i] for v in vertices]) for i in (0, 1)],
        has_continuum=len(vertices) > 1,
        representation='The full correlated-equilibrium set is the convex hull of all listed vertices, not just the vertices.',
        assumptions=[
            'An exogenous trusted device draws a joint policy profile and privately recommends only each ruler\'s own action.',
            'Rulers know the distribution, maximize expected cardinal utility and can condition deviations on their own recommendation; zero-probability recommendations impose no conditional requirement.',
            'Residents observe realized policies before the unchanged bilateral movement continuation, when that model supplies the payoffs.'],
        limitations=[
            'A mediator and its information structure are assumed, not implemented, paid for, enforced, empirically identified or selected.',
            'Public revelation of the full profile before ruler choices, repeated play, coalitional deviation and renegotiation define different games. Coarse CE has the same inequalities for exactly two actions per ruler, despite its different information timing.',
            'Vertex counts are not equilibrium counts or likelihoods. Ranges describe all feasible recommendations, not statistical uncertainty; different individual extrema need not occur together.',
            'No equilibrium selection, dynamic stability, ESS, empirical evidence, causal institutional ranking, Lean theorem or integrated-engine refinement is established.'],
        whole_society_validated=False))


def evaluate_bilateral_correlated_competition(residents, *, admission_slots,
                                              extraction_gains, exposures=(1, 1),
                                              policy_biases=(0, 0)):
    """Retain resident continuation and individual ranges over all ruler CEs."""
    continuation = evaluate_bilateral_competition(residents,
        admission_slots=admission_slots, extraction_gains=extraction_gains,
        exposures=exposures, policy_biases=policy_biases)
    payoffs = {p: tuple(Fraction(x) for x in continuation['outcomes'][p]['owner_payoffs'])
               for p in PROFILES}
    equilibrium = solve_correlated_policy_game(payoffs)
    labels = sorted(continuation['outcomes']['RR']['resident_net_utilities'])
    resident_values = []
    for vertex in equilibrium['vertices']:
        weights = [Fraction(vertex['profile_probabilities'][p]) for p in PROFILES]
        resident_values.append({label: _dot(weights,
            [Fraction(continuation['outcomes'][p]['resident_net_utilities'][label]) for p in PROFILES])
            for label in labels})
    return _jsonable(dict(schema='institutional-lab/bilateral-correlated-policy-competition/v1',
        continuation=continuation, correlated_set=equilibrium,
        vertex_resident_expected_net_utilities=resident_values,
        resident_expected_net_utility_ranges={label: _range([v[label] for v in resident_values]) for label in labels},
        resident_utility_scope='Each resident has their own stipulated cardinal expected-utility scale; utilities are not summed or compared between people. Resident behavior is the unchanged continuation, not a strategic recommendation game.',
        empirical_data_used=False, preferences_estimated=False, equilibrium_selected=False,
        whole_society_validated=False))
