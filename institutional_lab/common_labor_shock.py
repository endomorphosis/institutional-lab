"""Exact common-uniform E/U/N quantile scenario, not observed dependence."""
from fractions import Fraction as F
from math import lcm
from .shared_exit_game import _exact


def common_uniform_intervals(matrix):
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three exact E/U/N rows required')
    rows=[];breaks={F(0),F(1)}
    for row in matrix:
        if type(row) not in (list,tuple) or len(row)!=3:raise ValueError('three exact probabilities per row required')
        values=tuple(_exact(v,'transition probability',32) for v in row)
        if min(values)<0 or sum(values)!=1:raise ValueError('nonnegative exact normalized row required')
        rows.append(values);breaks.update((values[0],values[0]+values[1]))
    boundaries=sorted(breaks);outcomes=[];denominator=1
    for lower,upper in zip(boundaries,boundaries[1:]):
        width=upper-lower;middle=(lower+upper)/2
        mapping=tuple(0 if middle<row[0] else (1 if middle<row[0]+row[1] else 2) for row in rows)
        denominator=lcm(denominator,width.denominator)
        if width.denominator.bit_length()>128 or denominator.bit_length()>128:raise ValueError('common shock sampling denominator exceeds 128 bits')
        outcomes.append((mapping,width))
    if sum(p for _,p in outcomes)!=1 or len(outcomes)>7:raise ValueError('interval normalization/bound failed')
    for i,row in enumerate(rows):
        if tuple(sum((p for mapping,p in outcomes if mapping[i]==j),F(0)) for j in range(3))!=row:raise ValueError('marginal preservation failed')
    return tuple(outcomes)
