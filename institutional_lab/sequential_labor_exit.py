"""Equal decision-exposure sequential sweep versus synchronous responses."""
from fractions import Fraction as F
from .labor_exit_fiscal import _fiscal_engine
from .policy_revision import SWEEP_RULES
from .empirical_exit_game import _hash


def sweep_fiscal_distribution(residents, *, initial_labor_states,labor_matrix,net_rewards,discount,initial_horizon,
                             destination_capacity,gains_per_resident,revision_rule='sequential_random_order',admission_rule='priority',valuation_mode='rolling',epsilon=F(1,10),initial_profile='HH',ticks=3):
    if type(revision_rule) is not str or revision_rule not in ('synchronous',)+SWEEP_RULES:raise ValueError('synchronous or sequential sweep rule required')
    result=_fiscal_engine(residents,initial_labor_states=initial_labor_states,labor_matrix=labor_matrix,net_rewards=net_rewards,
        discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,
        valuation_mode=valuation_mode,_moments=True,_admission_rule=admission_rule,_revision_rule=revision_rule,epsilon=epsilon,initial_profile=initial_profile,ticks=ticks)
    result['schema']='institutional-lab/sequential-sweep-labor-exit/v1'
    result['inputs'].update(revision_rule=revision_rule,admission_rule=admission_rule);result['input_sha256']=_hash(result['inputs'])
    result['timing']='Two policy decisions per opportunity with declared information protocol; after completed sweep, extraction once, admission once and survivor labor transition once.'
    result['limitations']+=['Sequential random order averages orders 01/10 equally; second owner sees first realized action but uses the SAME pre-exit roster and payoff table.',
        'No intermediate extraction, relocation, labor transition or capacity consumption occurs between policy choices. Fresh independent noise is used at each choice.',
        'Synchronous and sequential sweeps each make two decisions and one physical step. Equal exposure does not establish empirical causal identification or calibrated clock time.',
        'Deterministic order modes are diagnostics, not the headline comparison; neither sweep solves an equilibrium or dynamic optimization.',
        'Lottery utilities are risk-neutral expected retained PV; actual allocation and future fiscal dependence remain explicit. No fairness or welfare ranking.']
    return result
