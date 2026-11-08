"""Sharp divisible-mass exit bounds preserving the fixed three-state value law."""
from fractions import Fraction as F
from itertools import combinations
from .empirical_labor_exit_bridge import _exact, MAX_RESULT_BITS
from .empirical_exit_capacity import capacity_bounds
from .empirical_exit_game import _hash,_jsonable,classify
from .empirical_exit_mean_value import evaluate_mean_priority_values

STATES=('E','U','N')


def _tail_allocation(values,weights,mass,upper=False):
    allocation=[F(0)]*3;remaining=mass
    for i in sorted(range(3),key=lambda i:(values[i],i),reverse=upper):
        take=min(remaining,weights[i]);allocation[i]=take;remaining-=take
    if remaining:raise ValueError('tail mass exceeds support mass')
    return tuple(allocation)


def _vertices(low,high,al,au,cap,cuts):
    lower=max(F(0),al-(1-high));upper=min(high,au)
    lines=[(1,0,v) for v in {F(0),low,cap,*cuts}]
    lines += [(0,1,v) for v in {F(0),high-low,cap,*cuts}]
    lines += [(1,1,v) for v in {lower,upper,cap,*(cap+t for t in cuts)}]
    points=set()
    for (a,b,c),(e,f,g) in combinations(lines,2):
        determinant=a*f-b*e
        if not determinant:continue
        x,d=(c*f-b*g)/determinant,(a*g-c*e)/determinant
        if 0<=x<=low and 0<=d<=high-low and lower<=x+d<=upper:points.add((x,d))
    return sorted(points)


def evaluate_finite_support_exit(profile,*,state_values,state_shares,low_demand_share,high_demand_share,
        adult_equivalent_mass,moving_cost_usd,slots,extraction_gain_pv,departure_allowed=True,
        assume_emergency_capacity_transfers=False):
    if assume_emergency_capacity_transfers is not True:raise ValueError('explicit capacity transfer assumption required')
    if type(departure_allowed) is not bool:raise ValueError('departure_allowed must be boolean')
    if not isinstance(state_values,(list,tuple)) or len(state_values)!=3 or not isinstance(state_shares,(list,tuple)) or len(state_shares)!=3:
        raise ValueError('exactly three state-labeled values and shares required')
    values=tuple(_exact(v,'state value',bits=MAX_RESULT_BITS) for v in state_values)
    weights=tuple(_exact(v,'state share') for v in state_shares)
    if any(v<0 for v in values+weights) or sum(weights)!=1:raise ValueError('nonnegative values and normalized shares required')
    numeric={key:_exact(value,key) for key,value in dict(low_demand_share=low_demand_share,high_demand_share=high_demand_share,
        adult_equivalent_mass=adult_equivalent_mass,moving_cost_usd=moving_cost_usd,slots=slots,extraction_gain_pv=extraction_gain_pv).items()}
    low,high,mass=numeric['low_demand_share'],numeric['high_demand_share'],numeric['adult_equivalent_mass']
    if any(v<0 for v in numeric.values()) or not low<=high<=1 or mass<=0:raise ValueError('ordered demand shares, positive mass, nonnegative scenario values required')
    cap=numeric['slots']/mass if departure_allowed else F(0)
    capacity=capacity_bounds(profile,numeric['moving_cost_usd']);al,au=(F(capacity[key]) for key in ('lower_share_fraction','upper_share_fraction'))
    cumulative=F(0);cuts={F(0),F(1)}
    for i in sorted(range(3),key=lambda i:(values[i],i)):
        cumulative+=weights[i];cuts.update((cumulative,1-cumulative))
    vertices=_vertices(low,high,al,au,cap,cuts)
    def groups(point):
        x,d=point;a,b=min(cap,x),min(cap,x+d);z=max(F(0),b-d)
        return a,b,z,b-z,a-z
    def allocation(point,upper):
        _,_,_,p,q=groups(point)
        positive=_tail_allocation(values,weights,p,upper)
        # Allocate negative tail from remaining mass to avoid overlap within tied states.
        residual=tuple(w-v for w,v in zip(weights,positive))
        negative=_tail_allocation(values,residual,q,not upper)
        return positive,negative
    def loss(point,upper):
        pos,neg=allocation(point,upper)
        return mass*sum(value*(p-q) for value,p,q in zip(values,pos,neg))
    low_point=min(vertices,key=lambda p:loss(p,False));high_point=max(vertices,key=lambda p:loss(p,True))
    bounds=(loss(low_point,False),loss(high_point,True));gain=numeric['extraction_gain_pv'];shift=max(F(0),-bounds[0])
    def witness(point,upper):
        x,d=point;a,b,z,p,q=groups(point);affordability=max(al,x+d);y=affordability-x-d
        positive,negative=allocation(point,upper);neutral=[w-v-n for w,v,n in zip(weights,positive,negative)]
        def take_neutral(amount):
            allocation=[F(0)]*3
            for i in range(3):
                take=min(amount,neutral[i]);allocation[i]=take;neutral[i]-=take;amount-=take
            if amount:raise ValueError('neutral witness allocation failed')
            return tuple(allocation)
        definitions=[('overlap_low',z,0,0,True,True,None),
            ('high_only_incremental',p,0,1,False,True,positive),
            ('low_only_displaced',q,0,0,True,False,negative),
            ('unselected_low',x-a,0,0,False,False,None),
            ('unselected_incremental',d-p,0,1,False,False,None),
            ('affordable_outside_high',y,0,2,False,False,None),
            ('unaffordable_low',low-x,1,0,False,False,None),
            ('unaffordable_incremental',high-low-d,1,1,False,False,None),
            ('unaffordable_outside_high',1-high-y,1,2,False,False,None)]
        table=[[[F(0)]*3 for _ in range(2)] for _ in range(3)];blocks=[]
        for name,share,aff,demand,low_selected,high_selected,assigned in definitions:
            assigned=take_neutral(share) if assigned is None else assigned
            for i,v in enumerate(assigned):table[i][aff][demand]+=v
            blocks.append(dict(group=name,share=share,state_shares=assigned,affordability_row=aff,demand_column=demand,
                low_selected=low_selected,high_selected=high_selected,owner_value_total_per_cohort=sum(v*m for v,m in zip(values,assigned))))
        if any(neutral):raise ValueError('unused neutral witness mass')
        return dict(state_affordability_demand_table=table,priority_order=blocks,state_values=values,
            affordability_share=affordability,low_admitted_share=a,high_admitted_share=b,overlap_share=z,
            high_only_share=p,low_only_share=q,net_owner_loss_pv=loss(point,upper),
            high_minus_low_payoff_pv=gain-loss(point,upper))
    supported=[v for w,v in zip(weights,values) if w];mean=sum(w*v for w,v in zip(weights,values))
    mean_outer=evaluate_mean_priority_values(profile,**{k:v for k,v in numeric.items() if k!='slots'},
        slots=cap*mass,owner_value_lower=min(supported),owner_value_upper=max(supported),owner_value_mean=mean,
        assume_emergency_capacity_transfers=True)
    inputs=dict(state_values=values,state_shares=weights,**numeric,departure_allowed=departure_allowed)
    return _jsonable(dict(schema='institutional-lab/finite-support-priority-exit/v1',inputs=inputs,input_sha256=_hash(inputs),
        profile_sha256=mean_outer['profile_sha256'],profile_status=mean_outer['profile_status'],
        affordability_capacity=capacity,net_owner_loss_pv=bounds,high_minus_low_payoff_pv=(gain-bounds[1],gain-bounds[0]),
        classification=classify(gain+shift,bounds[0]+shift,bounds[1]+shift),
        witnesses=dict(lower=witness(low_point,False),upper=witness(high_point,True)),
        axes=dict(states=STATES,affordability=('affordable','not_affordable'),demand=('low','incremental','outside_high')),
        mean_only_outer_comparator=dict(net_owner_loss_pv=mean_outer['net_owner_loss_pv'],classification=mean_outer['classification'],assay_sha256=_hash(mean_outer)),
        optimizer=dict(tail_breakpoints=sorted(cuts),candidate_vertex_count=len(vertices),method='exact quantile tails and rational polygon partition'),
        scope='Sharp only for divisible normalized mass with fixed3-state value law and unknown associations under stated assumptions; not finite-person or empirically identified joint bounds',
        units=mean_outer['units'],capacity_transfer_assumed=True,
        assumptions=mean_outer['assumptions']+['The complete state-labeled value distribution and its shares are fixed; individuals retain their state-derived value in both counterfactual actions.'],
        limitations=['No observed affordability/demand/state/priority joint is identified; witness splitting is fractional population mass, not physical people.',
            'No new Lean theorem, causal institutional ranking, actual migration inference or whole-society validation.',
            'Values may be conditional expected PVs, not realized fiscal paths; their origin must remain explicit in any bridge.']))
