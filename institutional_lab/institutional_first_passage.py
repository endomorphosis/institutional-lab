"""Exact positive-mutation birth–death first-passage times, in update counts."""
from fractions import Fraction as F
from .empirical_institutional_revision import MAX_N, RESULT_BITS
from .empirical_exit_game import _jsonable

ROW_BITS = 4096


def _check(value, bits=RESULT_BITS):
    if type(value) not in (int,F):
        raise ValueError('transition entries require exact integers or Fractions')
    value=F(value)
    if max(abs(value.numerator).bit_length(),value.denominator.bit_length())>bits:
        raise ValueError('exact arithmetic bit budget exceeded')
    return value


def first_passage(rows):
    """Rows are (down,stay,up); return E_i[tau_j] for all starts i/targets j.

    A first hit is not permanent absorption in the original chain. Self-loops
    count as updates. This API does not compute mixing times or success odds.
    """
    if type(rows) not in (tuple,list) or not 3<=len(rows)<=MAX_N+1:
        raise ValueError('requires 3..5 birth–death rows')
    detached=[]
    for row in rows:
        if type(row) not in (tuple,list) or len(row)!=3:
            raise ValueError('each row must be (down,stay,up)')
        row=tuple(_check(x,ROW_BITS) for x in row)
        if min(row)<0 or sum(row)!=1:
            raise ValueError('rows must be nonnegative and sum exactly to one')
        detached.append(row)
    rows=tuple(detached);n=len(rows)-1
    if rows[0][0]!=0 or rows[n][2]!=0:
        raise ValueError('boundary transitions must remain in state space')
    if any(rows[i][2]<=0 or rows[i+1][0]<=0 for i in range(n)):
        raise ValueError('requires irreducibility: every adjacent edge positive')
    up=[]
    for i in range(n):
        up.append(_check((1+(rows[i][0]*up[-1] if i else 0))/rows[i][2]))
    down=[F(0)]*(n+1)
    for i in range(n,0,-1):
        down[i]=_check((1+(rows[i][2]*down[i+1] if i<n else 0))/rows[i][0])
    times=[]
    for start in range(n+1):
        times.append(tuple(_check(sum(up[start:target],F(0))) if target>=start
                           else _check(sum(down[target+1:start+1],F(0)))
                           for target in range(n+1)))
    holding0=_check(1/rows[0][2]);holdingn=_check(1/rows[n][0])
    return dict(expected_updates=tuple(times),adjacent_up=tuple(up),adjacent_down=tuple(down[1:]),
                endpoint_commute_updates=_check(times[0][n]+times[n][0]),
                boundary_holding_updates=(holding0,holdingn),
                renewal_stationary_endpoint_probabilities=(
                    _check(holding0/(holding0+times[1][0])),
                    _check(holdingn/(holdingn+times[n-1][n]))))


def expected_hitting_updates(rows, *, start, target):
    if type(start) is not int or type(target) is not int:
        raise ValueError('start and target require nonboolean integers')
    result=first_passage(rows)
    n=len(result['expected_updates'])
    if not 0<=start<n or not 0<=target<n:
        raise ValueError('start or target outside state space')
    return result['expected_updates'][start][target]
