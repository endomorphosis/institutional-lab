"""Explicit shared labor shock, independent of policy/admission draws."""
from fractions import Fraction as F
from .cohort_labor_exit import _cohort_engine
from .cohort_ensemble import _ensemble_engine


def simulate_common_shock_cohort(residents, *, labor_matrix,net_rewards,discount,initial_horizon,destination_capacity,
                    gains_per_resident,seed,ticks=12,epsilon=F(1,10),initial_profile='HH'):
    return _cohort_engine(residents,labor_matrix=labor_matrix,net_rewards=net_rewards,discount=discount,initial_horizon=initial_horizon,
        destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,seed=seed,ticks=ticks,epsilon=epsilon,
        initial_profile=initial_profile,labor_coupling='common_uniform')


def common_shock_ensemble(residents, *, seeds,configuration):
    result=_ensemble_engine(residents,seeds=seeds,configuration=configuration,simulator=simulate_common_shock_cohort)
    result['schema']='institutional-lab/common-shock-cohort-ensemble/v1'
    return result
