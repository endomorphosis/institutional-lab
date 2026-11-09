"""Opt-in fixed-cluster labor shocks, independent across clusters/opportunities."""
from .cohort_labor_exit import _cohort_engine
from .cohort_ensemble import _ensemble_engine


def simulate_clustered_shock_cohort(residents, *, labor_clusters, **configuration):
    if type(labor_clusters) is not dict:raise ValueError('explicit cluster mapping required')
    allowed={'labor_matrix','net_rewards','discount','initial_horizon','destination_capacity','gains_per_resident','seed','ticks','epsilon','initial_profile'}
    if set(configuration)-allowed:raise ValueError('only public cohort configuration keys allowed')
    return _cohort_engine(residents,labor_clusters=labor_clusters,labor_coupling='common_uniform',**configuration)


def clustered_shock_ensemble(residents, *, labor_clusters,seeds,configuration):
    result=_ensemble_engine(residents,seeds=seeds,configuration=configuration,
        simulator=lambda roster,**kwargs:simulate_clustered_shock_cohort(roster,labor_clusters=labor_clusters,**kwargs))
    result['schema']='institutional-lab/clustered-shock-ensemble/v1'
    return result
