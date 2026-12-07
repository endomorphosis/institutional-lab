"""Frozen admission fixture with pre-decision information and selected exits."""
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'validation/joint_admission_policy/report.json'
BASE_SHA = '3fa53cf36c7a7ef600731b03065acfb2ce7ee90bcabe25249c951190ecf5c43a'
LABEL = 'expected_not_every_draw'
MAPS = tuple(product((0,1), repeat=2))


def inherited():
    raw=(ROOT/BASE).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASE_SHA:
        raise ValueError('Pinned joint admission fixture changed')
    case,=(x for x in json.loads(raw)['cases'] if x['name']==LABEL)
    draws=case['random_priority']['distribution']
    losses=tuple(d['loss'] for d in draws)
    prior=tuple(F(d['probability']) for d in draws)
    if (losses,prior,case['gain'],[d['count'] for d in draws])!=(
            (2,10),(F(1,2),F(1,2)),5,[1,1]):
        raise ValueError('Unexpected fixture setup')
    return dict(path=BASE,sha256=BASE_SHA,case=LABEL,gain=case['gain'],
                losses=losses,prior=prior)


def score(p,q,fixture):
    if not (0<=p<=1 and 0<=q<=1 and p+q>=1):
        raise ValueError('Use signal accuracy on the informative half of the unit square')
    lo,hi=fixture['prior']
    low,high=fixture['losses']
    private=fixture['gain']
    # Unnormalized masses for each signal, avoiding division for empty reports.
    counts=(lo*p+hi*(1-q),lo*(1-p)+hi*q)
    losses=(low*lo*p+high*hi*(1-q),low*lo*(1-p)+high*hi*q)
    margins=tuple(private*c-x for c,x in zip(counts,losses,strict=True))
    canonical=tuple(int(g>0) for g in margins)
    maps=[]
    for policy in MAPS:
        edge=sum(x*y for x,y in zip(policy,margins,strict=True))
        exit_rate=sum((x*y for x,y in zip(policy,counts,strict=True)),F(0))
        loss=sum((x*y for x,y in zip(policy,losses,strict=True)),F(0))
        maps.append(dict(policy=policy,gain=F(edge),exit_rate=exit_rate,
                         linked_loss=loss,mean_loss_given_exit=loss/exit_rate if exit_rate else None))
    optimum=max(m['gain'] for m in maps)
    optimal=[m for m in maps if m['gain']==optimum]
    assert canonical in [m['policy'] for m in optimal]
    assert optimum==sum(max(0,g) for g in margins)
    rates=[m['exit_rate'] for m in optimal]
    return dict(p=p,q=q,accuracy=lo*p+hi*q,maps=maps,canonical=canonical,
                optimal_maps=[m['policy'] for m in optimal],exit_rate_range=(min(rates),max(rates)))


def evaluate():
    source=inherited()
    rows=[score(F(p,8),F(q,8),source) for p,q in product(range(9),repeat=2) if p+q>=8]
    headline=dict(grid_rows=len(rows),strict_extraction_rows=sum(any(r['canonical']) for r in rows),
                  action_tie_rows=sum(len(r['optimal_maps'])>1 for r in rows),
                  distinct_optimal_exit_rate_rows=sum(lo<hi for lo,hi in
                                                     (r['exit_rate_range'] for r in rows)))
    return dict(schema='institutional-lab/exit-priority-signal/v1',
                source=source,headline=headline,rows=rows)


if __name__=='__main__':
    print(json.dumps(evaluate(),default=str,indent=2))
