"""Exact independent-resident composition moments, with no exit or policy process."""
from fractions import Fraction as F
from .cohort_share_forecast import forecast_shares,_distribution
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable

RESULT_BITS=12000


def _bound(x):return _exact(x,'composition moment',RESULT_BITS)


def _covariance_check(cov):
    if any(cov[i][j]!=cov[j][i] for i in range(3) for j in range(3)) or any(sum(row)!=0 for row in cov):raise ValueError('covariance symmetry/conservation failure')
    minors=[cov[i][i] for i in range(3)]+[cov[i][i]*cov[j][j]-cov[i][j]**2 for i in range(3) for j in range(i)]
    determinant=sum((cov[0][j]*(cov[1][(j+1)%3]*cov[2][(j+2)%3]-cov[1][(j+2)%3]*cov[2][(j+1)%3]) for j in range(3)),F(0))
    if min(minors+[determinant])<0:raise ValueError('covariance is not positive semidefinite')


def composition_moments(counts,source_shares,matrix,horizon):
    if type(counts) not in (list,tuple) or len(counts)!=3 or any(type(c) is not int or c<0 for c in counts) or not 1<=sum(counts)<=100:raise ValueError('three nonnegative integer counts with total 1..100 required')
    p=_distribution(source_shares);n=sum(counts);q=tuple(F(c,n) for c in counts)
    rows=tuple(forecast_shares(tuple(int(i==j) for j in range(3)),matrix,horizon) for i in range(3))
    source_mean=forecast_shares(p,matrix,horizon);fixed_mean=forecast_shares(q,matrix,horizon)
    local=[[[ _bound((row[j] if j==k else 0)-row[j]*row[k]) for k in range(3)] for j in range(3)] for row in rows]
    fixed=[[_bound(sum((counts[i]*local[i][j][k] for i in range(3)),F(0))) for k in range(3)] for j in range(3)]
    within=[[_bound(n*sum((p[i]*local[i][j][k] for i in range(3)),F(0))) for k in range(3)] for j in range(3)]
    between=[[_bound(n*(sum((p[i]*rows[i][j]*rows[i][k] for i in range(3)),F(0))-source_mean[j]*source_mean[k])) for k in range(3)] for j in range(3)]
    iid=[[_bound(n*((source_mean[j] if j==k else 0)-source_mean[j]*source_mean[k])) for k in range(3)] for j in range(3)]
    rounding=[[_bound(fixed[j][k]-within[j][k]) for k in range(3)] for j in range(3)]
    residual=[[_bound(iid[j][k]-within[j][k]-between[j][k]) for k in range(3)] for j in range(3)]
    if any(v for row in residual for v in row):raise ValueError('total covariance identity failed')
    for cov in (fixed,within,between,iid):_covariance_check(cov)
    def moments(mean,cov):
        return dict(expected_counts=[_bound(n*v) for v in mean],expected_shares=mean,count_covariance=cov,
            share_covariance=[[_bound(v/(n*n)) for v in row] for row in cov])
    return _jsonable(dict(schema='institutional-lab/cohort-composition-risk/v1',n=n,initial_counts=list(counts),fixed_initial_shares=q,source_initial_shares=p,horizon=horizon,
        transition_power_rows=rows,fixed_counts=moments(fixed_mean,fixed),iid_source_initialization=moments(source_mean,iid),
        law_total_covariance=dict(expected_conditional_count_covariance=within,initial_mixture_count_covariance=between,reconciliation_residual=residual),
        fixed_vs_source=dict(expected_share_difference=[_bound(a-b) for a,b in zip(fixed_mean,source_mean)],
            fixed_minus_expected_conditional_count_covariance=rounding,
            interpretation='Signed initial-composition adjustment; not necessarily PSD. IID(source) minus fixed(integer counts) is not solely the initial-mixture contribution.'),
        limitations=['Independent residents follow the same fixed transition matrix, without exit, policy feedback or correlated shocks.',
            'Fixed counts condition on actual integer initialization. Source-weighted conditional covariance is an expectation over iid initial counts, not a fractional-person simulation.',
            'Exact conditional simulator variance is not survey, parameter or structural uncertainty, an empirical confidence interval, or uncertainty around observed population shares.']))
