"""Actual one-time relocation into a persistent-capacity destination stock."""
from fractions import Fraction as F
from .shared_exit_game import _exact,MAX_RESIDENTS,RESULT_BITS
from .empirical_exit_game import _hash,_jsonable

MAX_TICKS=100


def simulate_stock(residents, *, destination_capacity, policies):
    """Explicit exogenous HH/HD/DH/DD schedule; no releases or replacements."""
    if type(residents) not in (list,tuple) or len(residents)>MAX_RESIDENTS:raise ValueError('at most 12 residents required')
    if type(destination_capacity) is not int or not 0<=destination_capacity<=MAX_RESIDENTS:raise ValueError('integer destination capacity in [0,12] required')
    if type(policies) not in (list,tuple) or len(policies)>MAX_TICKS or any(type(p) is not str or p not in ('HH','HD','DH','DD') for p in policies):
        raise ValueError('explicit sequence of at most 100 joint policies required')
    keys={'id','owner','owner_pv','affordable','demand_H','demand_D','priority'}
    records=[];ids=set();priorities=set()
    for r in residents:
        if type(r) is not dict or set(r)!=keys:raise ValueError('exact resident schema required')
        label=r['id']
        if type(label) is not str or not 1<=len(label)<=64 or not label.isascii() or not all(c.isalnum() or c in '_-' for c in label) or label in ids:raise ValueError('unique bounded ASCII identifier required')
        ids.add(label)
        if type(r['owner']) is not int or r['owner'] not in (0,1):raise ValueError('owner must be integer 0 or 1')
        priority=r['priority']
        if type(priority) is not int or not 0<=priority<=1000000 or priority in priorities:raise ValueError('unique bounded priorities required')
        priorities.add(priority)
        if any(type(r[k]) is not bool for k in ('affordable','demand_H','demand_D')):raise ValueError('boolean flags required')
        if r['demand_H'] and not r['demand_D']:raise ValueError('nested demand required')
        value=_exact(r['owner_pv'],'owner PV')
        if value<0:raise ValueError('nonnegative owner PV required')
        records.append(dict(r,owner_pv=value))
    records.sort(key=lambda r:r['priority'])
    def totals(group):
        return tuple(_exact(sum((r['owner_pv'] for r in group if r['owner']==i),F(0)),'aggregate PV',RESULT_BITS) for i in (0,1))
    initial=totals(records);remaining=list(records);destination=[];history=[]
    for tick,policy in enumerate(policies,1):
        eligible=[r for r in remaining if r['affordable'] and r['demand_'+policy[r['owner']]]]
        available=destination_capacity-len(destination);moving=eligible[:available];moving_ids={r['id'] for r in moving}
        remaining=[r for r in remaining if r['id'] not in moving_ids];destination.extend(moving)
        remaining_pv=totals(remaining);departed_pv=totals(destination)
        if len(remaining)+len(destination)!=len(records) or any(remaining_pv[i]+departed_pv[i]!=initial[i] for i in (0,1)):
            raise ValueError('ledger conservation failed')
        history.append(dict(tick=tick,policy=policy,available_slots_before=available,eligible_remaining_ids=[r['id'] for r in eligible],
            new_departure_ids=[r['id'] for r in moving],new_lost_owner_pv=totals(moving),
            origin_remaining_ids=[[r['id'] for r in remaining if r['owner']==i] for i in (0,1)],
            destination_ids=[r['id'] for r in destination],destination_occupancy=len(destination),
            remaining_owner_pv=remaining_pv,cumulative_lost_owner_pv=departed_pv))
    inputs=dict(residents=records,destination_capacity=destination_capacity,policies=list(policies))
    return _jsonable(dict(schema='institutional-lab/shared-exit-stock/v1',inputs=inputs,input_sha256=_hash(inputs),
        initial_resident_count=len(records),initial_owner_pv=initial,history=history,
        final_origin_ids=[[r['id'] for r in remaining if r['owner']==i] for i in (0,1)],
        final_destination_ids=[r['id'] for r in destination],final_remaining_owner_pv=totals(remaining),total_lost_owner_pv=totals(destination),
        assumptions=['Destination slots are occupied persistently; no release, return, arrival, replacement or owner reassignment.',
            'Each tick applies an exogenous simultaneous joint policy to current origin residents; fixed global strict priority allocates only free destination slots.',
            'Owner PV labels remain fixed decision-date expected values, debited once on first move; not repeated cash charges or a tick-by-tick discounted reward process.'],
        limitations=['Policy schedule is not endogenous best response, equilibrium behavior or an empirical forecast.',
            'No destination fiscal value, resident welfare, calendar-time calibration or causal institutional claim.'],
        whole_society_validated=False,calendar_time_calibrated=False))
