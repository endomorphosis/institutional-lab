"""Myopic noisy policy updates coupled to irreversible shared-destination moves."""
from fractions import Fraction as F
from math import lcm
import random
from .shared_exit_stock import simulate_stock,MAX_TICKS
from .shared_exit_game import _exact,RESULT_BITS
from .empirical_exit_game import _hash,_jsonable

PROFILES=('HH','HD','DH','DD')


def current_decision(residents, *, free_capacity, gains_per_resident):
    """Exact current one-step counterfactuals, including empty owners."""
    initial=simulate_stock(residents,destination_capacity=free_capacity,policies=[])
    if type(gains_per_resident) not in (tuple,list) or len(gains_per_resident)!=2:raise ValueError('two per-current-resident gains required')
    gains=tuple(_exact(v,'per resident gain') for v in gains_per_resident)
    if min(gains)<0:raise ValueError('nonnegative gains required')
    counts=[len(ids) for ids in initial['final_origin_ids']]
    total_gains=tuple(_exact(gains[i]*counts[i],'aggregate gain',RESULT_BITS) for i in (0,1))
    utilities={};moves={}
    for profile in PROFILES:
        step=simulate_stock(residents,destination_capacity=free_capacity,policies=[profile])
        utilities[profile]=tuple(_exact(F(step['final_remaining_owner_pv'][i])+(total_gains[i] if profile[i]=='D' else 0),'decision utility',RESULT_BITS) for i in (0,1))
        moves[profile]=step['final_destination_ids']
    return dict(owner_counts=counts,extraction_gain_if_D=total_gains,payoffs=utilities,counterfactual_departure_ids=moves)


def simulate_coupled(residents, *, destination_capacity, gains_per_resident, initial_profile='HH', epsilon=F(1,10), ticks=10, seed=0):
    if type(initial_profile) is not str or initial_profile not in PROFILES:raise ValueError('valid initial joint profile required')
    if type(ticks) is not int or not 0<=ticks<=MAX_TICKS:raise ValueError('ticks requires integer in [0,100]')
    if type(seed) is not int or not 0<=seed<2**64:raise ValueError('seed requires unsigned 64-bit integer')
    if type(epsilon) not in (int,F):raise ValueError('exact epsilon required')
    epsilon=F(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:raise ValueError('epsilon in (0,1] with denominator at most 32 bits required')
    initial=simulate_stock(residents,destination_capacity=destination_capacity,policies=[])
    # Validate gains even for zero ticks.
    current_decision(residents,free_capacity=destination_capacity,gains_per_resident=gains_per_resident)
    remaining=[dict(r,owner_pv=F(r['owner_pv'])) for r in initial['inputs']['residents']]
    destination=[];history=[];profile=initial_profile;rng=random.Random(seed)
    initial_pv=tuple(map(F,initial['initial_owner_pv']));cumulative=[F(0),F(0)]
    for tick in range(1,ticks+1):
        free=destination_capacity-len(destination);decision=current_decision(remaining,free_capacity=free,gains_per_resident=gains_per_resident)
        owner=rng.randrange(2)
        alternatives=[action+profile[1] if owner==0 else profile[0]+action for action in 'HD']
        values=[decision['payoffs'][p][owner] for p in alternatives];best=[a for a,v in zip('HD',values) if v==max(values)]
        probabilities=tuple(epsilon/2+((1-epsilon)/len(best) if action in best else 0) for action in 'HD')
        denominator=lcm(*(p.denominator for p in probabilities))
        if denominator.bit_length()>64:raise ValueError('action sampler denominator exceeds 64 bits')
        draw=rng.randrange(denominator);action='H' if draw<probabilities[0]*denominator else 'D'
        revised=action+profile[1] if owner==0 else profile[0]+action
        step=simulate_stock(remaining,destination_capacity=free,policies=[revised]);new_ids=step['final_destination_ids']
        moved=set(new_ids);destination.extend(new_ids)
        pre_ids=[[r['id'] for r in remaining if r['owner']==i] for i in (0,1)]
        remaining=[r for r in remaining if r['id'] not in moved]
        for i in (0,1):cumulative[i]=_exact(cumulative[i]+F(step['total_lost_owner_pv'][i]),'cumulative PV',RESULT_BITS)
        if len(remaining)+len(destination)!=initial['initial_resident_count'] or any(F(step['final_remaining_owner_pv'][i])+cumulative[i]!=initial_pv[i] for i in (0,1)):
            raise ValueError('coupled stock accounting failed')
        history.append(dict(tick=tick,pre_profile=profile,pre_origin_ids=pre_ids,free_slots_before=free,
            decision=decision,selected_owner=owner,best_response_actions=best,action_probabilities_H_D=probabilities,
            chosen_action=action,post_profile=revised,new_departure_ids=new_ids,new_lost_owner_pv=step['total_lost_owner_pv'],
            post_origin_ids=step['final_origin_ids'],destination_ids=list(destination),remaining_owner_pv=step['final_remaining_owner_pv'],cumulative_lost_owner_pv=tuple(cumulative)))
        profile=revised
    inputs=dict(residents=initial['inputs']['residents'],destination_capacity=destination_capacity,gains_per_resident=tuple(gains_per_resident),initial_profile=initial_profile,epsilon=epsilon,ticks=ticks,seed=seed)
    return _jsonable(dict(schema='institutional-lab/coupled-exit-revision/v1',inputs=inputs,input_sha256=_hash(inputs),history=history,
        initial_owner_pv=initial_pv,final_origin_ids=[[r['id'] for r in remaining if r['owner']==i] for i in (0,1)],
        final_destination_ids=destination,final_profile=profile,total_lost_owner_pv=tuple(cumulative),
        assumptions=['Each tick recomputes exact myopic utilities on current rosters/free slots, updates one uniformly chosen owner, then realizes simultaneous exits.',
            'D incentive equals explicit gain per CURRENT resident times current owner count; empty rosters have zero gain and utility.',
            'Fixed expected PV labels are debited once on moves; decision utilities are not accumulated fiscal cash or full dynamic optimization.'],
        limitations=['State-dependent process with irreversible stocks, not the earlier fixed-four-state stationary chain.',
            'Primary outcomes are resident rosters and occupancy. Policies after emptying do not measure institutional success or welfare.',
            'No calibrated calendar timing, observed behavior, causal regime inference or whole-society validation.'],whole_society_validated=False))
