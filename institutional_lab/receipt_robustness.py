"""Exact three-state receipt-simplex extrema of a quadratic score contrast."""
from fractions import Fraction as F
from itertools import combinations


def _solve(a,b):
    rows=[list(row)+[v] for row,v in zip(a,b)];n=len(rows)
    for col in range(n):
        pivot=next((i for i in range(col,n) if rows[i][col]),None)
        if pivot is None:return None
        rows[col],rows[pivot]=rows[pivot],rows[col]
        divisor=rows[col][col];rows[col]=[v/divisor for v in rows[col]]
        for i in range(n):
            if i!=col:
                scale=rows[i][col];rows[i]=[v-scale*w for v,w in zip(rows[i],rows[col])]
    return [row[-1] for row in rows]


def extrema(matrix):
    """Global min/max x'Qx over x>=0, sum x=1, in exactly three dimensions.

    Enumerate stationary points on every nonempty face. Singular stationary
    families reach a smaller face with identical value, so need no interior
    representative. This is exact arithmetic, not a formal proof assistant.
    """
    if not isinstance(matrix,(list,tuple)) or len(matrix)!=3 or any(not isinstance(r,(list,tuple)) or len(r)!=3 for r in matrix):
        raise ValueError('Require3x3 matrix')
    if any(type(v) not in (int,F) or max(F(v).numerator.bit_length(),F(v).denominator.bit_length())>4096 for row in matrix for v in row):
        raise ValueError('Require bounded exact entries')
    q=tuple(tuple(F(v) for v in row) for row in matrix)
    if any(q[i][j]!=q[j][i] for i in range(3) for j in range(3)):raise ValueError('Require symmetric matrix')
    candidates=[]
    for size in range(1,4):
        for support in combinations(range(3),size):
            system=[[2*q[i][j] for j in support]+[-F(1)] for i in support]
            system.append([F(1)]*size+[F(0)])
            solution=_solve(system,[F(0)]*size+[F(1)])
            if solution is None or any(v<0 for v in solution[:-1]):continue
            x=[F(0)]*3
            for i,v in zip(support,solution[:-1]):x[i]=v
            value=sum(x[i]*q[i][j]*x[j] for i in range(3) for j in range(3))
            candidates.append({'receipts':tuple(x),'value':value,'stationary_face':support})
    candidates.sort(key=lambda c:(c['value'],c['receipts'],c['stationary_face']))
    return {'minimum':candidates[0],'maximum':candidates[-1],'candidates':candidates,
            'uniform_dominance':'first_no_worse' if candidates[-1]['value']<=0 else 'second_no_worse' if candidates[0]['value']>=0 else 'ranking_changes',
            'scope':'Exact extrema of supplied symmetric quadratic on nonnegative three-state unit-sum receipts. Not a source-authenticated, causal or behavioral identification claim.'}
