"""Exact stock-share forecast decomposition: rounding versus model discrepancy."""
from fractions import Fraction as F
from .source_margin_cohort import hamilton
from .shared_exit_game import _exact
from .empirical_exit_game import _jsonable

HORIZONS=(1,3,6,12)
RESOLUTIONS=(20,40,100)


def _distribution(values):
    if type(values) not in (list,tuple) or len(values)!=3:raise ValueError('three exact shares required')
    result=tuple(_exact(v,'share',128) for v in values)
    if min(result)<0 or sum(result)!=1:raise ValueError('nonnegative normalized shares required')
    return result


def forecast_shares(initial,matrix,horizon):
    initial=_distribution(initial)
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon in [0,12] required')
    if type(matrix) not in (list,tuple) or len(matrix)!=3:raise ValueError('three exact transition rows required')
    rows=tuple(_distribution(row) for row in matrix)
    # Limit products before a bounded twelve-step propagation.
    for row in rows:
        for v in row:_exact(v,'transition probability',32)
    result=initial
    for _ in range(horizon):
        result=tuple(_exact(sum((result[i]*rows[i][j] for i in range(3)),F(0)),'forecast share',12000) for j in range(3))
        if sum(result)!=1 or min(result)<0:raise ValueError('forecast share conservation failed')
    return result


def _error(predicted,observed):
    signed=tuple(p-o for p,o in zip(predicted,observed));l1=sum(map(abs,signed))
    return dict(signed_share_error=signed,total_variation=l1/2,l1_share_error=l1,mean_absolute_percentage_points=100*l1/3)


def evaluate_share_forecasts(source_shares,matrix,observed):
    source=_distribution(source_shares)
    if type(observed) is not dict or any(type(k) is not int for k in observed) or set(observed)!=set(HORIZONS):raise ValueError('exact observed horizon keys 1,3,6,12 required')
    observed={h:_distribution(observed[h]) for h in HORIZONS}
    initial={n:tuple(F(c,n) for c in hamilton(source,n)) for n in RESOLUTIONS};endpoints={}
    for h in HORIZONS:
        dynamics=forecast_shares(source,matrix,h);o=observed[h];discrepancy=tuple(p-q for p,q in zip(dynamics,o));rounded={}
        for n,q in initial.items():
            prediction=forecast_shares(q,matrix,h);rounding=tuple(a-b for a,b in zip(prediction,dynamics));raw=tuple(a-b for a,b in zip(prediction,o))
            if any(raw[i]!=rounding[i]+discrepancy[i] for i in range(3)):raise ValueError('signed decomposition failure')
            rounded[str(n)]=dict(initial_shares=q,forecast_shares=prediction,error=_error(prediction,o),rounding_signed_component=rounding,
                dynamics_signed_component=discrepancy,reconciliation_residual=[raw[i]-rounding[i]-discrepancy[i] for i in range(3)],
                rounding_total_variation=sum(map(abs,rounding))/2)
        endpoints[str(h)]=dict(observed_shares=o,source_share_forecast=dynamics,source_forecast_error=_error(dynamics,o),
            persistence_forecast=source,persistence_error=_error(source,o),rounded_cohorts=rounded)
    return _jsonable(dict(schema='institutional-lab/cohort-share-forecast/v1',source_shares=source,matrix=matrix,endpoints=endpoints,
        interpretation=['Exact signed identity: rounded forecast minus observation equals transported rounding error plus source-share dynamics discrepancy.',
            'Absolute errors and total variation are not additively decomposed; cancellation can improve a rounded forecast by accident.',
            'All horizons and sizes retained without selection. Forecasts freeze one matrix and never reset to future stocks or totals.']))
