"""Exact conditional common-priority owner-loss bounds with a cohort mean budget."""
from fractions import Fraction
from itertools import combinations
from .empirical_exit_capacity import _rational
from .empirical_exit_game import _jsonable, _hash, classify
from .empirical_exit_priority import evaluate_priority_values


def _mean_vertices(low,high,al,au,cap,t):
    lower=max(Fraction(0),al-(1-high));upper=min(high,au)
    lines=[(1,0,v) for v in (Fraction(0),low,cap,t,1-t)]
    lines += [(0,1,v) for v in (Fraction(0),high-low,cap,t,1-t)]
    lines += [(1,1,v) for v in (lower,upper,cap,cap+t,cap+1-t)]
    points=set()
    for (a,b,c),(e,f,g) in combinations(lines,2):
        det=a*f-b*e
        if not det:continue
        x,d=(c*f-b*g)/det,(a*g-c*e)/det
        if 0<=x<=low and 0<=d<=high-low and lower<=x+d<=upper:points.add((x,d))
    return sorted(points)


def _budget_bounds(p,q,vl,vu,mean):
    width=vu-vl;extra=mean-vl;base=vl*(p-q)
    return (base+max(Fraction(0),extra-(1-p)*width)-min(extra,q*width),
            base+min(extra,p*width)-max(Fraction(0),extra-(1-q)*width))


def evaluate_mean_priority_values(profile, *, low_demand_share, high_demand_share,
        adult_equivalent_mass, moving_cost_usd, slots, owner_value_lower,
        owner_value_upper, owner_value_mean, extraction_gain_pv,
        assume_emergency_capacity_transfers=False):
    """Add a fixed whole-cohort mean constraint, not an estimated selected mean."""
    old=evaluate_priority_values(profile,low_demand_share=low_demand_share,high_demand_share=high_demand_share,
        adult_equivalent_mass=adult_equivalent_mass,moving_cost_usd=moving_cost_usd,slots=slots,
        owner_value_lower=owner_value_lower,owner_value_upper=owner_value_upper,extraction_gain_pv=extraction_gain_pv,
        assume_emergency_capacity_transfers=assume_emergency_capacity_transfers)
    inputs={key:Fraction(value) for key,value in old['inputs'].items()}
    mean=_rational(owner_value_mean,'owner_value_mean')
    vl,vu=inputs['owner_value_lower'],inputs['owner_value_upper']
    if not vl<=mean<=vu:raise ValueError('cohort mean must be inside owner value bounds')
    inputs['owner_value_mean']=mean
    low,high,mass=inputs['low_demand_share'],inputs['high_demand_share'],inputs['adult_equivalent_mass']
    cap=inputs['slots']/mass;gain=inputs['extraction_gain_pv']
    al,au=(Fraction(old['affordability_capacity'][key]) for key in ('lower_share_fraction','upper_share_fraction'))
    width=vu-vl;extra=mean-vl;t=extra/width if width else Fraction(0)
    points=_mean_vertices(low,high,al,au,cap,t)
    def groups(point):
        x,d=point;a,b=min(cap,x),min(cap,x+d);z=max(Fraction(0),b-d)
        return a,b,z,b-z,a-z
    def losses(point):
        _,_,_,p,q=groups(point)
        return _budget_bounds(p,q,vl,vu,mean)
    lower=min(points,key=lambda point:losses(point)[0]);upper=max(points,key=lambda point:losses(point)[1])
    bounds=(losses(lower)[0]*mass,losses(upper)[1]*mass)
    shift=max(Fraction(0),-bounds[0])
    def witness(point,is_lower):
        x,d=point;a,b,z,p,q=groups(point);r=1-p-q
        shares=dict(positive=p,negative=q,neutral=r)
        allocations={key:Fraction(0) for key in shares};remaining=extra
        order=('negative','neutral','positive') if is_lower else ('positive','neutral','negative')
        for key in order:
            allocations[key]=min(remaining,shares[key]*width);remaining-=allocations[key]
        if remaining:raise ValueError('infeasible cohort value budget')
        values={key:vl+allocations[key]/share if share else vl for key,share in shares.items()}
        affordability=max(al,x+d);y=affordability-x-d
        priority=[dict(group='overlap_low',share=z,owner_pv=values['neutral'],low_selected=True,high_selected=True),
                  dict(group='high_only_incremental',share=p,owner_pv=values['positive'],low_selected=False,high_selected=True),
                  dict(group='low_only_displaced',share=q,owner_pv=values['negative'],low_selected=True,high_selected=False),
                  dict(group='unselected_low',share=x-a,owner_pv=values['neutral'],low_selected=False,high_selected=False),
                  dict(group='unselected_incremental',share=d-p,owner_pv=values['neutral'],low_selected=False,high_selected=False)]
        loss=(p*values['positive']-q*values['negative'])*mass
        return dict(table_shares=((x,d,y),(low-x,high-low-d,1-high-y)),affordability_share=affordability,
            low_admitted_share=a,high_admitted_share=b,overlap_share=z,high_only_share=p,low_only_share=q,
            low_departure_mass=a*mass,high_departure_mass=b*mass,incremental_departure_mass=(b-a)*mass,
            priority_order=priority,other_people_share=1-x-d,other_people_owner_pv=values['neutral'],
            value_budget=dict(group_shares=shares,extra_per_cohort_share=allocations,group_owner_pv=values,
                              allocation_order=order,required_extra=extra,
                              achieved_cohort_mean=sum(shares[k]*values[k] for k in shares)),
            net_owner_loss_pv=loss,high_minus_low_payoff_pv=gain-loss)
    return _jsonable(dict(schema='institutional-lab/priority-mean-value-exit/v1',inputs=inputs,
        input_sha256=_hash(inputs),profile_sha256=old['profile_sha256'],profile_status=old['profile_status'],
        capacity_transfer_assumed=True,affordability_capacity=old['affordability_capacity'],units=old['units'],
        net_owner_loss_pv=bounds,high_minus_low_payoff_pv=(gain-bounds[1],gain-bounds[0]),
        classification=classify(gain+shift,bounds[0]+shift,bounds[1]+shift),
        witnesses=dict(lower=witness(lower,True),upper=witness(upper,False)),witness_axes=old['witness_axes'],
        without_mean_comparator=dict(net_owner_loss_pv=old['net_owner_loss_pv'],classification=old['classification']),
        optimizer=dict(method='exact rational polygon vertices with admission and mean-budget hinge partitions',candidate_vertex_count=len(points)),
        assumptions=old['assumptions']+['The action-invariant mean owner PV across the entire normalized cohort equals the supplied scenario value, including nonapplicants and unaffordable adults.'],
        limitations=old['limitations']+['The supplied cohort mean is not an empirical estimate or an identified mean among movers; it is an additional structural scenario restriction.']))
