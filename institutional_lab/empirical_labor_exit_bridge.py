"""Exact finite-horizon labor-value bridge to conservative exit outer bounds."""
from fractions import Fraction as F
from .empirical_exit_game import _hash, _jsonable
from .empirical_exit_mean_value import evaluate_mean_priority_values

MAX_HORIZON=12
MAX_INPUT_BITS=32
MAX_RESULT_BITS=2048


def _exact(value,name,*,bits=MAX_INPUT_BITS):
    if type(value) not in (int,F):raise ValueError(name+' requires exact int or Fraction, not bool/float')
    value=F(value)
    if max(abs(value.numerator).bit_length(),value.denominator.bit_length())>bits:
        raise ValueError(name+' exceeds exact-arithmetic bit budget')
    return value


def labor_owner_values(matrix,rewards,discount,horizon):
    """v_i=sum(t=1..H) discount**t * (P**t rewards)_i.

    Exit precedes next-period receipts. Rewards are stipulated NET owner receipts
    per adult per period, not inferred wages or tax revenue.
    """
    if type(horizon) is not int or not 0<=horizon<=MAX_HORIZON:raise ValueError('horizon must be integer in [0,12]')
    if not isinstance(matrix,(list,tuple)) or len(matrix)!=3:raise ValueError('exact3x3 E/U/N matrix required')
    rows=[]
    for row in matrix:
        if not isinstance(row,(list,tuple)) or len(row)!=3:raise ValueError('exact3x3 E/U/N matrix required')
        converted=tuple(_exact(v,'transition probability') for v in row)
        if any(v<0 for v in converted) or sum(converted)!=1:raise ValueError('exact stochastic rows required')
        rows.append(converted)
    matrix=tuple(rows)
    if not isinstance(rewards,(list,tuple)) or len(rewards)!=3:raise ValueError('three E/U/N net rewards required')
    rewards=tuple(_exact(v,'net reward') for v in rewards)
    discount=_exact(discount,'discount')
    if any(v<0 for v in rewards) or not 0<=discount<=1:raise ValueError('nonnegative rewards and discount in [0,1] required')
    value=(F(0),)*3;trace=[]
    for h in range(1,horizon+1):
        value=tuple(discount*sum(matrix[i][j]*(rewards[j]+value[j]) for j in range(3)) for i in range(3))
        for v in value:_exact(v,'derived owner PV',bits=MAX_RESULT_BITS)
        trace.append(dict(horizon=h,state_owner_pv=value))
    return dict(matrix=matrix,rewards=rewards,discount=discount,horizon=horizon,state_owner_pv=value,trace=trace,
        timing='exit before next-period receipts; v=sum_t=1..H discount^t P^t net_rewards; no additional discount in exit assay')


def evaluate_labor_exit(profile,*,transition_matrix,initial_state_shares,net_rewards,discount,horizon,
        low_demand_share,high_demand_share,adult_equivalent_mass,moving_cost_usd,slots,extraction_gain_pv,
        departure_allowed=True,assume_cps_transitions_transfer=False,assume_emergency_capacity_transfers=False):
    if assume_cps_transitions_transfer is not True:raise ValueError('explicit CPS transition transport assumption required')
    if assume_emergency_capacity_transfers is not True:raise ValueError('explicit emergency capacity transport assumption required')
    if type(departure_allowed) is not bool:raise ValueError('departure_allowed must be boolean')
    if not isinstance(initial_state_shares,(list,tuple)) or len(initial_state_shares)!=3:raise ValueError('three exact initial E/U/N shares required')
    shares=tuple(_exact(v,'initial state share') for v in initial_state_shares)
    if any(v<0 for v in shares) or sum(shares)!=1:raise ValueError('normalized nonnegative initial state shares required')
    numeric={k:_exact(v,k) for k,v in dict(low_demand_share=low_demand_share,high_demand_share=high_demand_share,
        adult_equivalent_mass=adult_equivalent_mass,moving_cost_usd=moving_cost_usd,slots=slots,extraction_gain_pv=extraction_gain_pv).items()}
    if any(v<0 for v in numeric.values()):raise ValueError('nonnegative scenario inputs required')
    values=labor_owner_values(transition_matrix,net_rewards,discount,horizon)
    pv=values['state_owner_pv'];mean=sum(w*v for w,v in zip(shares,pv))
    _exact(mean,'derived mean owner PV',bits=MAX_RESULT_BITS)
    supported=[v for w,v in zip(shares,pv) if w>0]
    lower,upper=min(supported),max(supported)
    relaxed=evaluate_mean_priority_values(profile,low_demand_share=numeric['low_demand_share'],high_demand_share=numeric['high_demand_share'],
        adult_equivalent_mass=numeric['adult_equivalent_mass'],moving_cost_usd=numeric['moving_cost_usd'],
        slots=numeric['slots'] if departure_allowed else 0,owner_value_lower=lower,owner_value_upper=upper,
        owner_value_mean=mean,extraction_gain_pv=numeric['extraction_gain_pv'],assume_emergency_capacity_transfers=True)
    # Relaxed witnesses may assign intermediate values absent from labor support.
    # Do not present them as labor-state-realizable populations.
    result=dict(schema='institutional-lab/labor-owner-exit-outer-bridge/v1',labor_value_calculation=values,
        initial_state_shares=shares,actual_conditional_value_support=tuple(dict(state=s,share=w,owner_pv=v) for s,w,v in zip(('E','U','N'),shares,pv)),
        support_lower=lower,support_upper=upper,cohort_mean_owner_pv=mean,
        scenario=numeric,departure_allowed=departure_allowed,
        effective_admission_slots=numeric['slots'] if departure_allowed else F(0),
        net_owner_loss_outer_bounds=relaxed['net_owner_loss_pv'],high_minus_low_payoff_outer_bounds=relaxed['high_minus_low_payoff_pv'],
        outer_envelope_classification=relaxed['classification'],affordability_capacity=relaxed['affordability_capacity'],
        relaxed_assay_sha256=_hash(relaxed),
        profile_sha256=relaxed['profile_sha256'],profile_status=relaxed['profile_status'],
        transport_assumptions=dict(cps_core_to_synthetic_cohort=True,emergency_capacity_to_relocation=True),
        scope='Conditional range-and-mean relaxation OUTER bounds; not sharp bounds for the actual3-point labor-value support',
        limitations=['State PVs are expected discounted receipts conditional on initial employment state, not realized lifetime fiscal values.',
            'Transition probabilities, net receipts and their discounting are action-invariant; extraction affects stipulated demand, not labor dynamics in this bridge.',
            'Nonnegative net state receipts, discount, horizon, initial shares, demand, priority and relocation transport are scenario assumptions, not empirical estimates.',
            'CPS and SHED are different source universes; no observed joint affordability/employment/owner-value distribution or population compatibility is claimed.',
            'Range+mean drops the discrete value-support restriction; relaxed witnesses are deliberately omitted as not necessarily labor-state-realizable.',
            'One-sided outer bounds can imply a conditional payoff sign; indeterminate may reflect relaxation looseness rather than actual sign ambiguity.',
            'No double discounting, replacement value or gross-receipt double counting; immediate extraction gain is separate from future net receipts.',
            'No causal regime ranking, observed owner incentives, ESS or whole-society validity is established.'])
    result['input_sha256']=_hash(dict(matrix=values['matrix'],net_rewards=values['rewards'],discount=values['discount'],horizon=horizon,shares=shares,scenario=numeric,departure_allowed=departure_allowed))
    return _jsonable(result)
