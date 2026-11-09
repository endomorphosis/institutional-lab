"""Exact one-transition owner receipts under independent fixed labor clusters."""
from fractions import Fraction as F
from .common_labor_shock import common_uniform_intervals
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def cluster_fiscal_moments(cluster_counts,matrix,rewards,discount):
    """Each cluster is a 2-owner by 3-state count table; no policy/exit process."""
    if type(cluster_counts) not in (list,tuple) or len(cluster_counts)>100:raise ValueError('at most 100 cluster tables required')
    clusters=[];n=0
    for table in cluster_counts:
        if type(table) not in (list,tuple) or len(table)!=2 or any(type(row) not in (list,tuple) or len(row)!=3 for row in table):raise ValueError('two E/U/N count rows per cluster required')
        if any(type(v) is not int or v<0 for row in table for v in row):raise ValueError('nonnegative integer counts required')
        total=sum(sum(row) for row in table)
        if total==0:raise ValueError('empty cluster table is redundant; omit it')
        n+=total;clusters.append(tuple(tuple(row) for row in table))
    if n>100:raise ValueError('at most 100 residents required')
    intervals=common_uniform_intervals(matrix)
    if type(rewards) not in (list,tuple) or len(rewards)!=3:raise ValueError('three exact nonnegative net rewards required')
    rewards=tuple(_exact(v,'net reward',32) for v in rewards);delta=_exact(discount,'discount',32)
    if min(rewards)<0 or not 0<=delta<1:raise ValueError('nonnegative rewards and discount in [0,1) required')
    mean=[F(0),F(0)];cov=[[F(0),F(0)],[F(0),F(0)]];details=[]
    independent=[F(0),F(0)]
    rows=tuple(tuple(F(v) for v in row) for row in matrix)
    for table in clusters:
        law={}
        for mapping,p in intervals:
            cash=tuple(delta*sum((table[owner][state]*rewards[mapping[state]] for state in range(3)),F(0)) for owner in range(2))
            law[cash]=law.get(cash,F(0))+p
        m=[sum((p*x[i] for x,p in law.items()),F(0)) for i in range(2)]
        c=[[sum((p*(x[i]-m[i])*(x[j]-m[j]) for x,p in law.items()),F(0)) for j in range(2)] for i in range(2)]
        expected=[delta*sum((table[i][s]*sum((rows[s][d]*rewards[d] for d in range(3)),F(0)) for s in range(3)),F(0)) for i in range(2)]
        if m!=expected:raise ValueError('receipt marginal mean mismatch')
        for i in range(2):
            mean[i]+=m[i]
            for j in range(2):cov[i][j]+=c[i][j]
            independent[i]+=delta**2*sum((table[i][s]*(sum((rows[s][d]*rewards[d]**2 for d in range(3)),F(0))-sum((rows[s][d]*rewards[d] for d in range(3)),F(0))**2) for s in range(3)),F(0))
        details.append(dict(owner_state_counts=table,expected_receipts=m,receipt_covariance=c))
    if cov[0][1]!=cov[1][0] or min(cov[0][0],cov[1][1],cov[0][0]*cov[1][1]-cov[0][1]**2)<0:raise ValueError('receipt covariance is not PSD')
    return _jsonable(dict(schema='institutional-lab/cluster-fiscal-moments/v1',n=n,cluster_count=len(clusters),net_rewards=rewards,discount=delta,
        expected_receipts=mean,receipt_covariance=cov,aggregate_receipt_variance=sum(sum(row) for row in cov),
        independent_receipt_covariance=[[independent[0],F(0)],[F(0),independent[1]]],clusters=details,
        limitations=['Exactly one transition, fixed pre-transition owner/state/cluster counts, independent shocks across clusters.',
                     'Receipts are discounted net rewards, excluding extraction, terminal PV, resident welfare and destination benefits.',
                     'No exit/policy feedback or empirical parameter uncertainty. Synthetic clustering is not observed fiscal co-movement or a Lean proof.']))
