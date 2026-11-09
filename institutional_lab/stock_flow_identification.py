"""Sharp cellwise transition bounds conditional on closed normalized margins."""
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .empirical_exit_game import _jsonable


def _witness(origin, destination, i, j, value):
    rows=list(origin);cols=list(destination);joint=[[F(0) for _ in range(3)] for _ in range(3)]
    joint[i][j]=value;rows[i]-=value;cols[j]-=value
    # Fix the target cell, then exhaust its residual row and column first.
    order=[(i,b) for b in range(3) if b!=j]+[(a,j) for a in range(3) if a!=i]
    order += [(a,b) for a in range(3) if a!=i for b in range(3) if b!=j]
    for a,b in order:
        flow=min(rows[a],cols[b]);joint[a][b]+=flow;rows[a]-=flow;cols[b]-=flow
    if any(rows) or any(cols):raise ValueError('transport construction failed')
    return joint


def identify_stock_flows(origin, destination):
    """Return sharp individual joint-cell bounds and separate feasible witnesses."""
    origin=_distribution(origin);destination=_distribution(destination)
    cells=[]
    for i in range(3):
        for j in range(3):
            lower=max(F(0),origin[i]+destination[j]-1);upper=min(origin[i],destination[j])
            witnesses={}
            for label,value in (('lower',lower),('upper',upper)):
                joint=_witness(origin,destination,i,j,value)
                witnesses[label]=dict(joint=joint,transition_rows=[tuple(v/origin[a] for v in joint[a]) if origin[a] else None for a in range(3)])
            cells.append(dict(origin_state='EUN'[i],destination_state='EUN'[j],joint_lower=lower,joint_upper=upper,
                conditional_lower=lower/origin[i] if origin[i] else None,
                conditional_upper=upper/origin[i] if origin[i] else None,witnesses=witnesses))
    return _jsonable(dict(schema='institutional-lab/stock-flow-identification/v1',origin_shares=origin,destination_shares=destination,cells=cells,
        assumptions=['Closed fixed normalized population with unrestricted individual transitions between E/U/N.',
            'Cellwise extrema have separate witnesses; choosing all endpoints simultaneously need not be feasible.',
            'Zero-mass origin rows have undefined conditional probabilities, not inferred zero transition rates.'],
        interpretation='Margins alone do not identify gross transitions; witnesses are mathematical possibilities, not estimated flows or evidence of actual behavior.'))
