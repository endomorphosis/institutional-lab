"""Exact tiny coupled exit process with survivor-only labor-state evolution."""
from fractions import Fraction as F
from .labor_coupling import transport
from .coupled_exit_revision import current_decision,PROFILES
from .exit_admission import admission_decision,RULES
from .shared_exit_stock import simulate_stock
from .shared_exit_game import _exact,RESULT_BITS
from .empirical_exit_game import _hash,_jsonable

STATES=('E','U','N','outside')
MAX_TICKS=3


def _evolving_engine(residents, *, initial_labor_states, labor_matrix, state_owner_values,
                          destination_capacity,gains_per_resident,coupling='independent',admission_rule='priority',state_value_schedule=None,fiscal_spec=None,fiscal_moments=False,epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(admission_rule) is not str or admission_rule not in RULES:raise ValueError('declared admission rule required')
    if type(residents) not in (tuple,list) or len(residents)>2:raise ValueError('at most two residents supported')
    if type(ticks) is not int or not 0<=ticks<=MAX_TICKS:raise ValueError('integer ticks in [0,3] required')
    if type(initial_profile) is not str or initial_profile not in PROFILES:raise ValueError('valid initial profile required')
    if type(epsilon) not in (int,F):raise ValueError('exact epsilon required')
    epsilon=F(epsilon)
    if not 0<epsilon<=1 or epsilon.denominator.bit_length()>32:raise ValueError('epsilon in (0,1] with 32-bit denominator required')
    if type(labor_matrix) not in (tuple,list) or len(labor_matrix)!=3:raise ValueError('exact 3x3 matrix required')
    matrix=[]
    for row in labor_matrix:
        if type(row) not in (tuple,list) or len(row)!=3:raise ValueError('exact 3x3 matrix required')
        converted=tuple(_exact(v,'labor probability',32) for v in row)
        if min(converted)<0 or sum(converted)!=1:raise ValueError('exact stochastic labor rows required')
        matrix.append(converted)
    if type(state_owner_values) not in (tuple,list) or len(state_owner_values)!=3:raise ValueError('three exact state PV values required')
    values=tuple(_exact(v,'state PV') for v in state_owner_values)
    if min(values)<0:raise ValueError('nonnegative current values required')
    if state_value_schedule is not None:
        if type(state_value_schedule) not in (list,tuple) or len(state_value_schedule)!=ticks+1:raise ValueError('valuation schedule must include each opportunity and terminal tick')
        schedule=[]
        for row in state_value_schedule:
            if type(row) not in (list,tuple) or len(row)!=3:raise ValueError('three scheduled state values required')
            converted=tuple(_exact(v,'scheduled PV') for v in row)
            if min(converted)<0:raise ValueError('nonnegative scheduled PV required')
            schedule.append(converted)
        if schedule[0]!=values:raise ValueError('scheduled initial values must match initial beliefs')
    else:schedule=[values]*(ticks+1)
    validated=simulate_stock(residents,destination_capacity=destination_capacity,policies=[])
    current_decision(residents,free_capacity=destination_capacity,gains_per_resident=gains_per_resident)
    canonical=[dict(r,owner_pv=F(r['owner_pv'])) for r in validated['inputs']['residents']]
    if type(initial_labor_states) is not dict or set(initial_labor_states)!={r['id'] for r in canonical}:raise ValueError('initial labor states must identify every resident exactly')
    codes=[]
    for r in canonical:
        state=initial_labor_states[r['id']]
        if type(state) is not str or state not in STATES[:3]:raise ValueError('initial states must be E/U/N')
        code=STATES.index(state);codes.append(code)
        if r['owner_pv']!=values[code]:raise ValueError('initial resident PV must equal supplied initial-state valuation')
    def bounded(value):return _exact(value,'evolving distribution result',RESULT_BITS)
    if type(fiscal_moments) is not bool or (fiscal_moments and fiscal_spec is None):raise ValueError('moment accounting requires fiscal specification')
    fiscal=[]
    if fiscal_spec is not None:
        reward,discount=fiscal_spec
        if type(reward) not in (list,tuple) or len(reward)!=3:raise ValueError('three fiscal rewards required')
        reward=tuple(_exact(v,'fiscal reward',32) for v in reward);discount=_exact(discount,'fiscal discount',32)
        if min(reward)<0 or not 0<=discount<=1:raise ValueError('nonnegative fiscal rewards and unit discount required')
    n=len(canonical);distribution={(tuple(codes),initial_profile):F(1)};decision_cache={}
    moments={(tuple(codes),initial_profile):((F(0),F(0)),(F(0),F(0),F(0)))}
    for tick in range(ticks):
        values=schedule[tick]
        decision_cache={}
        following={}
        next_moments={}
        gain_flow=[F(0),F(0)];receipt_flow=[F(0),F(0)]
        for (current,profile),weight in distribution.items():
            if current not in decision_cache:
                remaining=[dict(r,owner_pv=values[current[i]]) for i,r in enumerate(canonical) if current[i]!=3]
                free=destination_capacity-current.count(3)
                if free<0:raise ValueError('unreachable capacity violation')
                decision_cache[current]=admission_decision(remaining,free_capacity=free,gains_per_resident=gains_per_resident,admission_rule=admission_rule)
            decision=decision_cache[current]
            for owner in (0,1):
                choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD']
                utility=[decision['payoffs'][p][owner] for p in choices];best=max(utility);ties=sum(v==best for v in utility)
                for revised,u in zip(choices,utility):
                    action_probability=(epsilon/2+((1-epsilon)/ties if u==best else 0))/2
                    if fiscal_spec is not None:
                        for i in (0,1):
                            if revised[i]=='D':gain_flow[i]=bounded(gain_flow[i]+bounded(weight*action_probability*decision['extraction_gain_if_D'][i]))
                    for allocation in decision['allocation_outcomes'][revised]:
                        realization_probability=bounded(action_probability*allocation['probability'])
                        leaving=set(allocation['departure_ids'])
                        post_exit=tuple(3 if r['id'] in leaving else current[i] for i,r in enumerate(canonical))
                        survivors=[i for i,code in enumerate(post_exit) if code!=3]
                        if len(survivors)==2:
                            joint=transport(matrix[post_exit[0]],matrix[post_exit[1]],coupling=coupling)
                            outcomes=[((i,j),joint[i][j]) for i in range(3) for j in range(3) if joint[i][j]]
                        elif len(survivors)==1:
                            index=survivors[0];outcomes=[]
                            for target,p in enumerate(matrix[post_exit[index]]):
                                if p:
                                    codes=list(post_exit);codes[index]=target
                                    outcomes.append((tuple(codes),p))
                        else:outcomes=[(post_exit,F(1))]
                        for outcome,p in outcomes:
                            probability=bounded(bounded(weight*realization_probability)*p)
                            state=(outcome,revised)
                            following[state]=bounded(following.get(state,F(0))+probability)
                            if fiscal_moments:
                                old_first,old_second=moments[(current,profile)]
                                branch_probability=bounded(realization_probability*p)
                                increments=[]
                                for owner in (0,1):
                                    gain=decision['extraction_gain_if_D'][owner] if revised[owner]=='D' else F(0)
                                    earned=bounded(sum((reward[outcome[i]] for i,r in enumerate(canonical) if r['owner']==owner and outcome[i]!=3),F(0)))
                                    increments.append(bounded(bounded(gain*discount**tick)+bounded(earned*discount**(tick+1))))
                                old_accum=next_moments.get(state,((F(0),F(0)),(F(0),F(0),F(0))))
                                first=tuple(bounded(old_accum[0][i]+bounded(branch_probability*bounded(old_first[i]+bounded(weight*increments[i])))) for i in (0,1))
                                second=[]
                                for k,(i,j) in enumerate(((0,0),(0,1),(1,1))):
                                    expanded=bounded(old_second[k]+bounded(increments[i]*old_first[j])+bounded(increments[j]*old_first[i])+bounded(bounded(weight*increments[i])*increments[j]))
                                    second.append(bounded(old_accum[1][k]+bounded(branch_probability*expanded)))
                                next_moments[state]=(first,tuple(second))
                            if fiscal_spec is not None:
                                for i,r in enumerate(canonical):
                                    if outcome[i]!=3:receipt_flow[r['owner']]=bounded(receipt_flow[r['owner']]+bounded(probability*reward[outcome[i]]))
        if fiscal_spec is not None:
            fiscal.append(dict(opportunity=tick,expected_extraction_gain=tuple(gain_flow),expected_next_period_net_receipts=tuple(receipt_flow),
                discounted_extraction_gain=tuple(bounded(v*discount**tick) for v in gain_flow),
                discounted_next_period_net_receipts=tuple(bounded(v*discount**(tick+1)) for v in receipt_flow)))
        distribution=following
        if fiscal_moments:moments=next_moments
        if sum(distribution.values())!=1:raise ValueError('probability conservation failed')
    values=schedule[-1]
    occupancy={i:F(0) for i in range(min(n,destination_capacity)+1)};moved=[F(0)]*n
    remaining_counts=[F(0),F(0)];current_pv=[F(0),F(0)];states=[]
    for (codes,profile),probability in sorted(distribution.items()):
        occupied=codes.count(3)
        if occupied>destination_capacity:raise ValueError('destination overflow')
        occupancy[occupied]=bounded(occupancy[occupied]+probability)
        states.append(dict(labor_states=[STATES[c] for c in codes],profile=profile,probability=probability))
        for i,r in enumerate(canonical):
            if codes[i]==3:moved[i]=bounded(moved[i]+probability)
            else:
                remaining_counts[r['owner']]=bounded(remaining_counts[r['owner']]+probability)
                current_pv[r['owner']]=bounded(current_pv[r['owner']]+bounded(probability*values[codes[i]]))
    expected_occupancy=bounded(sum((i*p for i,p in occupancy.items()),F(0)))
    if sum(remaining_counts)+expected_occupancy!=n or sum(moved)!=expected_occupancy:raise ValueError('expected resident conservation failed')
    inputs=dict(residents=validated['inputs']['residents'],initial_labor_states=initial_labor_states,labor_matrix=matrix,state_owner_values=schedule[0],
        destination_capacity=destination_capacity,gains_per_resident=tuple(gains_per_resident),epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result=dict(schema='institutional-lab/evolving-labor-exit/v1',inputs=inputs,input_sha256=_hash(inputs),
        canonical_resident_ids=[r['id'] for r in canonical],states=states,probability_mass=sum(distribution.values()),
        destination_occupancy_distribution={str(k):v for k,v in occupancy.items()},per_resident_moved_probability={r['id']:moved[i] for i,r in enumerate(canonical)},
        expected_origin_counts=remaining_counts,expected_destination_occupancy=expected_occupancy,
        expected_current_remaining_owner_pv=current_pv,
        timing='Current labor-state policy utility and one-owner noisy revision, then simultaneous irreversible exit, then independent one-step labor transition of survivors only.',
        limitations=['One source monthly labor transition per policy opportunity is a stipulated clock bridge, not estimated cadence or historical calendar prediction.',
            'Fixed state valuation beliefs are reused at each opportunity; current PV labels change with labor state. No cumulative removed-PV or fixed-value conservation claim is made.',
            'Outside residents never transition or return. Capacity stocks persist with no replacements/releases.',
            'Labor matrix is policy-invariant and survivor transitions conditionally independent; no causal institutional employment effect or correlated shocks are inferred.',
            'Empirical core input is not a validated forecast: prior inspected development comparisons lost to persistence.',
            'Exact conditional model probabilities are not empirical uncertainty, causal institutional rankings or resident welfare.'],
        whole_society_validated=False,calendar_time_calibrated=False)
    if fiscal_spec is not None:
        gains=tuple(bounded(sum((row['discounted_extraction_gain'][i] for row in fiscal),F(0))) for i in (0,1))
        receipts=tuple(bounded(sum((row['discounted_next_period_net_receipts'][i] for row in fiscal),F(0))) for i in (0,1))
        result['fiscal_ledger']=dict(opportunities=fiscal,expected_discounted_extraction_gain=gains,expected_discounted_net_receipts=receipts,
            expected_discounted_total=tuple(bounded(gains[i]+receipts[i]) for i in (0,1)),terminal_continuation_value_excluded=True)
    if fiscal_moments:
        mean=tuple(bounded(sum((m[0][i] for m in moments.values()),F(0))) for i in (0,1))
        raw=tuple(bounded(sum((m[1][k] for m in moments.values()),F(0))) for k in range(3))
        cov=tuple(bounded(raw[k]-bounded(mean[i]*mean[j])) for k,(i,j) in enumerate(((0,0),(0,1),(1,1))))
        determinant=bounded(bounded(cov[0]*cov[2])-bounded(cov[1]*cov[1]))
        total_variance=bounded(cov[0]+2*cov[1]+cov[2])
        if mean!=result['fiscal_ledger']['expected_discounted_total'] or min(cov[0],cov[2],determinant,total_variance)<0:
            raise ValueError('exact fiscal moment identity or PSD failed')
        result['fiscal_total_moments']=dict(mean=mean,raw_second_moment_matrix=((raw[0],raw[1]),(raw[1],raw[2])),
            covariance_matrix=((cov[0],cov[1]),(cov[1],cov[2])),aggregate_total_mean=bounded(sum(mean)),aggregate_total_variance=total_variance,
            covariance_determinant=determinant,terminal_continuation_value_excluded=True,
            method='Exact state-conditioned weighted first/second moment recursion retains cross-time and cross-owner dependence.')
    return _jsonable(result)


def evolving_distribution(residents, *, initial_labor_states, labor_matrix, state_owner_values,
                          destination_capacity,gains_per_resident,epsilon=F(1,10),initial_profile='HH',ticks=3):
    """Backward-compatible independent-survivor public API."""
    return _evolving_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,
        state_owner_values=state_owner_values,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
