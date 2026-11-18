"""Exact household/resident-slot controls inside the size floor/ceiling quota box."""
from fractions import Fraction as F
from .empirical_household_joint import validate_household_joint
from .integer_households import MAX_HOUSEHOLDS


def size_plan(weights,households,resident_slots):
    """Minimize size-count L1 error subject to both totals and size quota bounds.

    Dynamic programming chooses which noninteger size quotas round upward.
    Infeasible means infeasible inside this box, not among all possible rosters.
    """
    weights=tuple(weights)
    if len(weights)!=20 or any(type(w) is not int or w<0 for w in weights):
        raise ValueError('Require twenty nonnegative integer size weights')
    if type(households) is not int or not 0<=households<=MAX_HOUSEHOLDS:
        raise ValueError('Households must be an integer in [0,1000000]')
    if type(resident_slots) is not int or not 0<=resident_slots<=20*MAX_HOUSEHOLDS:
        raise ValueError('Resident slots must be an integer in [0,20000000]')
    total=sum(weights)
    if not total and households:raise ValueError('Cannot allocate positive households from empty support')
    quotas=[F(households*w,total) if total else F(0) for w in weights]
    floors=[q.numerator//q.denominator for q in quotas]
    needed=households-sum(floors)
    base_slots=sum(size*n for size,n in enumerate(floors,1))
    # Value: objective increment and canonical tuple of rounded-up sizes.
    dp={(0,0):(F(0),())}
    for size,(q,lower) in enumerate(zip(quotas,floors),1):
        fraction=q-lower
        if not fraction:continue
        next_dp=dict(dp)
        for (chosen,slots),(cost,raised) in dp.items():
            if chosen>=needed:continue
            key=(chosen+1,slots+size)
            candidate=(cost+1-2*fraction,raised+(size,))
            if key not in next_dp or candidate<next_dp[key]:next_dp[key]=candidate
        dp=next_dp
    reachable=sorted(base_slots+s for k,s in dp if k==needed)
    solution=dp.get((needed,resident_slots-base_slots))
    counts=None if solution is None else [n+(size in solution[1]) for size,n in enumerate(floors,1)]
    return {'feasible_within_size_quota_box':solution is not None,
            'requested_households':households,'requested_resident_slots':resident_slots,
            'size_quotas_exact':[str(q) for q in quotas],'size_households':counts,
            'reachable_resident_slot_totals':reachable,
            'size_count_l1_error_exact':None if counts is None else str(sum(abs(n-q) for n,q in zip(counts,quotas))),
            'rounded_up_sizes':None if solution is None else list(solution[1])}


def allocate(profile,households,resident_slots):
    """Then apportion type/income within each controlled size, without new support."""
    source=validate_household_joint(profile);rows=source['cells']
    weights=[sum(r['households_wgtp'] for r in rows if r['size']==size) for size in range(1,21)]
    plan=size_plan(weights,households,resident_slots)
    result={'schema':'institutional-lab/controlled-integer-households/v1',
            'geography':source['geography'],'year':source['year'],'size_plan':plan,
            'cells':None,'diagnostics':None,
            'scope':'Exact household and resident-slot controls only within floor/ceiling size quotas. '
                    'Size L1 error is minimized inside that feasible set; ties use lexicographically '
                    'smallest rounded-up size tuple. Conditional type/income cells use largest remainders '
                    'within each size. Not globally optimal joint-cell rounding, simultaneous marginal '
                    'fitting, a person-count control from another survey universe, or a person/behavior model.'}
    if not plan['feasible_within_size_quota_box']:return result
    counts=[0]*len(rows);conditional=[F(0)]*len(rows)
    for size,target in enumerate(plan['size_households'],1):
        indices=[i for i,r in enumerate(rows) if r['size']==size]
        mass=weights[size-1]
        for i in indices:
            q=F(target*rows[i]['households_wgtp'],mass) if mass else F(0)
            conditional[i]=q;counts[i]=q.numerator//q.denominator
        remainder=target-sum(counts[i] for i in indices)
        priority=sorted(indices,key=lambda i:(-(conditional[i]-counts[i]),i))
        for i in priority[:remainder]:counts[i]+=1
    total=sum(weights)
    original=[F(households*r['households_wgtp'],total) if total else F(0) for r in rows]
    cells=[{'household_type':r['household_type'],'size':r['size'],'income_bin':r['income_bin'],
            'income_lower_2024':r['income_lower_2024'],'income_upper_exclusive_2024':r['income_upper_exclusive_2024'],
            'households':n,'resident_slots':n*r['size'],
            'original_quota_exact':str(q),'conditional_size_quota_exact':str(cq)}
           for r,n,q,cq in zip(rows,counts,original,conditional)]
    if sum(counts)!=households or sum(c['resident_slots'] for c in cells)!=resident_slots:
        raise ArithmeticError('Requested integer controls did not reconcile')
    if any(n and not r['households_wgtp'] for r,n in zip(rows,counts)):
        raise ArithmeticError('Source support was expanded')
    def marginal(field,values):
        return [{'value':value,'actual_households':sum(n for r,n in zip(rows,counts) if r[field]==value),
                 'original_quota_exact':str(sum((q for r,q in zip(rows,original) if r[field]==value),F(0)))} for value in values]
    result['cells']=cells
    result['diagnostics']={
        'joint_total_variation_from_original_exact':str(sum(abs(n-q) for n,q in zip(counts,original))/(2*households)) if households else None,
        'max_absolute_original_cell_quota_error_exact':str(max(abs(n-q) for n,q in zip(counts,original))),
        'max_absolute_conditional_cell_quota_error_exact':str(max(abs(n-q) for n,q in zip(counts,conditional))),
        'omitted_supported_cells':sum(r['households_wgtp']>0 and not n for r,n in zip(rows,counts)),
        'omitted_source_household_share_exact':str(F(sum(r['households_wgtp'] for r,n in zip(rows,counts) if not n),total)) if total else None,
        'type_marginals':marginal('household_type',('family','nonfamily')),
        'income_marginals':marginal('income_bin',range(1,17))}
    return result
