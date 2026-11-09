"""Exact bounded distribution of policy revision with irreversible resident stocks."""
from fractions import Fraction as F
from .coupled_exit_revision import current_decision,PROFILES
from .shared_exit_stock import simulate_stock
from .shared_exit_game import _exact,RESULT_BITS
from .empirical_exit_game import _jsonable,_hash

MAX_RESIDENTS=4
MAX_TICKS=20


def exact_distribution(residents, *, destination_capacity, gains_per_resident, initial_profile='HH',epsilon=F(1,10),ticks=10):
    if type(residents) not in (list,tuple) or len(residents)>MAX_RESIDENTS:raise ValueError('exact distribution supports at most 4 residents')
    if type(ticks) is not int or not 0<=ticks<=MAX_TICKS:raise ValueError('exact ticks must be integer in [0,20]')
    if type(initial_profile) is not str or initial_profile not in PROFILES:raise ValueError('valid initial profile required')
    if type(epsilon) not in (int,F):raise ValueError('exact epsilon required')
    epsilon=F(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:raise ValueError('epsilon in (0,1] with at most 32-bit denominator required')
    initial=simulate_stock(residents,destination_capacity=destination_capacity,policies=[])
    current_decision(residents,free_capacity=destination_capacity,gains_per_resident=gains_per_resident)
    canonical=[dict(r,owner_pv=F(r['owner_pv'])) for r in initial['inputs']['residents']]
    n=len(canonical);full=(1<<n)-1;cache={}
    def bounded(value):return _exact(value,'exact distribution result',RESULT_BITS)
    def branches(mask,profile):
        if mask not in cache:
            remaining=[r for i,r in enumerate(canonical) if mask&(1<<i)]
            free=destination_capacity-(n-mask.bit_count())
            if free<0:raise ValueError('unreachable overcapacity state')
            decision=current_decision(remaining,free_capacity=free,gains_per_resident=gains_per_resident)
            moves={p:set(ids) for p,ids in decision['counterfactual_departure_ids'].items()}
            cache[mask]=(decision,{p:mask & ~sum(1<<i for i,r in enumerate(canonical) if r['id'] in ids) for p,ids in moves.items()})
        decision,next_masks=cache[mask];result=[]
        for owner in (0,1):
            choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD']
            values=[decision['payoffs'][p][owner] for p in choices];maximum=max(values);ties=sum(v==maximum for v in values)
            for p,value in zip(choices,values):
                probability=(epsilon/2+((1-epsilon)/ties if value==maximum else 0))/2
                result.append(((next_masks[p],p),probability))
        return result
    distribution={(full,initial_profile):F(1)}
    for _ in range(ticks):
        following={}
        for (mask,profile),weight in distribution.items():
            for state,probability in branches(mask,profile):
                following[state]=bounded(following.get(state,F(0))+bounded(weight*probability))
        distribution=following
        if sum(distribution.values())!=1:raise ValueError('exact probability conservation failed')
    occupancy={k:F(0) for k in range(min(n,destination_capacity)+1)}
    moved=[F(0)]*n;expected_counts=[F(0),F(0)];expected_loss=[F(0),F(0)];states=[]
    for (mask,profile),probability in sorted(distribution.items()):
        count=n-mask.bit_count()
        if count>destination_capacity:raise ValueError('state exceeds destination capacity')
        occupancy[count]=bounded(occupancy[count]+probability)
        states.append(dict(remaining_mask=mask,profile=profile,probability=probability,
            remaining_ids=[r['id'] for i,r in enumerate(canonical) if mask&(1<<i)]))
        for i,r in enumerate(canonical):
            if mask&(1<<i):expected_counts[r['owner']]=bounded(expected_counts[r['owner']]+probability)
            else:
                moved[i]=bounded(moved[i]+probability)
                expected_loss[r['owner']]=bounded(expected_loss[r['owner']]+bounded(probability*r['owner_pv']))
    expected_occupancy=bounded(sum((k*p for k,p in occupancy.items()),F(0)))
    if sum(expected_counts)+expected_occupancy!=n or sum(moved)!=expected_occupancy:raise ValueError('expected stock conservation failed')
    inputs=dict(residents=initial['inputs']['residents'],destination_capacity=destination_capacity,gains_per_resident=tuple(gains_per_resident),initial_profile=initial_profile,epsilon=epsilon,ticks=ticks)
    return _jsonable(dict(schema='institutional-lab/coupled-exit-distribution/v1',inputs=inputs,input_sha256=_hash(inputs),
        canonical_resident_ids=[r['id'] for r in canonical],states=states,probability_mass=sum(distribution.values()),
        destination_occupancy_distribution={str(k):v for k,v in occupancy.items()},per_resident_moved_probability={r['id']:moved[i] for i,r in enumerate(canonical)},
        expected_origin_counts=expected_counts,expected_destination_occupancy=expected_occupancy,expected_cumulative_removed_owner_pv=expected_loss,
        limitations=['Exact finite conditional probability under stipulated myopic rule, not empirical uncertainty or identified behavior.',
            'State includes shrinking rosters and policies; no fixed-four-state stationary law, releases or replacements.',
            'Fixed PV labels are counted once on removal, not cash flow or resident welfare. Ticks are not calendar time.'],
        whole_society_validated=False,calendar_time_calibrated=False))
