"""Opt-in recency-weighted monthly CPS core transition estimates."""
import math
import re

from .empirical_labor import _number, _sum, core_matrix, validate_matrix


def month_index(month):
    if not isinstance(month, str) or re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])', month) is None:
        raise ValueError('calendar month must be YYYY-MM')
    year, number = map(int, month.split('-'))
    if year < 1:
        raise ValueError('calendar year must be positive')
    return year * 12 + number - 1


def fit_adaptive(rows, *, forecast_month, half_life_months=12.):
    """Pool flow masses with weight 2**(-calendar age/half life).

    Age is measured from the latest training month (weight one); the common
    forecast-to-last-month decay cancels in row probabilities. Rows must end immediately before
    it and be contiguous, unique and chronological. No current/future rows,
    seasonal adjustment, smoothing pseudocounts or parameter optimization.
    """
    half_life = _number(half_life_months)
    if half_life <= 0:
        raise ValueError('half life must be positive')
    forecast = month_index(forecast_month)
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError('nonempty ordered training observations required')
    indices = [month_index(row.get('month')) if isinstance(row, dict) else month_index(None)
               for row in rows]
    if any(index >= forecast for index in indices):
        raise ValueError('training rows must precede forecast month')
    if indices[-1] != forecast - 1 or any(b != a + 1 for a, b in zip(indices, indices[1:])):
        raise ValueError('training months must be contiguous and end before forecast')
    observations = [core_matrix(row) for row in rows]
    weights = [2. ** (-(indices[-1] - index) / half_life) for index in indices]
    pooled = tuple(tuple(_sum(w * row[i][j] for w, row in zip(weights, observations))
                         for j in range(3)) for i in range(3))
    exposures = tuple(_sum(row) for row in pooled)
    if any(value <= 0 for value in exposures):
        raise ValueError('positive weighted exposure required for every origin; weights may underflow')
    matrix = validate_matrix(tuple(tuple(v / exposures[i] for v in pooled[i]) for i in range(3)))
    return dict(matrix=matrix, origin_exposure_weighted_thousands=exposures,
                forecast_month=forecast_month, half_life_months=half_life,
                training_months=tuple(row['month'] for row in rows), weights=tuple(weights),
                denominator='recency-weighted pooled core origin flows; conditional on remaining in universe')
