"""Explicit uniform-subset admission for bounded cohort paths and ensembles."""
from fractions import Fraction as F
from .cohort_labor_exit import _cohort_engine
from .cohort_ensemble import _ensemble_engine


def simulate_lottery_cohort(residents, *, labor_matrix,net_rewards,discount,initial_horizon,destination_capacity,
                    gains_per_resident,seed,ticks=12,epsilon=F(1,10),initial_profile='HH'):
    return _cohort_engine(residents,labor_matrix=labor_matrix,net_rewards=net_rewards,discount=discount,initial_horizon=initial_horizon,
        destination_capacity=destination_capacity,gains_per_resident=gains_per_resident,seed=seed,ticks=ticks,epsilon=epsilon,
        initial_profile=initial_profile,admission_rule='uniform_lottery')


def lottery_ensemble(residents, *, seeds,configuration):
    result=_ensemble_engine(residents,seeds=seeds,configuration=configuration,simulator=simulate_lottery_cohort)
    result['schema']='institutional-lab/lottery-cohort-ensemble/v1'
    return result
