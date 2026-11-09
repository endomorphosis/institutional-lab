"""Explicit synthetic current-labor-state eligibility gates."""
from fractions import Fraction as F
from .cohort_labor_exit import _cohort_engine
from .cohort_ensemble import _ensemble_engine


def simulate_state_gated_cohort(residents, *, state_gates,admission_rule,labor_matrix,net_rewards,discount,initial_horizon,
        destination_capacity,gains_per_resident,seed,ticks=12,epsilon=F(1,10),initial_profile='HH'):
    if state_gates is None:raise ValueError('explicit state gates required')
    return _cohort_engine(residents,state_gates=state_gates,admission_rule=admission_rule,labor_matrix=labor_matrix,
        net_rewards=net_rewards,discount=discount,initial_horizon=initial_horizon,destination_capacity=destination_capacity,
        gains_per_resident=gains_per_resident,seed=seed,ticks=ticks,epsilon=epsilon,initial_profile=initial_profile)


def gated_ensemble(residents, *, state_gates,admission_rule,seeds,configuration):
    def simulator(people,**kwargs):return simulate_state_gated_cohort(people,state_gates=state_gates,admission_rule=admission_rule,**kwargs)
    result=_ensemble_engine(residents,seeds=seeds,configuration=configuration,simulator=simulator)
    result['schema']='institutional-lab/state-gated-cohort-ensemble/v1'
    return result
