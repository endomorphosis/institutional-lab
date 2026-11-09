"""Finite two-owner simultaneous common-priority exit allocation scenario."""
from fractions import Fraction as F
from itertools import product
from .empirical_exit_game import _hash,_jsonable

MAX_RESIDENTS=12
INPUT_BITS=2048
RESULT_BITS=12000


def _exact(value,name,bits=INPUT_BITS):
    if type(value) not in (int,F):raise ValueError(name+' requires exact integer or Fraction')
    value=F(value)
    if max(abs(value.numerator).bit_length(),value.denominator.bit_length())>bits:
        raise ValueError(name+' exceeds exact bit budget')
    return value


def evaluate_shared_exit(residents, *, capacity, extraction_gains):
    """Four simultaneous profiles; departure precedes owner future receipts.

    Each resident has fixed expected owner PV and a fixed global strict priority.
    Immediate extraction gain is separate from future net receipts. No inference
    of affordability, demand, priority or ownership from source margins is made.
    """
    if type(residents) not in (tuple,list) or not 1<=len(residents)<=MAX_RESIDENTS:
        raise ValueError('requires 1..12 synthetic residents')
    if type(capacity) is not int or not 0<=capacity<=MAX_RESIDENTS:
        raise ValueError('capacity requires integer in [0,12]')
    if type(extraction_gains) not in (tuple,list) or len(extraction_gains)!=2:
        raise ValueError('exactly two extraction gains required')
    gains=tuple(_exact(x,'gain') for x in extraction_gains)
    if min(gains)<0:raise ValueError('nonnegative extraction gains required')
    keys={'id','owner','owner_pv','affordable','demand_H','demand_D','priority'}
    records=[];ids=set();priorities=set()
    for row in residents:
        if type(row) is not dict or set(row)!=keys:raise ValueError('exact resident schema required')
        label=row['id']
        if type(label) is not str or not 1<=len(label)<=64 or not label.isascii() or not all(c.isalnum() or c in '_-' for c in label):
            raise ValueError('resident id requires bounded ASCII identifier')
        if label in ids:raise ValueError('duplicate resident id')
        ids.add(label)
        if type(row['owner']) is not int or row['owner'] not in (0,1):raise ValueError('owner must be integer 0 or 1')
        priority=row['priority']
        if type(priority) is not int or not 0<=priority<=1000000 or priority in priorities:
            raise ValueError('unique bounded integer priorities required')
        priorities.add(priority)
        if any(type(row[k]) is not bool for k in ('affordable','demand_H','demand_D')):
            raise ValueError('affordability and demand flags must be boolean')
        if row['demand_H'] and not row['demand_D']:raise ValueError('H demand must be nested within D demand')
        pv=_exact(row['owner_pv'],'owner PV')
        if pv<0:raise ValueError('nonnegative net expected owner PV required')
        records.append(dict(row,owner_pv=pv))
    if {r['owner'] for r in records}!={0,1}:raise ValueError('both owners must have at least one resident')
    records.sort(key=lambda r:r['priority'])
    baseline=tuple(_exact(sum((r['owner_pv'] for r in records if r['owner']==i),F(0)),'baseline',RESULT_BITS) for i in (0,1))
    outcomes={}
    for actions in product('HD',repeat=2):
        eligible=[r for r in records if r['affordable'] and r['demand_'+actions[r['owner']]]]
        selected=eligible[:capacity]
        loss=tuple(_exact(sum((r['owner_pv'] for r in selected if r['owner']==i),F(0)),'loss',RESULT_BITS) for i in (0,1))
        payoffs=tuple(_exact(baseline[i]-loss[i]+(gains[i] if actions[i]=='D' else 0),'payoff',RESULT_BITS) for i in (0,1))
        outcomes[''.join(actions)]=dict(eligible_ids=[r['id'] for r in eligible],departing_ids=[r['id'] for r in selected],
            departures_by_owner=[sum(r['owner']==i for r in selected) for i in (0,1)],unused_capacity=capacity-len(selected),
            lost_owner_pv=loss,owner_payoffs=payoffs)
    for profile,outcome in outcomes.items():
        outcome['unilateral_switch_payoff_gains']=tuple(
            _exact(outcomes[(('D' if profile[0]=='H' else 'H')+profile[1]) if owner==0 else (profile[0]+('D' if profile[1]=='H' else 'H'))]['owner_payoffs'][owner]-outcome['owner_payoffs'][owner],'deviation gain',RESULT_BITS) for owner in (0,1))
    best={}
    for owner in (0,1):
        best[str(owner)]={}
        for other in 'HD':
            values={action:outcomes[action+other if owner==0 else other+action]['owner_payoffs'][owner] for action in 'HD'}
            best[str(owner)][other]=[a for a in 'HD' if values[a]==max(values.values())]
    equilibria=[p for p in outcomes if p[0] in best['0'][p[1]] and p[1] in best['1'][p[0]]]
    inputs=dict(residents=records,capacity=capacity,extraction_gains=gains)
    return _jsonable(dict(schema='institutional-lab/two-owner-shared-exit/v1',inputs=inputs,input_sha256=_hash(inputs),
        baseline_owner_pv=baseline,outcomes=outcomes,best_responses=best,pure_nash_profiles=equilibria,
        assumptions=['One shared destination capacity, simultaneous owner policies, global fixed strict applicant priority; no owner-by-owner capacity reuse.',
            'Affordable willing exits are permitted; no additional legal, informational or destination constraints.',
            'Departures precede future receipts. Fixed individual expected net owner PV is already discounted; no second discount or replacement value.',
            'Immediate extraction gains do not change resident values, affordability, priority or demand except the supplied nested policy flags.'],
        limitations=['Finite synthetic joint fixture, not inferred from CPS/SHED margins or identified empirical ownership/exit behavior.',
            'Exact conditional best responses and pure Nash are not observed institutional equilibria, causal regime rankings or whole-society validation.'],
        whole_society_validated=False))
