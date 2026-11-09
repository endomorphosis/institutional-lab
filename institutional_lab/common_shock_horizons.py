"""Exact fixed-cohort common-shock count moments through ordered-pair propagation."""
from fractions import Fraction as F
from .common_shock_moments import survivor_count_moments
from .common_labor_shock import common_uniform_intervals
from .cohort_composition_risk import _covariance_check
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def common_shock_horizons(counts, matrix, horizon=12):
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon 0..12 required')
    survivor_count_moments(counts,matrix)  # validate common count/matrix contract
    intervals=common_uniform_intervals(matrix)
    rows=tuple(tuple(F(v) for v in row) for row in matrix)
    n=sum(counts);mean=list(map(F,counts))
    # Pair mass counts ordered DISTINCT residents, not same-person diagonal terms.
    pair=[[F(counts[i]*(counts[j]-int(i==j))) for j in range(3)] for i in range(3)]
    individual=[[F(i==j) for j in range(3)] for i in range(3)]
    history=[]
    def checked(x):return _exact(x,'propagated count moment',12000)
    for t in range(horizon+1):
        covariance=[[checked(pair[j][k]+(mean[j] if j==k else 0)-mean[j]*mean[k]) for k in range(3)] for j in range(3)]
        independent=[[checked(sum((counts[i]*((individual[i][j] if j==k else 0)-individual[i][j]*individual[i][k]) for i in range(3)),F(0))) for k in range(3)] for j in range(3)]
        if sum(mean)!=n or sum(sum(row) for row in pair)!=n*(n-1):raise ValueError('count/pair mass conservation failed')
        if any(sum(pair[i])!=(n-1)*mean[i] for i in range(3)):raise ValueError('pair marginal mismatch')
        if any(mean[j]!=sum(counts[i]*individual[i][j] for i in range(3)) for j in range(3)):raise ValueError('common/independent mean mismatch')
        for cov in (covariance,independent):_covariance_check(cov)
        history.append(dict(horizon=t,expected_counts=list(mean),common_count_covariance=covariance,independent_count_covariance=independent))
        if t==horizon:break
        next_pair=[[F(0) for _ in range(3)] for _ in range(3)]
        for i in range(3):
            for j in range(3):
                for mapping,p in intervals:next_pair[mapping[i]][mapping[j]]+=pair[i][j]*p
        pair=[[checked(v) for v in row] for row in next_pair]
        mean=[checked(sum((mean[i]*rows[i][j] for i in range(3)),F(0))) for j in range(3)]
        individual=[[checked(sum((row[i]*rows[i][j] for i in range(3)),F(0))) for j in range(3)] for row in individual]
    return _jsonable(dict(schema='institutional-lab/common-shock-horizons/v1',initial_counts=list(counts),n=n,horizon=horizon,history=history,
        limitations=['Fixed cohort with no exit, births, deaths or policy effects; not moments of the evolving exit simulator.',
                     'Fresh common E/U/N quantile each step, independent across time; fixed matrix and dependence are assumptions.',
                     'Exact conditional moments are not empirical uncertainty, causal evidence, bounds over other couplings or Lean proofs.']))
