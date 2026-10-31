"""Restricted ACS 2024 marginal economic anchors, not a causal society model.

Income is household income in the past 12 months, in 2024 inflation-adjusted
US dollars; it is not a wage, per-person resource, wealth, or synthetic food.
The default observation representation is the sixteen B19001 bin shares. An
optional positive lognormal is fitted to those shares only. B19013 and B19083
are separate same-year cross-statistic checks, not an independent future test.
This module does not load sources, infer a household joint distribution, or
estimate survey uncertainty. Callers must separately verify source provenance.
"""

import math


INCOME_EDGES_USD = (None, 10000, 15000, 20000, 25000, 30000, 35000,
                    40000, 45000, 50000, 60000, 75000, 100000, 125000,
                    150000, 200000, None)
PARAMETER_KEYS = ('log_median_usd', 'log_standard_deviation')
# Fixed, broad modeling bounds, not confidence bounds or a preregistration.
PARAMETER_BOUNDS = ((math.log(1000.), math.log(500000.)), (.05, 3.))
FIT_SCHEMA = 'institutional-lab/household-income-calibration/v1'
LIMITATIONS = [
    'Restricted descriptive marginal calibration, not whole-society or causal validation.',
    'B19001 survey estimates are not independent multinomial subjects; no 95% confidence intervals, likelihood, or sampling p-values are inferred from their counts.',
    'Positive lognormal support cannot represent zero or negative/loss household income in the lowest observed bin.',
    'The $200,000+ bin is open: tail shape, tail conditional mean, and overall mean are not identified by these bin counts.',
    'Parameter bounds and positive lognormal shape are modeling assumptions, not empirical uncertainty bounds.',
    'Income is household past-12-month income in 2024 inflation-adjusted USD, not wages, wealth, per-person resources, or synthetic food.',
    'Median and Gini checks use the same ACS year and related survey data; they are not independent or future holdouts.',
    'These aggregate tables do not identify a household size/type/age-income-employment joint distribution; applying this marginal to subgroups assumes independence, rather than using separate joint evidence.',
    'No institutional, behavioral, genetic, or resource-conversion mechanism is identified.'
]


def _number(value, name, minimum=0., strictly_positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('invalid finite numeric value: ' + name)
    try:
        numeric = float(value)
    except (OverflowError, ValueError) as error:
        raise ValueError('invalid finite numeric value: ' + name) from error
    if not math.isfinite(numeric) or numeric < minimum or (strictly_positive and numeric <= 0):
        raise ValueError('invalid finite numeric value: ' + name)
    return numeric


def _year(data):
    if not isinstance(data, dict) or type(data.get('year')) is not int or data['year'] != 2024:
        raise ValueError('explicit ACS year 2024 required')


def _income_rows(income):
    _year(income)
    if (income.get('currency') != 'USD' or type(income.get('dollar_year')) is not int
            or income['dollar_year'] != 2024 or income.get('universe') != 'households'):
        raise ValueError('households in 2024 inflation-adjusted USD required')
    total = _number(income.get('total_households'), 'total_households', strictly_positive=True)
    rows = income.get('bins')
    if not isinstance(rows, (list, tuple)) or len(rows) != 16:
        raise ValueError('sixteen ordered B19001 bins required')
    result = []
    for i, row in enumerate(rows):
        variable = f'B19001_{i + 2:03d}E'
        if not isinstance(row, dict) or row.get('variable') != variable:
            raise ValueError('invalid ordered B19001 variable')
        for field, edge in (('lower_usd', INCOME_EDGES_USD[i]), ('upper_usd', INCOME_EDGES_USD[i + 1])):
            if field not in row or (edge is None and row[field] is not None):
                raise ValueError('invalid income category endpoint: ' + field)
            if edge is not None and _number(row[field], field) != edge:
                raise ValueError('B19001 category endpoints must match published bins')
        result.append(dict(variable=variable, lower_usd=INCOME_EDGES_USD[i],
                           upper_usd=INCOME_EDGES_USD[i + 1],
                           count=_number(row.get('count'), variable)))
    try:
        summed = math.fsum(r['count'] for r in result)
    except OverflowError as error:
        raise ValueError('income bin total must be finite') from error
    if not math.isclose(summed, total, rel_tol=1e-12, abs_tol=1e-6):
        raise ValueError('B19001 bin counts must sum to total households')
    return total, result


def validate_income_parameters(parameters):
    if not isinstance(parameters, dict) or set(parameters) != set(PARAMETER_KEYS):
        raise ValueError('exact two-parameter lognormal schema required')
    for key, (lower, upper) in zip(PARAMETER_KEYS, PARAMETER_BOUNDS):
        value = _number(parameters[key], key)
        if not lower <= value <= upper:
            raise ValueError('income parameter outside fixed modeling bounds: ' + key)
    return parameters


def _operator(theta):
    """Category probabilities and derivatives, including the two open bins."""
    mu, sigma = theta
    cdfs, survivals, derivatives = [0.], [1.], [(0., 0.)]
    for edge in INCOME_EDGES_USD[1:-1]:
        z = (math.log(edge) - mu) / sigma
        cdfs.append(.5 * math.erfc(-z / math.sqrt(2.)))
        survivals.append(.5 * math.erfc(z / math.sqrt(2.)))
        density = math.exp(-.5 * z * z) / math.sqrt(2. * math.pi)
        derivatives.append((-density / sigma, -density * z / sigma))
    cdfs.append(1.); survivals.append(0.); derivatives.append((0., 0.))
    probabilities, jacobian = [], []
    for i in range(16):
        # Survival differences avoid catastrophic cancellation in the upper tail.
        probabilities.append(survivals[i] - survivals[i + 1] if cdfs[i] > .5 else cdfs[i + 1] - cdfs[i])
        jacobian.append(tuple(derivatives[i + 1][k] - derivatives[i][k] for k in range(2)))
    return probabilities, jacobian


def income_bin_probabilities(parameters):
    """Lognormal category probabilities; no simulated draws or implicit means."""
    validate_income_parameters(parameters)
    return _operator([parameters[k] for k in PARAMETER_KEYS])[0]


def _objective(theta, observed):
    return math.fsum((p - y) ** 2 for p, y in zip(_operator(theta)[0], observed)) / 16.


def _project(theta):
    return [max(lo, min(hi, v)) for v, (lo, hi) in zip(theta, PARAMETER_BOUNDS)]


def _gradient(theta, observed):
    probabilities, jacobian = _operator(theta)
    return [math.fsum(2. * (p - y) * j[k] for p, y, j in zip(probabilities, observed, jacobian)) / 16.
            for k in range(2)]


def _projected_gradient(theta, observed):
    gradient = _gradient(theta, observed)
    return [0. if (v == lo and g > 0.) or (v == hi and g < 0.) else g
            for v, g, (lo, hi) in zip(theta, gradient, PARAMETER_BOUNDS)]


def _optimize(observed):
    """Fixed grid + deterministic bounded eight-direction pattern searches.

    No random seed, validation statistic, estimated sample size, likelihood,
    or survey MOE influences optimization. Convergence is numerical only.
    """
    grid = [[lo + (hi - lo) * i / 20. for i in range(21)] for lo, hi in PARAMETER_BOUNDS]
    seeds = sorted((_objective([mu, sigma], observed), mu, sigma)
                   for mu in grid[0] for sigma in grid[1])[:5]
    initial = seeds[0][0]
    best = None
    total_iterations = 0
    directions = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    for _, mu, sigma in seeds:
        theta = [mu, sigma]
        steps = [(hi - lo) / 20. for lo, hi in PARAMETER_BOUNDS]
        loss = _objective(theta, observed)
        reason = 'iteration limit'
        for iteration in range(1, 2001):
            candidates = []
            for direction in directions:
                candidate = _project([p + s * d for p, s, d in zip(theta, steps, direction)])
                candidates.append((_objective(candidate, observed), candidate))
            new_loss, candidate = min(candidates)
            if new_loss < loss:
                theta, loss = candidate, new_loss
            else:
                steps = [s / 2. for s in steps]
            if max(s / (hi - lo) for s, (lo, hi) in zip(steps, PARAMETER_BOUNDS)) < 1e-10:
                reason = 'bounded pattern step tolerance'
                break
        total_iterations += iteration
        projected_gradient_norm = max(abs(g) for g in _projected_gradient(theta, observed))
        converged = reason != 'iteration limit' and projected_gradient_norm < 1e-8
        candidate_result = (loss, tuple(theta), reason, converged, projected_gradient_norm)
        if best is None or candidate_result[:2] < best[:2]:
            best = candidate_result
    loss, theta, reason, converged, gradient_norm = best
    return list(theta), dict(initial_objective=initial, final_objective=loss,
                            converged=converged, stopping_reason=reason,
                            iterations=total_iterations, grid_points=441, local_starts=5,
                            projected_gradient_norm=gradient_norm,
                            active_bounds=[key for key, value, bounds in zip(PARAMETER_KEYS, theta, PARAMETER_BOUNDS) if value in bounds])


def fit_household_income(income):
    """Fit B19001 proportions only; nested validation fields are never read.

    Counts are survey estimates used only to construct shares. The objective
    is the unweighted mean of sixteen squared probability residuals. Changing
    all counts and the total by the same factor does not change this objective.
    """
    total, rows = _income_rows(income)
    observed = [r['count'] / total for r in rows]
    theta, diagnostics = _optimize(observed)
    predicted = _operator(theta)[0]
    residuals = [p - y for p, y in zip(predicted, observed)]
    diagnostics.update(rmse_bin_share=math.sqrt(diagnostics['final_objective']),
                       max_absolute_bin_share_error=max(abs(v) for v in residuals),
                       total_variation_distance=.5 * math.fsum(abs(v) for v in residuals))
    for row, y, p, residual in zip(rows, observed, predicted, residuals):
        row.update(observed_share=y, fitted_share=p, residual_fitted_minus_observed=residual)
    return dict(schema=FIT_SCHEMA, year=2024, dollar_year=2024, currency='USD',
                universe='households', total_households=total,
                parameters=dict(zip(PARAMETER_KEYS, theta)),
                bounds={key: list(bounds) for key, bounds in zip(PARAMETER_KEYS, PARAMETER_BOUNDS)},
                parameter_definition={'log_median_usd': 'natural log of positive household income median in 2024 USD',
                                      'log_standard_deviation': 'standard deviation of natural log of positive household income'},
                model='bounded positive-income lognormal descriptive approximation',
                observation_operator='lognormal probability mass in the sixteen B19001 categories; lowest model interval (0,10000), highest [200000,infinity)',
                objective='mean over 16 bins of (predicted probability - survey estimate count / total households)^2; equal bin weights',
                optimizer='fixed 21x21 grid, five bounded deterministic pattern-search starts',
                fit_variables=[r['variable'] for r in rows],
                excluded_cross_check_variables=['B19013_001E', 'B19083_001E'],
                diagnostics=diagnostics, bins=rows,
                default_representation='observed B19001 category shares, not fitted lognormal',
                limitations=list(LIMITATIONS))


def _validated_fit(artifact):
    if not isinstance(artifact, dict) or artifact.get('schema') != FIT_SCHEMA:
        raise ValueError('unsupported household-income fit artifact')
    total, rows = _income_rows(artifact)
    validate_income_parameters(artifact.get('parameters'))
    predicted = income_bin_probabilities(artifact['parameters'])
    for row, original, probability in zip(rows, artifact['bins'], predicted):
        observed = _number(original.get('observed_share'), 'observed_share')
        fitted = _number(original.get('fitted_share'), 'fitted_share')
        if not math.isclose(observed, row['count'] / total, rel_tol=1e-12, abs_tol=1e-14):
            raise ValueError('observed shares do not match income counts')
        if not math.isclose(fitted, probability, rel_tol=1e-12, abs_tol=1e-14):
            raise ValueError('fitted shares do not match frozen parameters')
    return artifact


def evaluate_income_checks(artifact, validation):
    """Compare frozen parameters to same-year statistics without refitting.

    The source MOEs (if supplied) are not independent standard errors of model
    misfit; neither model uncertainty nor a cross-statistic covariance matrix
    is available here. No acceptance threshold or post-check tuning is added.
    """
    _validated_fit(artifact)
    _year(validation)
    median = _number(validation.get('median_income_usd'), 'median_income_usd', strictly_positive=True)
    gini = _number(validation.get('gini'), 'gini')
    if gini > 1.:
        raise ValueError('Gini must lie in [0,1]')
    mu = artifact['parameters']['log_median_usd']
    sigma = artifact['parameters']['log_standard_deviation']
    model_median = math.exp(mu)
    model_gini = math.erf(sigma / 2.)
    return dict(year=2024, assessment='same-year cross-statistic checks; not independent or future holdout',
                fitting_exclusion='B19013 and B19083 were excluded from the objective; no refitting or model selection here',
                median=dict(variable='B19013_001E', units='2024 inflation-adjusted USD per household',
                            observed=median, model_implied=model_median,
                            signed_difference=model_median - median, relative_difference=model_median / median - 1.),
                gini=dict(variable='B19083_001E', units='Gini coefficient', observed=gini,
                          model_implied=model_gini, signed_difference=model_gini - gini),
                decision='Discrepancies retained; no empirical pass threshold or statistical significance claim supplied.',
                uncertainty='No sampling confidence intervals for model parameters or discrepancies from aggregate count estimates.')


def expected_income_bin_counts(artifact, expected_households, basis='observed'):
    """Scale marginal shares to fractional expected household counts.

    This creates no empirical individual or joint records. Use for an entire
    household population; applying it separately by size/type/age presumes
    independence, which the source marginals do not identify.
    """
    _validated_fit(artifact)
    total = _number(expected_households, 'expected_households')
    if basis not in ('observed', 'fitted'):
        raise ValueError('basis must be observed or fitted')
    if basis == 'fitted' and artifact.get('diagnostics', {}).get('converged') is not True:
        raise ValueError('cannot apply an unconverged fitted approximation')
    return dict(expected_households=total, basis=basis,
                units='expected households; income categories in 2024 inflation-adjusted USD',
                bins=[dict(variable=r['variable'], lower_usd=r['lower_usd'], upper_usd=r['upper_usd'],
                           share=r[basis + '_share'], expected_households=total * r[basis + '_share'])
                      for r in artifact['bins']],
                joint_distribution='No observed income-size-type-age-employment joint distribution is supplied by these aggregate tables; subgroup application assumes independence instead of using separate joint evidence.',
                within_bin_income='Unspecified; no category midpoint, top-tail mean, or household income draw invented.')


def employment_rates(employment):
    """B23025 ACS status rates, explicitly restricted to people aged 16+.

    Civilian population = E001 - E006; civilian labor force = E003.
    The Armed Forces count is not civilian employment or civilian unemployment.
    These ACS survey status concepts are not asserted equivalent to BLS CPS.
    """
    _year(employment)
    if employment.get('universe') != 'population 16 years and over':
        raise ValueError('B23025 population 16 years and over universe required')
    estimates = employment.get('estimates')
    keys = [f'B23025_{i:03d}E' for i in range(1, 8)]
    if not isinstance(estimates, dict) or set(estimates) != set(keys):
        raise ValueError('exact seven B23025 estimate variables required')
    total, labor, civilian_labor, employed, unemployed, armed, nonlabor = [_number(estimates[k], k) for k in keys]
    for left, right in ((total, labor + nonlabor), (labor, civilian_labor + armed), (civilian_labor, employed + unemployed)):
        if not math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-6):
            raise ValueError('inconsistent B23025 partition totals')
    civilian_population = total - armed
    if total <= 0 or civilian_population <= 0 or civilian_labor <= 0:
        raise ValueError('positive total, civilian population, and civilian labor-force denominators required')
    return dict(year=2024, universe='population 16 years and over',
                counts=dict(population_16_plus=total, labor_force_including_armed_forces=labor,
                            civilian_population_16_plus=civilian_population, civilian_labor_force=civilian_labor,
                            civilian_employed=employed, civilian_unemployed=unemployed,
                            armed_forces=armed, not_in_labor_force=nonlabor),
                rates=dict(civilian_labor_force_participation=civilian_labor / civilian_population,
                           civilian_employment_population=employed / civilian_population,
                           civilian_unemployed_population=unemployed / civilian_population,
                           civilian_not_in_labor_force_population=nonlabor / civilian_population,
                           civilian_unemployment=unemployed / civilian_labor,
                           armed_forces_share_population_16_plus=armed / total),
                denominators=dict(civilian_labor_force_participation='civilian_population_16_plus',
                                  civilian_employment_population='civilian_population_16_plus',
                                  civilian_unemployed_population='civilian_population_16_plus',
                                  civilian_not_in_labor_force_population='civilian_population_16_plus',
                                  civilian_unemployment='civilian_labor_force',
                                  armed_forces_share_population_16_plus='population_16_plus'),
                limitations=['ACS status concepts, not asserted equivalent to BLS CPS unemployment definitions.',
                             'Children under 16 are outside this universe, not unemployed or assigned adult labor-force rates.',
                             'Armed Forces are reported separately, excluded from civilian denominators.',
                             'Aggregate person-status marginals do not identify household income, wages, age-specific behavior, or causal mechanisms.'])


def calibrated_economic_snapshot(income, employment, expected_households=None):
    """Serializable measured marginals + optional descriptive fit and checks.

    There is deliberately no automatic bridge to historical resource gates,
    institution effects, synthetic household joint records, or wage dynamics.
    """
    fit = fit_household_income(income)
    snapshot = dict(schema='institutional-lab/empirical-economic-snapshot/v1', year=2024,
                    income_calibration=fit, employment=employment_rates(employment),
                    scope='separate ACS household-income and civilian16+ status marginals, not an integrated causal economy',
                    limitations=list(LIMITATIONS))
    if 'validation' in income:
        snapshot['income_cross_statistic_checks'] = evaluate_income_checks(fit, income['validation'])
    if expected_households is not None:
        snapshot['expected_income_counts'] = expected_income_bin_counts(fit, expected_households)
    return snapshot
