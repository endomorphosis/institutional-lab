"""Sharp aggregate state-change bounds, with jointly feasible witnesses."""
from collections import deque
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .empirical_exit_game import _jsonable


def _complete(origin, destination, diagonal):
    """Complete fixed diagonal by exact off-diagonal bipartite max flow."""
    capacity=[[F(0) for _ in range(8)] for _ in range(8)]
    for i in range(3):
        capacity[0][1+i]=origin[i]-diagonal[i]
        capacity[4+i][7]=destination[i]-diagonal[i]
        for j in range(3):
            if i!=j:capacity[1+i][4+j]=F(1)
    residual=[list(row) for row in capacity]
    # Edmonds-Karp: shortest augmenting paths; fixed eight-node network.
    while True:
        parent={0:None};queue=deque([0])
        while queue and 7 not in parent:
            a=queue.popleft()
            for b in range(8):
                if b not in parent and residual[a][b]>0:parent[b]=a;queue.append(b)
        if 7 not in parent:break
        edges=[];b=7
        while parent[b] is not None:
            a=parent[b];edges.append((a,b));b=a
        amount=min(residual[a][b] for a,b in edges)
        for a,b in edges:residual[a][b]-=amount;residual[b][a]+=amount
    if any(residual[0][1+i] for i in range(3)):raise ValueError('infeasible fixed diagonal')
    joint=[[diagonal[i] if i==j else capacity[1+i][4+j]-residual[1+i][4+j] for j in range(3)] for i in range(3)]
    if any(sum(joint[i])!=origin[i] for i in range(3)) or any(sum(joint[i][j] for i in range(3))!=destination[j] for j in range(3)):
        raise ValueError('transport margin reconciliation failed')
    return joint


def identify_turnover(origin, destination):
    origin=_distribution(origin);destination=_distribution(destination)
    # Unlike summing arbitrary cellwise bounds, these diagonal endpoints are
    # simultaneously attainable in a three-state unconstrained transport table.
    max_diagonal=tuple(min(p,q) for p,q in zip(origin,destination))
    min_diagonal=tuple(max(F(0),p+q-1) for p,q in zip(origin,destination))
    lower=1-sum(max_diagonal);upper=1-sum(min_diagonal)
    low_joint=_complete(origin,destination,max_diagonal)
    high_joint=_complete(origin,destination,min_diagonal)
    return _jsonable(dict(schema='institutional-lab/aggregate-turnover-identification/v1',origin_shares=origin,destination_shares=destination,
        state_change_lower=lower,state_change_upper=upper,
        witnesses=dict(lower=low_joint,upper=high_joint),
        definition='Mass with different origin and destination E/U/N labels, not number of within-period transitions.',
        assumptions=['Closed fixed normalized population; all state transitions allowed.',
            'Bounds describe jointly feasible aggregate mass, not the sum of independent off-diagonal cell bounds.',
            'No statistical interval, observed gross-flow estimate, causal regime interpretation or Lean proof.']))
