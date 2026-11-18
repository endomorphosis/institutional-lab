"""Exact cash-feasible stopping with upfront cost and future gross receipts."""
from fractions import Fraction as F
from functools import lru_cache
from .stopping_exit import _matrix,_number,_minimum


def _inputs(receipts,cost,gain,bank,horizon,discount):
    receipts=tuple(receipts);gain,discount=map(_number,(gain,discount))
    if len(receipts)!=3 or any(type(r) is not int or not 0<=r<=12 for r in receipts):
        raise ValueError('Three integer gross receipts in0..12 required')
    if type(cost) is not int or not 0<=cost<=12 or (bank is not None and (type(bank) is not int or not 0<=bank<=12)):
        raise ValueError('Integer cost/bank in0..12, or None for unlimited financing')
    if type(horizon) is not int or not 1<=horizon<=4 or gain<0 or not 0<=discount<=1:
        raise ValueError('Horizon1..4, nonnegative gain and unit discount required')
    return receipts,gain,discount


def solve(matrix,receipts,cost,gain,bank,*,horizon=3,discount=F(19,20),radius=0):
    matrix=_matrix(matrix);receipts,gain,discount=_inputs(receipts,cost,gain,bank,horizon,discount)
    radius=_number(radius)
    if not 0<=radius<=1:raise ValueError('Unit radius required')
    choices={}
    @lru_cache(None)
    def value(h,state,cash):
        if h==0:return F(0)
        if cash is not None and cash<cost:
            choices[(h,state,cash)]='extract';return gain
        future=tuple(F(r)+value(h-1,j,None if cash is None else cash-cost+r) for j,r in enumerate(receipts))
        worst,_=_minimum(matrix[state],future,radius)
        cont=-cost+discount*worst
        choices[(h,state,cash)]='retain' if cont>=gain else 'extract'
        return max(gain,cont)
    values=tuple(value(horizon,s,bank) for s in range(3))
    # None never mixes with integer banks within one solve.
    rows=[dict(remaining=h,state=s,bank=b,action=a) for (h,s,b),a in sorted(choices.items())]
    return dict(values=values,policy=rows)


def evaluate(path,receipts,cost,gain,bank,policy,*,discount=F(19,20)):
    path=tuple(_matrix(m) for m in path)
    receipts,gain,discount=_inputs(receipts,cost,gain,bank,len(path),discount)
    actions={}
    for row in policy:
        key=(row['remaining'],row['state'],row['bank']);action=row['action']
        if key in actions or action not in ('retain','extract'):raise ValueError('Unique valid policy rows required')
        actions[key]=action
    @lru_cache(None)
    def oracle(time,state,cash):
        if time==len(path):return F(0)
        if cash is not None and cash<cost:return gain
        cont=-cost+discount*sum((p*(r+oracle(time+1,j,None if cash is None else cash-cost+r))
              for j,(p,r) in enumerate(zip(path[time][state],receipts))),F(0))
        return max(gain,cont)
    outcomes=[]
    for start in range(3):
        mass={(start,bank):F(1)};gross=F(0);cost_pv=F(0);extraction=F(0);stops=[];forced=[]
        for time,matrix in enumerate(path):
            next_mass={};stopped=F(0);unfunded=F(0)
            for (state,cash),prob in mass.items():
                key=(len(path)-time,state,cash)
                if key not in actions:raise ValueError('Policy missing a reached state')
                action=actions[key]
                if action=='retain' and cash is not None and cash<cost:raise ValueError('Unfunded retention forbidden')
                if action=='extract':
                    stopped+=prob;extraction+=discount**time*prob*gain
                    if cash is not None and cash<cost:unfunded+=prob
                else:
                    cost_pv+=discount**time*prob*cost
                    for j,p in enumerate(matrix[state]):
                        if p==0:continue
                        new_cash=None if cash is None else cash-cost+receipts[j]
                        next_mass[(j,new_cash)]=next_mass.get((j,new_cash),F(0))+prob*p
                        gross+=discount**(time+1)*prob*p*receipts[j]
            stops.append(stopped);forced.append(unfunded);mass=next_mass
        terminal=sum(mass.values(),F(0));value=gross-cost_pv+extraction
        if sum(stops,F(0))+terminal!=1:raise ArithmeticError('Probability ledger failed')
        optimal=oracle(0,start,bank)
        if optimal<value:raise ArithmeticError('Hindsight dominance failed')
        outcomes.append(dict(value=value,hindsight_value=optimal,regret=optimal-value,
            discounted_gross_receipts=gross,discounted_cost=cost_pv,discounted_extraction=extraction,
            extraction_mass_by_time=stops,unfunded_extraction_mass_by_time=forced,
            terminal_unextracted_mass=terminal))
    return outcomes
