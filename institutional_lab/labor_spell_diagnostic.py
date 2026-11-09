"""Exact finite-horizon state persistence versus exits and returns."""
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def spell_diagnostic(matrix, initial_state, horizon):
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three transition rows required')
    matrix=tuple(_distribution(row) for row in matrix)
    for row in matrix:
        for v in row:_exact(v,'source transition',32)
    if type(initial_state) is not str or initial_state not in ('E','U','N'):raise ValueError('initial state must be E, U or N')
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon 0..12 required')
    origin='EUN'.index(initial_state);stay=matrix[origin][origin]
    distribution=tuple(F(i==origin) for i in range(3));uninterrupted=F(1)
    occupancy=F(0);first_spell=F(0);steps=[]
    for t in range(1,horizon+1):
        occupancy+=distribution[origin];first_spell+=uninterrupted
        first_exit=uninterrupted*(1-stay);uninterrupted*=stay
        distribution=tuple(sum(distribution[i]*matrix[i][j] for i in range(3)) for j in range(3))
        returned=distribution[origin]-uninterrupted
        if returned<0:raise ValueError('return probability negative')
        steps.append(dict(step=t,first_exit_probability=first_exit,uninterrupted_probability=uninterrupted,
            endpoint_in_initial_state=distribution[origin],left_and_back_at_endpoint=returned,
            endpoint_elsewhere=1-distribution[origin]))
    if sum((r['first_exit_probability'] for r in steps),F(0))+uninterrupted!=1:raise ValueError('first-exit partition failed')
    return _jsonable(dict(schema='institutional-lab/labor-spell-diagnostic/v1',initial_state=initial_state,horizon=horizon,steps=steps,
        no_first_exit_by_horizon=uninterrupted,endpoint_distribution=distribution,
        restricted_initial_spell_periods=first_spell,expected_initial_state_periods=occupancy,
        expected_reentry_state_periods=occupancy-first_spell,
        period_accounting='Sum of occupancy probabilities at indices 0..horizon-1, including the initial period and excluding the endpoint.',
        limitations=['Homogeneous first-order Markov assumption implies geometric first-exit hazard; no duration dependence or individual heterogeneity.',
            'Endpoint membership includes returns and is not uninterrupted spell survival. Left-and-back requires at least one exit and being back at this endpoint, not ever returned by then.',
            'Finite restricted expected periods are not unbounded mean duration, elapsed completed spells or calendar unemployment duration data.']))
