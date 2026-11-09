"""Exact one-opportunity labor count moments, conditional on the survivor roster."""
from fractions import Fraction as F
from .common_labor_shock import common_uniform_intervals
from .cohort_composition_risk import _covariance_check
from .empirical_exit_game import _jsonable


def survivor_count_moments(counts, matrix):
    """Compare independent and shared-quantile transitions; no exit selection."""
    if (type(counts) not in (list, tuple) or len(counts) != 3
            or any(type(c) is not int or c < 0 for c in counts)
            or sum(counts) > 100):
        raise ValueError('three nonnegative integer survivor counts totaling 0..100 required')
    intervals = common_uniform_intervals(matrix)
    rows = tuple(tuple(F(v) for v in row) for row in matrix)
    mean = tuple(sum((counts[i] * rows[i][j] for i in range(3)), F(0)) for j in range(3))
    independent = [[sum((counts[i] * ((rows[i][j] if j == k else 0)
                       - rows[i][j] * rows[i][k]) for i in range(3)), F(0))
                    for k in range(3)] for j in range(3)]
    law = {}
    for mapping, probability in intervals:
        outcome = tuple(sum(counts[i] for i in range(3) if mapping[i] == j) for j in range(3))
        law[outcome] = law.get(outcome, F(0)) + probability
    common = [[sum((p * (outcome[j] - mean[j]) * (outcome[k] - mean[k])
                    for outcome, p in law.items()), F(0)) for k in range(3)] for j in range(3)]
    if any(sum((p * outcome[j] for outcome, p in law.items()), F(0)) != mean[j] for j in range(3)):
        raise ValueError('common and independent means differ')
    for covariance in (independent, common):
        _covariance_check(covariance)
    return _jsonable(dict(schema='institutional-lab/survivor-count-moments/v1',
        initial_counts=list(counts), n=sum(counts), expected_counts=mean,
        independent_count_covariance=independent, common_count_covariance=common,
        common_count_distribution=[dict(counts=list(outcome), probability=p) for outcome,p in sorted(law.items())],
        common_minus_independent=[[common[j][k]-independent[j][k] for k in range(3)] for j in range(3)],
        limitations=['One transition conditional on fixed pre-transition survivor counts; not an unconditional exit-cohort forecast.',
                     'E/U/N quantile ordering and cross-resident dependence are stipulated, not estimated from CPS marginals.',
                     'Exact model moments are not empirical confidence intervals, welfare results, or a variance ordering theorem.']))
