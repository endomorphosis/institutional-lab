"""Restricted fertility-rate calibration, not calibration of social mechanisms.

The observation operator averages twelve month-midpoints per single year of
age using fixed 2024 female population exposures. Rates fit in births/1000
female-years. Bounds and model form are fixed independently of 2025 outcomes.
"""
import math

KEYS = ('log_scale', 'linear', 'quadratic')
BOUNDS = ((-10., 7.), (-5., 5.), (-10., 0.))
BINS = tuple(range(15, 45, 5))


def validate_parameters(parameters):
    if not isinstance(parameters, dict) or set(parameters) != set(KEYS):
        raise ValueError('exact log_scale, linear, quadratic parameter schema required')
    for key, (lo, hi) in zip(KEYS, BOUNDS):
        v = parameters[key]
        if isinstance(v, bool) or not isinstance(v, (float, int)) or not math.isfinite(v) or not lo <= v <= hi:
            raise ValueError('invalid bounded parameter: ' + key)
    return parameters


def fertility_rate(age, parameters):
    """Annual birth count intensity per woman; calibrated domain [15,45)."""
    validate_parameters(parameters)
    if isinstance(age, bool) or not isinstance(age, (int, float)) or not math.isfinite(age) or age < 0:
        raise ValueError('age must be finite and nonnegative')
    if not 15 <= age < 45:
        return 0.
    x = (age - 30.) / 10.
    return math.exp(parameters['log_scale'] + parameters['linear']*x + parameters['quadratic']*x*x)/1000.


def female_exposures(population):
    """Select explicit single-age 2024 females, never life-table radix."""
    result = {}
    for r in population:
        if r['year'] != 2024: raise ValueError('fixed 2024 population required')
        if r['sex'] != 'female': continue
        a = r['age_start']
        if type(a) is not int or a in result: raise ValueError('invalid or duplicate age')
        if 15 <= a < 45:
            n = r['population']
            if r['age_end'] != a+1 or r['open_ended'] or isinstance(n, bool) or not isinstance(n, (int,float)) or not math.isfinite(n) or n <= 0:
                raise ValueError('positive single-age female exposure required')
            result[a] = float(n)
    if set(result) != set(range(15,45)): raise ValueError('complete female ages 15..44 required')
    return result


def _check_exposures(exposures):
    if set(exposures) != set(range(15,45)) or any(type(a) is not int for a in exposures):
        raise ValueError('exact ages 15..44 required')
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v <= 0 for v in exposures.values()):
        raise ValueError('positive finite exposures required')


def _operator(theta, exposures):
    predictions, jacobian = [], []
    for start in BINS:
        denominator = sum(exposures[a] for a in range(start,start+5))
        terms = [0.,0.,0.]
        for a in range(start,start+5):
            for m in range(12):
                x = (a+(m+.5)/12.-30.)/10.
                rate = math.exp(theta[0]+theta[1]*x+theta[2]*x*x)
                mass = rate*exposures[a]/(12.*denominator)
                for k, b in enumerate((1.,x,x*x)): terms[k] += mass*b
        predictions.append(terms[0]); jacobian.append(terms)
    return predictions, jacobian


def bin_predictions(parameters, exposures):
    validate_parameters(parameters); _check_exposures(exposures)
    return _operator([parameters[k] for k in KEYS],exposures)[0]


def _solve(matrix, rhs):
    a = [list(row)+[v] for row,v in zip(matrix,rhs)]
    for col in range(3):
        pivot = max(range(col,3),key=lambda i:abs(a[i][col]))
        a[col],a[pivot] = a[pivot],a[col]
        if abs(a[col][col]) < 1e-14: raise ValueError('rank deficient normal matrix')
        d = a[col][col]; a[col] = [v/d for v in a[col]]
        for i in range(3):
            if i != col:
                d = a[i][col]; a[i] = [v-d*w for v,w in zip(a[i],a[col])]
    return [row[3] for row in a]


def _rates(rows, year):
    selected = [r for r in rows if r['year'] == year and r['age_start'] in BINS]
    selected.sort(key=lambda r:r['age_start'])
    if [r['age_start'] for r in selected] != list(BINS): raise ValueError('six unique interior fertility bins required')
    values = []
    for r in selected:
        if r['age_end'] != r['age_start']+4: raise ValueError('fertility endpoints must be inclusive')
        if isinstance(r['births_per_1000_females'],bool): raise ValueError('boolean fertility rate')
        v = float(r['births_per_1000_females'])
        if not math.isfinite(v) or not 0 < v <= 1000: raise ValueError('invalid fertility rate')
        values.append(v)
    return values


def fit_fertility(training_rows, population):
    """Only 2024 rows accepted; no loader and no access to holdout values."""
    if any(r['year'] != 2024 for r in training_rows): raise ValueError('training accepts 2024 only')
    observed = _rates(training_rows,2024)
    exposures = female_exposures(population)
    totals = [sum(exposures[a] for a in range(s,s+5)) for s in BINS]
    weights = [v/sum(totals) for v in totals]
    theta = [4.5,0.,-1.]
    def objective(p): return sum(w*(y-t)**2 for w,y,t in zip(weights,_operator(p,exposures)[0],observed))
    initial = objective(theta); converged = False; reason = 'iteration limit'
    for iteration in range(1,201):
        pred,jac = _operator(theta,exposures)
        h = [[sum(w*j[a]*j[b] for w,j in zip(weights,jac)) for b in range(3)] for a in range(3)]
        g = [sum(w*j[a]*(y-t) for w,j,y,t in zip(weights,jac,pred,observed)) for a in range(3)]
        if max(abs(v) for v in g) < 1e-8:
            converged=True; reason='gradient tolerance'; break
        step = _solve(h,[-v for v in g]); old = objective(theta)
        accepted=False
        for power in range(40):
            candidate = [max(lo,min(hi,v+d*2.**(-power))) for v,d,(lo,hi) in zip(theta,step,BOUNDS)]
            new = objective(candidate)
            if new < old:
                theta=candidate; accepted=True; break
        if not accepted:
            reason='no improving representable step'; converged=max(abs(v) for v in g)<1e-5; break
        if old-new < 1e-12*(1+old):
            converged=True; reason='relative objective tolerance'; break
    pred,jac = _operator(theta,exposures)
    h = [[sum(w*j[a]*j[b] for w,j in zip(weights,jac)) for b in range(3)] for a in range(3)]
    inverse_columns = [_solve(h,[float(i==k) for i in range(3)]) for k in range(3)]
    condition = max(sum(abs(v) for v in row) for row in h)*max(sum(abs(inverse_columns[k][i]) for k in range(3)) for i in range(3))
    return dict(schema='institutional-lab/fertility-calibration/v1',parameters=dict(zip(KEYS,theta)),
        train_year=2024,domain='15 <= age < 45; edge bins remain empirical table forcing',
        bounds=dict(zip(KEYS,[list(b) for b in BOUNDS])),
        observation_operator='2024 female single-age population weighted 12 month-midpoint quadrature',
        objective='2024 exposure-weighted mean squared error, (births per 1000 female-years)^2',
        diagnostics=dict(initial_objective=initial,final_objective=objective(theta),iterations=iteration,converged=converged,stopping_reason=reason,normal_matrix_rank=3,normal_matrix_condition_inf=condition,active_bounds=[k for k,v,(lo,hi) in zip(KEYS,theta,BOUNDS) if v in (lo,hi)]),
        age_starts=list(BINS),observed_2024=observed,predicted_2024=pred,exposure_weights=weights,
        exposures_2024=totals,flat_2024_mean=sum(w*y for w,y in zip(weights,observed)),
        excluded_bins={'10-14':'sparse rounded edge rate outside predefined smooth interior domain','45-49':'sparse edge rate; reporting numerator includes births at 50+, outside smooth interior domain'},
        predeclared_comparisons=['fitted_curve','2024_profile_persistence','flat_2024_mean'],
        limitations=['Not a whole-model calibration','No causal social, institutional, genetic or behavioral parameters identified','No empirical confidence intervals: rounded aggregate rates are not microdata or independent life-table trials','2024 Census July population is a fixed comparison weight, not exact NCHS exposure denominator','Retrospective temporal assessment: 2025 was already inspected; not pristine unseen validation'])


def evaluate_fertility(artifact, heldout_rows):
    """Read frozen fit; evaluate all predeclared comparisons with training weights."""
    _validate_assessment_artifact(artifact)
    validate_parameters(artifact['parameters'])
    observed = _rates(heldout_rows,2025)
    predictions={'fitted_curve':list(artifact['predicted_2024']),'2024_profile_persistence':list(artifact['observed_2024']),'flat_2024_mean':[artifact['flat_2024_mean']]*6}
    weights=artifact['exposure_weights']
    metrics={name:dict(rmse=math.sqrt(sum(w*(p-y)**2 for w,p,y in zip(weights,pred,observed))),mae=sum(w*abs(p-y) for w,p,y in zip(weights,pred,observed)),bias=sum(w*(p-y) for w,p,y in zip(weights,pred,observed))) for name,pred in predictions.items()}
    return dict(year=2025,assessment='retrospective temporal assessment, not pristine unseen validation',units='births per 1000 female-years',weights='fixed 2024 female population shares',age_starts=list(BINS),observed=observed,predictions=predictions,metrics=metrics,candidate_failure=metrics['fitted_curve']['rmse']>=metrics['2024_profile_persistence']['rmse'],selection='No post-assessment model selection; default remains empirical table forcing')


def _validate_assessment_artifact(artifact):
    """Fail closed rather than let zip silently score incomplete fit vectors.

    These checks establish internal consistency, not source authentication.
    The caller separately records the persisted artifact's byte checksum.
    """
    if not isinstance(artifact, dict) or artifact.get('schema') != 'institutional-lab/fertility-calibration/v1':
        raise ValueError('unsupported fertility calibration artifact')
    if type(artifact.get('train_year')) is not int or artifact['train_year'] != 2024:
        raise ValueError('assessment requires the frozen 2024 training fit')
    if artifact.get('age_starts') != list(BINS):
        raise ValueError('assessment requires six ordered interior age bins')
    if artifact.get('predeclared_comparisons') != ['fitted_curve', '2024_profile_persistence', 'flat_2024_mean']:
        raise ValueError('assessment requires all predeclared comparisons')
    for name in ('predicted_2024', 'observed_2024', 'exposure_weights', 'exposures_2024'):
        values = artifact.get(name)
        if not isinstance(values, (list, tuple)) or len(values) != len(BINS):
            raise ValueError('six entries required: ' + name)
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in values):
            raise ValueError('positive finite values required: ' + name)
    weights = artifact['exposure_weights']
    total = sum(artifact['exposures_2024'])
    if not math.isfinite(total) or not math.isclose(sum(weights), 1., rel_tol=0., abs_tol=1e-12):
        raise ValueError('training exposure weights must sum to one')
    if any(not math.isclose(w, n/total, rel_tol=1e-12, abs_tol=1e-15) for w, n in zip(weights, artifact['exposures_2024'])):
        raise ValueError('weights must match fixed training exposures')
    flat = artifact.get('flat_2024_mean')
    if isinstance(flat, bool) or not isinstance(flat, (int, float)) or not math.isfinite(flat) or not math.isclose(flat, sum(w*y for w, y in zip(weights, artifact['observed_2024'])), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('flat comparator must match the weighted training mean')
