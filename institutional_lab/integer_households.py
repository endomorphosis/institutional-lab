"""Exact finite household-count templates from the retained joint composition.

Hamilton apportionment is deterministic, not a microdata bootstrap or person model.
"""
from fractions import Fraction as F
from .empirical_household_joint import validate_household_joint

MAX_HOUSEHOLDS=1_000_000


def allocate(profile,households):
    """Preserve total households and per-cell floor/ceiling quotas exactly."""
    if type(households) is not int or not 0<=households<=MAX_HOUSEHOLDS:
        raise ValueError('Households must be an integer in [0,1000000]')
    source=validate_household_joint(profile)
    rows=source['cells']  # Canonical type, size, income ordering, detached input.
    total=sum(r['households_wgtp'] for r in rows)
    if total==0 and households:raise ValueError('Cannot allocate from empty source mass')
    quotas=[F(households*r['households_wgtp'],total) if total else F(0) for r in rows]
    counts=[q.numerator//q.denominator for q in quotas]
    remaining=households-sum(counts)
    priority=sorted(range(len(rows)),key=lambda i:(-(quotas[i]-counts[i]),i))
    for i in priority[:remaining]:counts[i]+=1
    cells=[{'household_type':r['household_type'],'size':r['size'],'income_bin':r['income_bin'],
            'income_lower_2024':r['income_lower_2024'],'income_upper_exclusive_2024':r['income_upper_exclusive_2024'],
            'households':n,'resident_slots':n*r['size'],'expected_households_exact':str(q),
            'household_error_exact':str(n-q)} for r,n,q in zip(rows,counts,quotas)]
    if sum(counts)!=households or any(abs(n-q)>=1 for n,q in zip(counts,quotas)):
        raise ArithmeticError('Apportionment failed total or strict quota-error invariant')
    def marginal(field,values):
        return [{'value':v,'households':sum(c['households'] for c in cells if c[field]==v),
                 'expected_households_exact':str(sum((q for r,q in zip(rows,quotas) if r[field]==v),F(0))),
                 'household_error_exact':str(sum((n-q for r,n,q in zip(rows,counts,quotas) if r[field]==v),F(0)))} for v in values]
    actual_slots=sum(c['resident_slots'] for c in cells)
    expected_slots=sum((r['size']*q for r,q in zip(rows,quotas)),F(0))
    omitted=[r for r,n in zip(rows,counts) if r['households_wgtp']>0 and n==0]
    return {'schema':'institutional-lab/integer-household-template/v1','geography':source['geography'],
            'year':source['year'],'requested_households':households,'cells':cells,
            'source_households_weighted':total,
            'diagnostics':{
                'resident_slots':actual_slots,'expected_resident_slots_exact':str(expected_slots),
                'resident_slot_error_exact':str(actual_slots-expected_slots),
                'joint_total_variation_exact':str(sum((abs(n-q) for n,q in zip(counts,quotas)),F(0))/(2*households)) if households else None,
                'source_supported_cells':sum(r['households_wgtp']>0 for r in rows),
                'represented_cells':sum(n>0 for n in counts),'omitted_supported_cells':len(omitted),
                'omitted_source_household_share_exact':str(F(sum(r['households_wgtp'] for r in omitted),total)) if total else None,
                'type_marginals':marginal('household_type',('family','nonfamily')),
                'size_marginals':marginal('size',range(1,21)),
                'income_marginals':marginal('income_bin',range(1,17))},
            'scope':'Deterministic largest-remainder allocation of housing-weighted type/NP/income joint counts. '
                    'Canonical type-size-income order breaks equal remainders. Exact household-count control, '
                    'not exact resident-person or marginal controls. Source-zero cells remain zero; rare cells can '
                    'disappear. Income bins are not assigned incomes; roster slots have no inferred ages, '
                    'relationships, labor states or behavioral traits. Not survey resampling, uncertainty, '
                    'household formation dynamics or an automatically calibrated integrated society.'}


def iter_households(profile,households):
    """Yield synthetic household descriptors, not people or original PUMS records."""
    result=allocate(profile,households)
    index=0
    for row in result['cells']:
        for _ in range(row['households']):
            yield {'synthetic_household_id':index,**{k:row[k] for k in (
                'household_type','size','income_bin','income_lower_2024','income_upper_exclusive_2024')}}
            index+=1
