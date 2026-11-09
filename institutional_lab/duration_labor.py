"""Exact bounded duration-dependent labor-state propagation."""
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def duration_labor(initial_state, age_matrices, horizon):
    if type(initial_state) is not str or initial_state not in ('E','U','N'):raise ValueError('initial state E/U/N required')
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon 0..12 required')
    if type(age_matrices) not in (tuple,list) or len(age_matrices)!=12:raise ValueError('exactly twelve age-specific matrices required')
    matrices=[]
    for matrix in age_matrices:
        if type(matrix) not in (tuple,list) or len(matrix)!=3:raise ValueError('three rows per matrix required')
        matrices.append(tuple(_distribution(row) for row in matrix))
    origin='EUN'.index(initial_state);mass={(origin,1):F(1)};history=[];occupancy=[F(0)]*3;uninterrupted=F(1)
    for t in range(1,horizon+1):
        for (state,age),value in mass.items():occupancy[state]+=value
        next_mass={}
        for (state,age),value in mass.items():
            for destination,p in enumerate(matrices[age-1][state]):
                key=(destination,age+1 if destination==state else 1)
                next_mass[key]=_exact(next_mass.get(key,F(0))+value*p,'duration mass',12000)
        mass={key:value for key,value in next_mass.items() if value}
        uninterrupted*=matrices[t-1][origin][origin]
        shares=tuple(sum((v for (s,a),v in mass.items() if s==j),F(0)) for j in range(3))
        if min(shares)<0 or sum(shares)!=1:raise ValueError('duration mass conservation failed')
        history.append(dict(step=t,state_shares=shares,uninterrupted_initial_state=uninterrupted,
            state_age_mass=[dict(state='EUN'[s],consecutive_periods=a,mass=v) for (s,a),v in sorted(mass.items())]))
    return _jsonable(dict(schema='institutional-lab/duration-labor/v1',initial_state=initial_state,initial_consecutive_periods=1,horizon=horizon,
        history=history,endpoint_shares=history[-1]['state_shares'] if history else tuple(F(i==origin) for i in range(3)),
        expected_state_periods=occupancy,period_accounting='Occupancy summed at indices0..horizon-1; initial period included, endpoint excluded.',
        limitations=['Consecutive-period age increments only on same-state transitions and resets to one on every state change.',
            'Initial age is explicitly one: this is not an unknown elapsed-duration mixture of people already in the state.',
            'Age-specific matrices are stipulated inputs; no spell-duration calibration, individual validation or causal institutional inference.']))
