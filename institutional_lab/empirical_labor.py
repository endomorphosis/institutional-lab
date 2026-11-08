"""CPS conditional monthly labor transitions; no ACS or demographic coupling.

States E/U/N are civilian noninstitutional age-16+ employment statuses.
The matrix conditions on remaining inside the core survey universe. External
scope adjustments are separate signed accounting inputs, not inferred hazards.
"""
import math

STATES = ('E', 'U', 'N')
CORE = tuple(a + b for a in STATES for b in STATES)
IDENTITY = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))


def _number(value, *, signed=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('finite numeric mass required')
    try:
        result = float(value)
    except (OverflowError, ValueError) as error:
        raise ValueError('finite numeric mass required') from error
    if not math.isfinite(result) or (not signed and result < 0):
        raise ValueError('invalid mass')
    return result


def _sum(values):
    try:
        result = math.fsum(values)
    except OverflowError as error:
        raise ValueError('mass overflow') from error
    if not math.isfinite(result):
        raise ValueError('mass overflow')
    return result


def _vector(values, *, signed=False):
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError('three ordered E/U/N masses required')
    return tuple(_number(x, signed=signed) for x in values)


def validate_matrix(matrix):
    if not isinstance(matrix, (list, tuple)) or len(matrix) != 3:
        raise ValueError('3 by 3 matrix required')
    result = tuple(_vector(row) for row in matrix)
    if any(not math.isclose(_sum(row), 1., rel_tol=0., abs_tol=1e-12) for row in result):
        raise ValueError('transition rows must sum to one; no implicit normalization')
    return result


def core_matrix(row):
    """Extract observed core flow masses; reject missing/negative/nonfinite cells."""
    if not isinstance(row, dict) or any(k not in row for k in CORE):
        raise ValueError('all nine core flows required')
    return tuple(tuple(_number(row[a + b]) for b in STATES) for a in STATES)


def fit_transitions(rows):
    """Pooled mass-weighted row probabilities, not unweighted monthly averages."""
    if not isinstance(rows, (list, tuple)):
        raise ValueError('ordered training rows required')
    observations = [core_matrix(row) for row in rows]
    if not observations:
        raise ValueError('nonempty training observations required')
    pooled = tuple(tuple(_sum(row[i][j] for row in observations) for j in range(3))
                   for i in range(3))
    exposures = tuple(_sum(row) for row in pooled)
    if any(x <= 0 for x in exposures):
        raise ValueError('positive training exposure required for each origin')
    matrix = tuple(tuple(v / exposures[i] for v in pooled[i]) for i in range(3))
    return {'matrix': validate_matrix(matrix), 'origin_exposure_thousands': exposures,
            'months': len(observations), 'denominator': 'pooled core origin flows; conditional on remaining in universe'}


def step(stocks, matrix, *, scope_in=(0., 0., 0.), scope_out=(0., 0., 0.)):
    """One month, retaining separate signed external scope ledger.

BLS scope flows include control adjustments, which may be signed. They cannot
be interpreted as probabilities. Subtract origin outflows before transitioning
and add destination inflows afterwards. Impossible negative masses fail.
"""
    stocks = _vector(stocks)
    matrix = validate_matrix(matrix)
    incoming, outgoing = _vector(scope_in, signed=True), _vector(scope_out, signed=True)
    continuing = _vector(tuple(_sum((stocks[i], -outgoing[i])) for i in range(3)))
    flows = tuple(tuple(continuing[i] * matrix[i][j] for j in range(3)) for i in range(3))
    final = _vector(tuple(_sum([flows[i][j] for i in range(3)] + [incoming[j]]) for j in range(3)))
    initial_total, final_total = _sum(stocks), _sum(final)
    net_scope = _sum(incoming + tuple(-x for x in outgoing))
    residual = _sum((final_total, -initial_total, -net_scope))
    if not math.isclose(residual, 0., rel_tol=0., abs_tol=1e-10 * max(1., initial_total, final_total)):
        raise ValueError('scope ledger does not conserve mass')
    return {'initial': stocks, 'continuing': continuing, 'core_flows': flows,
            'scope_in': incoming, 'scope_out': outgoing, 'final': final,
            'net_scope': net_scope, 'accounting_residual': residual}


def source_accounting(previous, current):
    """Published rounding/revision residuals; never alter source observations."""
    if (not isinstance(previous, dict) or not isinstance(current, dict)
            or any(s not in previous for s in STATES)
            or any(k not in current for s in STATES for k in (s, 'O' + s, s + 'O'))):
        raise ValueError('previous stocks and current stock/scope cells required')
    matrix = core_matrix(current)
    prior = _vector(tuple(previous[s] for s in STATES))
    final = _vector(tuple(current[s] for s in STATES))
    incoming = _vector(tuple(current['O' + s] for s in STATES), signed=True)
    outgoing = _vector(tuple(current[s + 'O'] for s in STATES), signed=True)
    return {
        'origin_residual_thousands': tuple(_sum((*matrix[i], outgoing[i], -prior[i])) for i in range(3)),
        'destination_residual_thousands': tuple(_sum(tuple(matrix[i][j] for i in range(3)) + (incoming[j], -final[j])) for j in range(3))}


def forecast_closed(stocks, matrix, horizon_months):
    """Fixed-origin closed-stock path with a frozen matrix and no future inputs.

    E/U/N stocks and flows are masses in the caller's consistent units. Scope
    inflows/outflows are zero, and months are discrete transition intervals.
    """
    if type(horizon_months) is not int or not 0 <= horizon_months <= 1200:
        raise ValueError('horizon_months must be an integer in [0,1200]')
    initial = _vector(stocks)
    frozen = validate_matrix(matrix)
    initial_total = _sum(initial)
    current = initial
    months = []
    for horizon in range(1, horizon_months + 1):
        ledger = step(current, frozen)
        current = ledger['final']
        residual = _sum((*current, -initial_total))
        if not math.isclose(residual, 0., rel_tol=0., abs_tol=1e-10 * max(1., initial_total)):
            raise ValueError('fixed-origin path does not conserve mass')
        months.append(dict(horizon_months=horizon, stocks=current,
                           core_flows=ledger['core_flows'],
                           accounting_residual=ledger['accounting_residual'],
                           cumulative_accounting_residual=residual))
    return dict(states=STATES, initial=initial, matrix=frozen,
                horizon_months=horizon_months, final=current, months=months,
                scope='closed; no external inflows/outflows',
                information_set='initial stocks and fixed matrix only; no future observations')
