"""Fixed-window anchored composition trend with exact simplex projection."""
from fractions import Fraction as F
from .cohort_share_forecast import _distribution
from .empirical_exit_game import _jsonable


def _project_simplex(values):
    ordered=sorted(values,reverse=True);theta=None
    for k in range(1,4):
        candidate=(sum(ordered[:k],F(0))-1)/k
        if ordered[k-1]>candidate:theta=candidate
    if theta is None:raise ValueError('simplex threshold absent')
    result=tuple(max(F(0),v-theta) for v in values)
    if min(result)<0 or sum(result)!=1:raise ValueError('simplex projection failed')
    return result


def forecast_share_trend(history,horizon):
    if type(history) not in (list,tuple) or len(history)!=13:raise ValueError('exactly 13 consecutive monthly share vectors required')
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon 0..12 required')
    rows=tuple(_distribution(row) for row in history)
    slope=tuple(sum(((i-6)*row[j] for i,row in enumerate(rows)),F(0))/182 for j in range(3))
    raw=tuple(rows[-1][j]+horizon*slope[j] for j in range(3))
    projected=_project_simplex(raw)
    return _jsonable(dict(schema='institutional-lab/share-trend-forecast/v1',initial_shares=rows[-1],monthly_slope=slope,horizon=horizon,
        unprojected_shares=raw,forecast_shares=projected,projection_applied=raw!=projected,
        projection_correction=tuple(projected[j]-raw[j] for j in range(3)),
        limitations=['Fixed 13-month ordinary least-squares slope anchored at last observed shares, not fitted intercept.',
                     'Euclidean projection supplies valid probabilities, not a demographic or labor-flow mechanism.',
                     'No uncertainty interval, outcome-selected window, causal interpretation or society validation.']))
