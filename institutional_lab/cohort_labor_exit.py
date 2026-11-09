"""Bounded sampled trajectories; not an exact distribution or calibrated population."""
from fractions import Fraction as F
from math import lcm
from random import Random
from .empirical_labor_exit_bridge import labor_owner_values
from .shared_exit_game import _exact
from .empirical_exit_game import _hash,_jsonable
from .policy_revision import revision_branches,PROFILES

MAX_RESIDENTS=100
MAX_TICKS=12
WORK_BUDGET=1200
RESULT_BITS=12000


def _draw(rng, outcomes):
    probabilities=[p for _,p in outcomes]
    if not probabilities or any(type(p) is not F or p<0 for p in probabilities) or sum(probabilities)!=1:raise ValueError('exact normalized sampling probabilities required')
    denominator=1
    for p in probabilities:
        if p.denominator.bit_length()>128:raise ValueError('sampling denominator budget exceeded')
        denominator=lcm(denominator,p.denominator)
        if denominator.bit_length()>128:raise ValueError('joint sampling denominator budget exceeded')
    draw=rng.randrange(denominator);cumulative=0
    for value,p in outcomes:
        cumulative+=p.numerator*(denominator//p.denominator)
        if draw<cumulative:return value
    raise ValueError('sampling normalization failure')


def simulate_cohort(residents, *, labor_matrix,net_rewards,discount,initial_horizon,destination_capacity,
                    gains_per_resident,seed,ticks=12,epsilon=F(1,10),initial_profile='HH'):
    """Residents supply labor_state, not a redundant fixed owner_pv label."""
    if type(residents) not in (list,tuple) or len(residents)>MAX_RESIDENTS:raise ValueError('at most 100 residents required')
    if type(ticks) is not int or not 0<=ticks<=MAX_TICKS or len(residents)*ticks>WORK_BUDGET:raise ValueError('tick/person-opportunity budget exceeded')
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError('unsigned 64-bit integer seed required')
    if type(destination_capacity) is not int or not 0<=destination_capacity<=MAX_RESIDENTS:raise ValueError('capacity integer in [0,100] required')
    if type(initial_profile) is not str or initial_profile not in PROFILES:raise ValueError('initial joint policy required')
    if type(gains_per_resident) not in (list,tuple) or len(gains_per_resident)!=2:raise ValueError('two exact gains required')
    gains=tuple(_exact(v,'gain',32) for v in gains_per_resident)
    if any(v<0 for v in gains):raise ValueError('nonnegative gains required')
    calc=labor_owner_values(labor_matrix,net_rewards,discount,initial_horizon)
    matrix,rewards,delta,values=calc['matrix'],calc['rewards'],calc['discount'],calc['state_owner_pv']
    revision_branches({p:(0,0) for p in PROFILES},profile=initial_profile,epsilon=epsilon,revision_rule='asynchronous')
    records=[];ids=set();priorities=set()
    keys={'id','owner','labor_state','affordable','demand_H','demand_D','priority'}
    for r in residents:
        if type(r) is not dict or set(r)!=keys:raise ValueError('exact cohort resident schema required')
        label=r['id'];priority=r['priority']
        if type(label) is not str or not 1<=len(label)<=64 or not label.isascii() or not all(c.isalnum() or c in '_-' for c in label) or label in ids:raise ValueError('unique bounded ASCII ID required')
        if type(priority) is not int or not 0<=priority<=1000000 or priority in priorities:raise ValueError('unique bounded integer priority required')
        if type(r['owner']) is not int or r['owner'] not in (0,1):raise ValueError('owner integer 0 or 1 required')
        if type(r['labor_state']) is not str or r['labor_state'] not in ('E','U','N'):raise ValueError('E/U/N state required')
        if any(type(r[k]) is not bool for k in ('affordable','demand_H','demand_D')) or (r['demand_H'] and not r['demand_D']):raise ValueError('boolean nested demand/affordability required')
        ids.add(label);priorities.add(priority);records.append(dict(r))
    records.sort(key=lambda r:r['priority']);remaining=[dict(r) for r in records];departed=[];history=[];profile=initial_profile;rng=Random(seed)
    gains_total=[F(0),F(0)];receipts_total=[F(0),F(0)]
    def checked(v):return _exact(v,'derived accounting',RESULT_BITS)
    for t in range(ticks):
        before=[dict(r) for r in remaining];free=destination_capacity-len(departed)
        counts=[sum(r['owner']==i for r in remaining) for i in (0,1)]
        baseline=[checked(sum((values['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==i),F(0))) for i in (0,1)]
        selected={p:[r for r in remaining if r['affordable'] and r['demand_'+p[r['owner']]]][:free] for p in PROFILES}
        payoffs={p:tuple(checked(baseline[i]-sum((values['EUN'.index(r['labor_state'])] for r in selected[p] if r['owner']==i),F(0))+(gains[i]*counts[i] if p[i]=='D' else 0)) for i in (0,1)) for p in PROFILES}
        branches=revision_branches(payoffs,profile=profile,epsilon=epsilon,revision_rule='asynchronous');old=profile;profile=_draw(rng,branches)
        moving=selected[profile];moving_ids={r['id'] for r in moving};departed.extend(dict(r) for r in moving)
        remaining=[dict(r) for r in remaining if r['id'] not in moving_ids]
        gain=tuple(checked(delta**t*gains[i]*counts[i]) if profile[i]=='D' else F(0) for i in (0,1))
        for r in remaining:r['labor_state']=_draw(rng,tuple(zip('EUN',matrix['EUN'.index(r['labor_state'])])))
        receipt=tuple(checked(delta**(t+1)*sum((rewards['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==i),F(0))) for i in (0,1))
        for i in (0,1):gains_total[i]=checked(gains_total[i]+gain[i]);receipts_total[i]=checked(receipts_total[i]+receipt[i])
        remaining_ids={r['id'] for r in remaining};departed_ids={r['id'] for r in departed}
        if (len(remaining_ids)!=len(remaining) or len(departed_ids)!=len(departed) or remaining_ids & departed_ids or remaining_ids | departed_ids != ids or len(remaining)+len(departed)!=len(records) or len(departed)>destination_capacity):raise ValueError('stock conservation failure')
        history.append(dict(opportunity=t,pre_residents=before,pre_profile=old,free_slots_before=free,counterfactual_payoffs=payoffs,revision_probabilities=dict(branches),profile=profile,new_departure_ids=[r['id'] for r in moving],post_residents=[dict(r) for r in remaining],destination_occupancy=len(departed),discounted_extraction=gain,discounted_survivor_receipts=receipt))
    inputs=dict(residents=records,labor_matrix=matrix,net_rewards=rewards,discount=delta,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains,seed=seed,ticks=ticks,epsilon=F(epsilon),initial_profile=initial_profile)
    return _jsonable(dict(schema='institutional-lab/cohort-labor-exit/v1',inputs=inputs,input_sha256=_hash(inputs),state_owner_pv=values,history=history,remaining_residents=remaining,departed_residents=departed,terminal_profile=profile,discounted_extraction=gains_total,discounted_survivor_receipts=receipts_total,discounted_total=[checked(gains_total[i]+receipts_total[i]) for i in (0,1)],whole_society_validated=False,calendar_time_calibrated=False,
        limitations=['One sampled conditional path, not an exact expectation, empirical population or confidence interval.', 'Rolling no-further-exit continuation values guide myopic choices; terminal PV is not added to realized flows.', 'Net rewards exclude extraction; pre-exit D gains at t and survivor post-labor receipts at t+1 are discounted once.', 'Independent policy-invariant labor transitions; one monthly source step per policy opportunity is an imposed clock bridge.', 'Persistent slots, no return/replacement/release; current PV changes are not conserved fiscal cash or resident welfare.']))
