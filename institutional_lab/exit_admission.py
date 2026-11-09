"""Exact priority/lottery allocations and risk-neutral current policy utilities."""
from fractions import Fraction as F
from itertools import combinations
from .coupled_exit_revision import current_decision,PROFILES
from .shared_exit_game import _exact,RESULT_BITS

RULES=('priority','uniform_lottery')


def admission_decision(residents, *, free_capacity,gains_per_resident,admission_rule):
    if type(admission_rule) is not str or admission_rule not in RULES:raise ValueError('priority or uniform_lottery admission required')
    if type(residents) not in (list,tuple) or len(residents)>2:raise ValueError('at most two residents supported')
    result=current_decision(residents,free_capacity=free_capacity,gains_per_resident=gains_per_resident)
    allocations={}
    for profile in PROFILES:
        if admission_rule=='priority':subsets=[tuple(result['counterfactual_departure_ids'][profile])]
        else:
            eligible=sorted((r['id'] for r in residents if r['affordable'] and r['demand_'+profile[r['owner']]]))
            subsets=list(combinations(eligible,min(free_capacity,len(eligible))))
        probability=F(1,len(subsets));allocations[profile]=[dict(departure_ids=list(subset),probability=probability) for subset in subsets]
        if admission_rule=='uniform_lottery':
            payoff=[]
            for owner in (0,1):
                retained=sum((probability*sum((F(r['owner_pv']) for r in residents if r['owner']==owner and r['id'] not in subset),F(0)) for subset in subsets),F(0))
                value=retained+(result['extraction_gain_if_D'][owner] if profile[owner]=='D' else 0)
                payoff.append(_exact(value,'expected admission utility',RESULT_BITS))
            result['payoffs'][profile]=tuple(payoff)
    result.pop('counterfactual_departure_ids')
    result['allocation_outcomes']=allocations
    return result
