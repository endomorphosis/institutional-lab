"""Opt-in synchronous response comparison with exact actual admission and fiscal risk."""
from fractions import Fraction as F
from .labor_exit_fiscal import _fiscal_engine
from .policy_revision import REVISION_RULES
from .empirical_exit_game import _hash


def revision_fiscal_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                                 destination_capacity,gains_per_resident,revision_rule='synchronous',admission_rule='priority',valuation_mode='rolling',epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(revision_rule) is not str or revision_rule not in REVISION_RULES:raise ValueError('declared revision rule required')
    result=_fiscal_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,net_rewards=net_rewards,
        discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        valuation_mode=valuation_mode,_moments=True,_admission_rule=admission_rule,_revision_rule=revision_rule,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/revision-timing-labor-exit/v1'
    result['inputs'].update(revision_rule=revision_rule,admission_rule=admission_rule);result['input_sha256']=_hash(result['inputs'])
    result['timing']='Current expected admission utilities; declared asynchronous or synchronous revision; joint policies realized; admission once; survivor labor transition once.'
    result['limitations']+=['Synchronous owners draw independent noisy best responses to the SAME old profile, holding the other action at its pre-update value; no sequential observation or equilibrium solve.',
        'Synchronous makes TWO policy decisions versus ONE in asynchronous per physical opportunity. No clock/update-exposure normalization or causal attribution to simultaneity alone.',
        'Lottery choice utilities average retained PV over eligible subsets; actual admission branch probabilities enter full state and fiscal moment recursion.',
        'No fairness/welfare/observed-revenue ranking or empirically calibrated policy cadence.']
    return result
