"""Scenario transports preserving exact E/U/N marginals, not measured correlation."""
from fractions import Fraction as F
from .shared_exit_game import _exact

COUPLINGS=('independent','common_uniform','antithetic_uniform')
RESULT_BITS=256


def transport(first,second,*,coupling):
    if type(coupling) is not str or coupling not in COUPLINGS:raise ValueError('declared coupling required')
    rows=[]
    for row in (first,second):
        if type(row) not in (tuple,list) or len(row)!=3:raise ValueError('three exact category probabilities required')
        values=tuple(_exact(p,'marginal probability',32) for p in row)
        if min(values)<0 or sum(values)!=1:raise ValueError('nonnegative exact unit-sum marginals required')
        rows.append(values)
    p,q=rows
    left=[F(0),p[0],p[0]+p[1]];right=[F(0),q[0],q[0]+q[1]]
    result=[]
    for i in range(3):
        cells=[]
        for j in range(3):
            if coupling=='independent':value=p[i]*q[j]
            else:
                a,b=right[j],right[j]+q[j]
                if coupling=='antithetic_uniform':a,b=1-b,1-a
                value=max(F(0),min(left[i]+p[i],b)-max(left[i],a))
            cells.append(_exact(value,'transport result',RESULT_BITS))
        result.append(tuple(cells))
    result=tuple(result)
    if tuple(map(sum,result))!=p or tuple(sum(result[i][j] for i in range(3)) for j in range(3))!=q:
        raise ValueError('transport marginal identity failed')
    return result
