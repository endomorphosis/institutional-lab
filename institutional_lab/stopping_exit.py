"""Finite-horizon retain/terminal-exit policies under rectangular TV ambiguity."""
from fractions import Fraction as F


def _number(x):
    if type(x) not in (int,F) or max(F(x).numerator.bit_length(),F(x).denominator.bit_length())>128:
        raise ValueError('Bounded exact inputs required')
    return F(x)


def _matrix(matrix):
    rows=tuple(tuple(map(_number,row)) for row in matrix)
    if len(rows)!=3 or any(len(row)!=3 or min(row)<0 or sum(row)!=1 for row in rows):
        raise ValueError('Require a three-state stochastic matrix')
    return rows


def _minimum(row,values,radius):
    q=list(row);order=sorted(range(3),key=lambda i:(values[i],i));lo=order[0]
    for hi in reversed(order):
        if values[hi]==values[lo]:break
        shift=min(q[hi],1-q[lo],radius)
        q[hi]-=shift;q[lo]+=shift;radius-=shift
        if radius==0:break
    return sum(p*v for p,v in zip(q,values)),tuple(q)


def solve(matrix,receipts,gain,*,discount=F(19,20),horizon=3,radius=0):
    matrix=_matrix(matrix);receipts=tuple(map(_number,receipts))
    gain,discount,radius=map(_number,(gain,discount,radius))
    if len(receipts)!=3 or min(receipts)<0 or gain<0 or not 0<=discount<=1 or not 0<=radius<=1:
        raise ValueError('Nonnegative receipts/gain and unit discount/radius required')
    if type(horizon) is not int or not 1<=horizon<=6:raise ValueError('Horizon in1..6 required')
    values=(F(0),)*3;layers=[]
    for remaining in range(1,horizon+1):
        future=tuple(r+v for r,v in zip(receipts,values));continuation=[];witnesses=[]
        for row in matrix:
            v,q=_minimum(row,future,radius);continuation.append(discount*v);witnesses.append(q)
        actions=tuple('retain' if v>=gain else 'extract' for v in continuation)
        values=tuple(max(gain,v) for v in continuation)
        layers.append(dict(remaining=remaining,values=values,continuation=tuple(continuation),
                           actions=actions,minimizing_rows=tuple(witnesses)))
    return dict(layers=layers,values=values)


def evaluate_policy(path,receipts,gain,policy,*,discount=F(19,20)):
    """Chronological realized-row path; policy layers indexed by remaining time."""
    matrices=tuple(_matrix(m) for m in path);receipts=tuple(map(_number,receipts))
    gain,discount=map(_number,(gain,discount))
    if not 1<=len(matrices)<=6 or len(receipts)!=3 or min(receipts)<0 or gain<0 or not 0<=discount<=1:
        raise ValueError('Valid bounded path, receipts, gain and discount required')
    actions=tuple(tuple(row) for row in policy)
    if len(actions)!=len(matrices) or any(len(row)!=3 or any(a not in ('retain','extract') for a in row) for row in actions):
        raise ValueError('One three-state action layer per remaining horizon required')
    values=(F(0),)*3;oracle=(F(0),)*3
    for remaining,matrix in enumerate(reversed(matrices),1):
        future=tuple(r+v for r,v in zip(receipts,values))
        oracle_future=tuple(r+v for r,v in zip(receipts,oracle))
        continuation=tuple(discount*sum(p*v for p,v in zip(row,future)) for row in matrix)
        oracle_cont=tuple(discount*sum(p*v for p,v in zip(row,oracle_future)) for row in matrix)
        values=tuple(v if a=='retain' else gain for a,v in zip(actions[remaining-1],continuation))
        oracle=tuple(max(gain,v) for v in oracle_cont)
    return dict(values=values,hindsight_values=oracle,regrets=tuple(o-v for o,v in zip(oracle,values)))
