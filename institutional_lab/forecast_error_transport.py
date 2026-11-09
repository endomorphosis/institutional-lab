"""Exact telescoping stock-error accounting for a frozen transition matrix."""
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable


def decompose_forecast_error(observed_path, matrix):
    if type(observed_path) not in (list,tuple) or not 1<=len(observed_path)<=13:raise ValueError('one to thirteen exact stock-share observations required')
    observed=tuple(_distribution(row) for row in observed_path)
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three exact transition rows required')
    matrix=tuple(_distribution(row) for row in matrix)
    def step(values):return tuple(_exact(sum(values[i]*matrix[i][j] for i in range(3)),'transported value',12000) for j in range(3))
    horizon=len(observed)-1;forecast=observed[0]
    for _ in range(horizon):forecast=step(forecast)
    records=[]
    for t in range(1,horizon+1):
        prediction=step(observed[t-1]);residual=tuple(a-b for a,b in zip(observed[t],prediction));transported=residual
        for _ in range(horizon-t):transported=step(transported)
        records.append(dict(step=t,one_step_residual=residual,transported_to_endpoint=transported,
            residual_half_l1=sum(map(abs,residual))/2,transported_half_l1=sum(map(abs,transported))/2))
    error=tuple(a-b for a,b in zip(observed[-1],forecast))
    total=tuple(sum((r['transported_to_endpoint'][j] for r in records),F(0)) for j in range(3))
    if total!=error:raise ValueError('telescoping reconciliation failed')
    gross=sum((r['transported_half_l1'] for r in records),F(0));net=sum(map(abs,error))/2
    if gross<net:raise ValueError('triangle inequality failed')
    return _jsonable(dict(schema='institutional-lab/forecast-error-transport/v1',horizon=horizon,
        frozen_forecast=forecast,observed_endpoint=observed[-1],endpoint_signed_error=error,steps=records,
        endpoint_total_variation=net,sum_transported_half_l1=gross,cancellation_gap=gross-net,
        interpretation=['Exact signed identity: observed endpoint minus frozen forecast equals sum of intervening one-step residuals transported through the same matrix.',
            'Transported signed components can cancel; their absolute magnitudes are not additive shares of endpoint error.',
            'Outcome-path diagnostic, not an available-at-origin forecast or causal attribution of shocks, policy, scope changes or measurement error.']))
