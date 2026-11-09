"""Pre-origin linear total-population closure, not an entry/exit process."""
from .empirical_labor import STATES,_vector,_sum,_number
from .empirical_labor_adaptive import month_index


def fit_total_trend(history):
    """Fixed 12-month secant slope from 13 contiguous observed stocks."""
    if type(history) not in (tuple,list) or len(history)!=13 or any(type(r) is not dict for r in history):
        raise ValueError('exactly 13 contiguous monthly stock records required')
    try:
        dates=[month_index(r['month']) for r in history]
        stocks=[_vector(tuple(r[s] for s in STATES)) for r in history]
    except (KeyError,TypeError) as error:raise ValueError('month and E/U/N stocks required') from error
    if any(b!=a+1 for a,b in zip(dates,dates[1:])):raise ValueError('strict contiguous calendar required')
    totals=[_sum(v) for v in stocks]
    if min(totals)<=0:raise ValueError('positive historical totals required')
    slope=_sum((totals[-1],-totals[0]))/12
    return dict(training_months=[r['month'] for r in history],origin_month=history[-1]['month'],
        initial_total=totals[-1],monthly_increment=slope,training_totals=totals,
        estimator='fixed 12-month endpoint secant, (last_total-first_total)/12')


def apply_total_trend(closed_stocks, *, initial_total, monthly_increment, horizon):
    """Scale frozen-core composition to an origin-only forecast total."""
    if type(horizon) is not int or not 0<=horizon<=12:raise ValueError('integer horizon in [0,12] required')
    stocks=_vector(closed_stocks);total=_sum(stocks)
    initial=_number(initial_total);increment=_number(monthly_increment,signed=True)
    if initial<=0 or total<=0:raise ValueError('positive initial and closed totals required')
    forecast_total=_sum((initial,horizon*increment))
    if forecast_total<=0:raise ValueError('linear extrapolation produces nonpositive total; no clipping')
    shares=tuple(x/total for x in stocks)
    predicted=tuple(_number(x*forecast_total) for x in shares)
    return dict(stocks=predicted,forecast_total=forecast_total,forecast_shares=shares,
        allocation_residual=_sum((*predicted,-forecast_total)))
