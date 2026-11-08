"""Exact signed owner-loss envelopes under common priority and bounded values.

Conditional structural assay, not observed values, priority or migration effects.
"""
from fractions import Fraction
from itertools import combinations
from .empirical_exit_capacity import _rational, capacity_bounds
from .empirical_exit_game import _jsonable, _hash, classify


def _priority_vertices(low, high, al, au, cap):
    lower=max(Fraction(0),al-(1-high));upper=min(high,au)
    lines=[(1,0,v) for v in (Fraction(0),low,cap)]
    lines += [(0,1,v) for v in (Fraction(0),high-low,cap)]
    lines += [(1,1,v) for v in (lower,upper,cap)]
    points=set()
    for (a,b,c),(e,f,g) in combinations(lines,2):
        determinant=a*f-b*e
        if not determinant: continue
        x,d=(c*f-b*g)/determinant,(a*g-c*e)/determinant
        if 0<=x<=low and 0<=d<=high-low and lower<=x+d<=upper:
            points.add((x,d))
    return sorted(points)


def _losses(x,d,cap,vlow,vhigh):
    a,b=min(cap,x),min(cap,x+d)
    z=max(Fraction(0),b-d)
    return (vlow*b-vhigh*a+(vhigh-vlow)*z,
            vhigh*b-vlow*a-(vhigh-vlow)*z)


def evaluate_priority_values(profile, *, low_demand_share, high_demand_share,
        adult_equivalent_mass, moving_cost_usd, slots, owner_value_lower,
        owner_value_upper, extraction_gain_pv, assume_emergency_capacity_transfers=False):
    """Common action-invariant priority with unknown fixed bounded owner values.

    Loss is high-action departed value minus low-action departed value, which
    may be negative even though admitted counts cannot decrease.
    """
    if assume_emergency_capacity_transfers is not True:
        raise ValueError('explicit emergency-to-relocation transfer assumption required')
    raw=dict(low_demand_share=low_demand_share,high_demand_share=high_demand_share,
        adult_equivalent_mass=adult_equivalent_mass,moving_cost_usd=moving_cost_usd,
        slots=slots,owner_value_lower=owner_value_lower,owner_value_upper=owner_value_upper,
        extraction_gain_pv=extraction_gain_pv)
    inputs={key:_rational(value,key) for key,value in raw.items()}
    low,high=inputs['low_demand_share'],inputs['high_demand_share']
    mass,cap=inputs['adult_equivalent_mass'],inputs['slots']
    vl,vu=inputs['owner_value_lower'],inputs['owner_value_upper']
    gain=inputs['extraction_gain_pv']
    if not low<=high<=1: raise ValueError('nested demand requires 0 <= low <= high <= 1')
    if mass<=0: raise ValueError('positive normalized mass required')
    if vl>vu: raise ValueError('owner value bounds must be ordered')
    cap/=mass
    capacity=capacity_bounds(profile,inputs['moving_cost_usd'])
    al,au=(Fraction(capacity[k]) for k in ('lower_share_fraction','upper_share_fraction'))
    points=_priority_vertices(low,high,al,au,cap)
    if not points: raise ValueError('no feasible demand-affordability table')
    lower_point=min(points,key=lambda p:_losses(*p,cap,vl,vu)[0])
    upper_point=max(points,key=lambda p:_losses(*p,cap,vl,vu)[1])
    bounds=(_losses(*lower_point,cap,vl,vu)[0]*mass,
            _losses(*upper_point,cap,vl,vu)[1]*mass)
    # Translate all quantities equally before using the existing nonnegative
    # classification function; the comparison/equality relations are unchanged.
    shift=max(Fraction(0),-bounds[0])
    classification=classify(gain+shift,bounds[0]+shift,bounds[1]+shift)
    def witness(point,is_lower):
        x,d=point;a,b=min(cap,x),min(cap,x+d);z=max(Fraction(0),b-d)
        affordability=max(al,x+d);y=affordability-x-d
        high_only,low_only=b-z,a-z
        high_value,low_value=(vl,vu) if is_lower else (vu,vl)
        # Priority rank blocks are strict; arbitrary strict ordering within
        # each block realizes these normalized aggregate selections.
        groups=[dict(group='overlap_low',share=z,owner_pv=vl,low_selected=True,high_selected=True),
                dict(group='high_only_incremental',share=high_only,owner_pv=high_value,low_selected=False,high_selected=True),
                dict(group='low_only_displaced',share=low_only,owner_pv=low_value,low_selected=True,high_selected=False),
                dict(group='unselected_low',share=x-a,owner_pv=vl,low_selected=False,high_selected=False),
                dict(group='unselected_incremental',share=d-high_only,owner_pv=vl,low_selected=False,high_selected=False)]
        loss=(high_only*high_value-low_only*low_value)*mass
        return dict(table_shares=((x,d,y),(low-x,high-low-d,1-high-y)),
            affordability_share=affordability,low_admitted_share=a,high_admitted_share=b,
            overlap_share=z,high_only_share=high_only,low_only_share=low_only,
            incremental_departure_mass=(b-a)*mass,
            low_departure_mass=a*mass,high_departure_mass=b*mass,
            priority_order=groups,other_people_owner_pv=vl,
            net_owner_loss_pv=loss,high_minus_low_payoff_pv=gain-loss)
    return _jsonable(dict(schema='institutional-lab/priority-bounded-value-exit/v1',
        inputs=inputs,input_sha256=_hash(inputs),profile_sha256=_hash(profile),
        profile_status='schema_checked_supplied_profile_not_source_authenticated',
        capacity_transfer_assumed=True,affordability_capacity=capacity,
        units=dict(mass='normalized adult-equivalent mass, not statistical sample size',
                   cost='nominal USD',utility='not supplied; demand margins stipulated',
                   owner_value='fixed individual net PV in common stipulated currency per adult-equivalent',
                   owner_loss='signed difference of departed net PV, high action minus low action'),
        net_owner_loss_pv=bounds,high_minus_low_payoff_pv=(gain-bounds[1],gain-bounds[0]),
        classification=classification,witnesses=dict(lower=witness(lower_point,True),upper=witness(upper_point,False)),
        witness_axes=dict(rows=('affordable','not_affordable'),columns=('low_demand','incremental_demand','outside_high_demand')),
        optimizer=dict(method='exact rational vertices partitioned at x=s, x+d=s and d=s',candidate_vertex_count=len(points)),
        assumptions=[
            'Nested stipulated demand shares; same population, common cost and affordability under both actions.',
            'Emergency savings capacity transfers to relocation affordability by explicit assumption, not identified evidence.',
            'Affordable willing departures are permitted; additional legal, information and practical frictions are absent.',
            'Same work-conserving admission cap and common action-invariant strict priority order under both actions.',
            'Each individual has a fixed action-invariant nonnegative net owner PV within the supplied bounds; its association with priority, demand and affordability is unknown.',
            'No replacement benefits or double-counted gross receipts are added.',
        ],limitations=[
            'Selection changes compare counterfactual actions on the same population; low-only departures are not actual return migrations.',
            'Nondecreasing departed counts do not imply nondecreasing departed value when low-demand applicants are displaced.',
            'Witness priority blocks construct aggregate feasibility, not observed identities, willingness, value or priority estimates.',
            'No empirical relocation transport, causal institutional effect, confidence interval, ESS or whole-society validity is established.',
            'No new Lean theorem or finite-person executable refinement is claimed; old homogeneous and nested-demand assays are unchanged.',
        ]))
