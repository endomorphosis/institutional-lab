"""Enumerate nominal destination-order assumptions, not all possible couplings."""
from fractions import Fraction as F
from itertools import permutations
from .common_shock_moments import survivor_count_moments
from .empirical_exit_game import _jsonable


def quantile_order_sensitivity(counts, matrix):
    baseline = survivor_count_moments(counts, matrix)  # validates before indexing
    cases = {}
    for order in permutations(range(3)):
        result = survivor_count_moments(counts, tuple(tuple(row[j] for j in order) for row in matrix))
        inverse = tuple(order.index(j) for j in range(3))
        mean = [result['expected_counts'][inverse[j]] for j in range(3)]
        covariance = [[result['common_count_covariance'][inverse[j]][inverse[k]] for k in range(3)] for j in range(3)]
        independent = [[result['independent_count_covariance'][inverse[j]][inverse[k]] for k in range(3)] for j in range(3)]
        if mean != baseline['expected_counts'] or independent != baseline['independent_count_covariance']:
            raise ValueError('reordering changed invariant marginal moments')
        law = sorted([dict(counts=[r['counts'][inverse[j]] for j in range(3)], probability=r['probability'])
                      for r in result['common_count_distribution']], key=lambda r:r['counts'])
        cases[''.join('EUN'[j] for j in order)] = dict(count_covariance=covariance, count_distribution=law)
    ranges = {}
    for j, state in enumerate('EUN'):
        variances = {order:F(case['count_covariance'][j][j]) for order,case in cases.items()}
        low, high = min(variances.values()), max(variances.values())
        ranges[state] = dict(minimum=low, maximum=high,
            minimizing_orders=[o for o,v in variances.items() if v==low],
            maximizing_orders=[o for o,v in variances.items() if v==high])
    return _jsonable(dict(schema='institutional-lab/quantile-order-sensitivity/v1',
        initial_counts=list(counts), expected_counts=baseline['expected_counts'],
        independent_count_covariance=baseline['independent_count_covariance'], cases=cases,
        coordinate_variance_ranges=ranges,
        limitations=['Only the six shared destination-category orders are enumerated; ranges are not bounds over all dependence structures.',
                     'Origin labels and counts stay fixed. Results condition on one pre-transition survivor roster, with no exit or policy process.',
                     'Nominal ordering is an unmeasured modeling choice. Exact conditional moments are not empirical uncertainty or Lean proofs.']))
