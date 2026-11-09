"""Opt-in admission-rule comparison in evolving actual-exit fiscal dynamics."""
from fractions import Fraction as F
from .labor_exit_fiscal import _fiscal_engine
from .exit_admission import RULES
from .empirical_exit_game import _hash


def admission_fiscal_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                                 destination_capacity,gains_per_resident,admission_rule='uniform_lottery',valuation_mode='rolling',epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(admission_rule) is not str or admission_rule not in RULES:raise ValueError('priority or uniform_lottery admission required')
    result=_fiscal_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,net_rewards=net_rewards,
        discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        valuation_mode=valuation_mode,_moments=True,_admission_rule=admission_rule,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/admission-rule-labor-exit/v1'
    result['inputs']['admission_rule']=admission_rule;result['input_sha256']=_hash(result['inputs'])
    result['limitations']+=['Lottery owners compare expected retained PV over uniformly selected eligible subsets: risk-neutral myopic utilities, not realized-allocation clairvoyance.',
        'Actual allocation branches retain dependence with future labor, rosters and fiscal totals. Priority is a scenario alternative, not a fairness/welfare ranking.',
        'Lottery ignores priority for admission. Existing priorities only define canonical output ordering; outcomes keyed by resident IDs are invariant to priority changes.',
        'Occupants persist and are never evicted; lotteries are fresh conditional allocations of currently free slots only.']
    return result
