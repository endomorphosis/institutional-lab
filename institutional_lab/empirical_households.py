"""Nonnegative household marginal closure, not household transition dynamics.

ACS B11016 counts housing units by household type and size; B11002 counts all
people in each household type (including nonrelatives). Their distinct survey
weights need not describe one coherent set of micro-households. The fitted 7+
occupancies below are therefore *effective algebraic mass-closure parameters*,
not observations or identification of real tail means. No individual households,
relationships, behavioral parameters, genes, or institutional effects are fitted.

This module performs no network access and modifies no source or legacy model.
Use ``fit_household_marginals(targets)`` followed by
``synthesize_households(fit, population, reweight=True)`` for explicit static
composition reweighting onto a separate demographic population universe.
"""

from copy import deepcopy
import json
import math
from pathlib import Path


HOUSEHOLD_TYPES = ('family', 'nonfamily')
SIZE_LABELS = ('1', '2', '3', '4', '5', '6', '7+')
CALIBRATION_SCHEMA = 'institutional-lab/household-calibration/v1'
STATE_SCHEMA = 'institutional-lab/household-expected-masses/v1'
_REQUIRED = (
    'household_counts_by_type_and_size', 'household_population_by_type',
    'household_population', 'group_quarters_population', 'population_total',
    'household_totals_by_type', 'total_households', 'year', 'geography',
)
_LIMITATIONS = (
    'This is expected marginal mass reconstruction, not generated individual households.',
    'ACS person and housing-unit weights differ. Effective 7+ occupancies absorb '
    'cross-table weighting discrepancies; they are not observed physical tail means.',
    'Family-household population includes nonrelatives; family members alone are not '
    'the correct resident target.',
    'Static ratio reweighting freezes composition. It is not empirically validated '
    'household formation/dissolution dynamics or an independent causal household response.',
    'Source annual ACS survey estimates and a demographic July population estimate '
    'are separate statistical universes, even when their totals nearly agree.',
    'No age, relationship, household-subtype-by-size joint distribution, genomic, '
    'behavioral, resource, or institutional causal parameters are identified.',
    'Exact in-sample accounting and nonnegative fits verify construction only; '
    'they are not independent prediction or whole-society validation.',
    'No empirical confidence intervals are estimated. Published ACS margins of '
    'error, if supplied in provenance, are not a joint covariance model.',
)


class InfeasibleHouseholdMarginals(ValueError):
    """An exact nonnegative closure is impossible; diagnostics remain inspectable."""

    def __init__(self, message, diagnostics):
        super().__init__(message)
        self.diagnostics = deepcopy(diagnostics)


def _number(value, name):
    try:
        valid = (not isinstance(value, bool) and isinstance(value, (int, float))
                 and math.isfinite(value) and value >= 0)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError(name + ' must be a finite nonnegative number, not a boolean')
    return float(value)


def _sum(values, name):
    try:
        return _number(math.fsum(values), name)
    except (OverflowError, ValueError) as exc:
        raise ValueError(name + ' must have a finite nonnegative sum') from exc


def _tolerance(*values):
    # Numerical accounting tolerance, never an empirical uncertainty interval.
    # No absolute floor: it must not silently accept positive people/households
    # when the corresponding exact constraint is zero, even for tiny masses.
    return 8 * max(math.ulp(float(v)) for v in values)


def _identity(actual, target, name):
    residual = actual - target
    if abs(residual) > _tolerance(actual, target):
        raise InfeasibleHouseholdMarginals(
            'inconsistent ' + name,
            {'constraint': name, 'actual': actual, 'target': target,
             'residual': residual, 'units': 'persons' if 'population' in name else 'households'},
        )
    return residual


def _type_values(value, name):
    if not isinstance(value, dict) or set(value) != set(HOUSEHOLD_TYPES):
        raise ValueError(name + ' requires exactly family and nonfamily')
    return {kind: _number(value[kind], name + '.' + kind) for kind in HOUSEHOLD_TYPES}


def _targets(marginals):
    if not isinstance(marginals, dict):
        raise ValueError('household marginals must be an object')
    missing = [key for key in _REQUIRED if key not in marginals]
    if missing:
        raise ValueError('missing household marginals: ' + ', '.join(missing))
    year, geography = marginals['year'], marginals['geography']
    if type(year) is not int or not 1900 <= year <= 2200:
        raise ValueError('household source year must be an integer in 1900..2200')
    if not isinstance(geography, str) or not geography.strip():
        raise ValueError('household source geography must be nonempty')
    for key in ('size_labels', 'size_bin_labels'):
        if key in marginals and marginals[key] != list(SIZE_LABELS):
            raise ValueError('household size labels must be ordered 1..6, 7+')
    counts = marginals['household_counts_by_type_and_size']
    if not isinstance(counts, dict) or set(counts) != set(HOUSEHOLD_TYPES):
        raise ValueError('household counts require exactly family and nonfamily')
    normalized = {}
    for kind in HOUSEHOLD_TYPES:
        values = counts[kind]
        if not isinstance(values, (list, tuple)) or len(values) != len(SIZE_LABELS):
            raise ValueError(kind + ' requires seven household count bins: 1..6, 7+')
        normalized[kind] = [_number(v, kind + ' household count') for v in values]
    if normalized['family'][0] != 0:
        raise ValueError('one-person family households are a structural zero')
    result = dict(year=year, geography=geography,
                  household_counts_by_type_and_size=normalized)
    for key in ('household_population_by_type', 'household_totals_by_type'):
        result[key] = _type_values(marginals[key], key)
    for key in ('household_population', 'group_quarters_population',
                'population_total', 'total_households'):
        result[key] = _number(marginals[key], key)
    provenance = marginals.get('provenance', {})
    if not isinstance(provenance, dict):
        raise ValueError('household provenance must be an object')
    try:
        # Round trip guarantees finite, detached, portable metadata, not authenticity.
        result['provenance'] = json.loads(json.dumps(provenance, allow_nan=False))
    except (TypeError, ValueError) as exc:
        raise ValueError('household provenance must be finite JSON-compatible data') from exc
    return result


def _registry(parameters):
    return {
        'status_definitions': {
            'anchored': 'Supplied source estimates; authenticity is not established by this fitter.',
            'estimated': 'Algebraically fitted conditional on explicit marginal-closure assumptions.',
            'assumed': 'A modeling or numerical convention, not estimated from these observations.',
            'unidentified': 'Not determined by the available household marginal evidence.',
        },
        'parameters': [
            {'name': 'household_counts_by_type_and_size', 'status': 'anchored',
             'units': 'households', 'source_contract': 'ACS B11016, housing-unit weights'},
            {'name': 'household_totals_by_type', 'status': 'anchored',
             'units': 'households', 'source_contract': 'ACS B11001 verification margins'},
            {'name': 'household_population_by_type', 'status': 'anchored',
             'units': 'persons', 'source_contract': 'ACS B11002 residents including nonrelatives; person weights'},
            {'name': 'group_quarters_population', 'status': 'anchored',
             'units': 'persons', 'source_contract': 'ACS B26001; not households'},
            {'name': 'population_total', 'status': 'anchored', 'units': 'persons',
             'source_contract': 'ACS B01001; retained separately from demographic population'},
            *[{'name': 'effective_7plus_occupancy_for_mass_closure.' + kind,
               'status': 'estimated' if parameters[kind] is not None else 'unidentified',
               'value': parameters[kind], 'units': 'persons per household',
               'identification': 'Unique algebraic coefficient conditional on fixed counts and '
               'assigning the entire cross-table person-mass residual to this 7+ cell; '
               'not identification of physical occupancy.' if parameters[kind] is not None else
               'No 7+ households; occupancy is undefined and never replaced by seven.'}
              for kind in HOUSEHOLD_TYPES],
            {'name': 'closed_size_bin_occupancy', 'status': 'assumed',
             'value': [1, 2, 3, 4, 5, 6], 'units': 'persons per household',
             'interpretation': 'Exact size labels used as closure coefficients across differently weighted tables.'},
            {'name': 'demographic_ratio_reweighting', 'status': 'assumed',
             'interpretation': 'Opt-in common population ratio, frozen household composition, no transitions.'},
            {'name': 'physical_7plus_means_and_microhousehold_joint_distribution', 'status': 'unidentified'},
            {'name': 'household_formation_dissolution_genomic_institutional_causal_parameters', 'status': 'unidentified'},
        ],
    }


def fit_household_marginals(marginals):
    """Fit an exact nonnegative expected-mass closure to explicit source targets.

    Required fields: ``household_counts_by_type_and_size`` (family/nonfamily,
    each seven bins 1..6/7+), ``household_population_by_type``,
    ``household_totals_by_type``, ``household_population``,
    ``group_quarters_population``, ``population_total``, ``total_households``,
    ``year``, and ``geography``. Optional ``provenance`` is retained detached.

    Conditional least squares has two separable coefficients with lower bound
    seven: min sum_t(P_t - sum_{k<7} k H_tk - theta_t H_t7)^2.
    Counts are exact nonnegative constraints, not freely estimated parameters.
    An incompatible exact fit raises InfeasibleHouseholdMarginals, with residuals.
    """
    targets = _targets(marginals)
    counts = targets['household_counts_by_type_and_size']
    totals = targets['household_totals_by_type']
    populations = targets['household_population_by_type']
    residuals = {}
    for kind in HOUSEHOLD_TYPES:
        residuals['households.' + kind] = _identity(
            _sum(counts[kind], kind + ' household count'), totals[kind], kind + ' household counts')
    residuals['households.total'] = _identity(
        _sum(totals.values(), 'household totals'), targets['total_households'], 'total household counts')
    residuals['population.households'] = _identity(
        _sum(populations.values(), 'household populations'), targets['household_population'],
        'household population by type')
    residuals['population.total'] = _identity(
        _sum([targets['household_population'], targets['group_quarters_population']], 'population total'),
        targets['population_total'], 'household plus group-quarters population')
    parameters, residents, by_type = {}, {}, {}
    for kind in HOUSEHOLD_TYPES:
        values, target = counts[kind], populations[kind]
        closed = _sum(((i + 1) * value for i, value in enumerate(values[:-1])),
                      kind + ' closed-bin resident mass')
        tail_count = values[-1]
        minimum = _sum([closed, 7 * tail_count], kind + ' minimum population')
        if tail_count == 0:
            effective = None
            fitted = closed
            reason = 'No 7+ cell can absorb a nonzero population residual.'
        else:
            effective = max(7., (target - closed) / tail_count)
            if not math.isfinite(effective):
                raise ValueError(kind + ' effective 7+ occupancy is nonfinite')
            fitted = _sum([closed, tail_count * effective], kind + ' fitted population')
            reason = 'Required 7+ effective occupancy is below its lower bound of seven.'
        residual = fitted - target
        by_type[kind] = dict(closed_bin_population=closed, seven_plus_households=tail_count,
                             minimum_population=minimum, target_population=target,
                             fitted_population=fitted, population_residual=residual,
                             effective_7plus_occupancy_for_mass_closure=effective,
                             units={'population': 'persons', 'counts': 'households',
                                    'occupancy': 'persons per household'})
        if abs(residual) > _tolerance(fitted, target):
            raise InfeasibleHouseholdMarginals(kind + ': ' + reason, by_type[kind])
        parameters[kind] = effective
        residents[kind] = [(i + 1) * value for i, value in enumerate(values[:-1])] + [
            0. if effective is None else values[-1] * effective]
        residuals['population.' + kind] = residual
    return dict(
        schema=CALIBRATION_SCHEMA,
        reconstruction_kind='effective_marginal_mass_closure_not_physical_households',
        physical_household_reconstruction_supported=False,
        joint_microstructure_identified=False,
        empirical_joint_compatibility='not_established',
        algebraic_mass_closure_feasible=True,
        source_targets=deepcopy(targets), size_labels=list(SIZE_LABELS),
        units=dict(household_counts='households', resident_masses='persons',
                   group_quarters='persons, not households', occupancy='persons per household'),
        parameters={'effective_7plus_occupancy_for_mass_closure': parameters},
        fitted_household_counts_by_type_and_size=deepcopy(counts),
        fitted_resident_mass_by_type_and_size=residents,
        diagnostics=dict(
            method='Closed-form bounded least squares with exact nonnegative count and population constraints',
            objective='Sum of squared household-type resident-mass residuals, persons squared',
            objective_value=math.fsum(value * value for key, value in residuals.items()
                                      if key in ('population.family', 'population.nonfamily')),
            residuals=residuals, by_type=by_type,
            max_abs_constraint_residual=max(abs(value) for value in residuals.values()),
            identified_conditional_coefficients=sum(value is not None for value in parameters.values()),
            physical_tail_mean_identification=False,
            source_authentication='Not established; this API checks supplied values and arithmetic only',
        ),
        parameter_registry=_registry(parameters), limitations=list(_LIMITATIONS),
    )


def load_household_marginals(path):
    """Read a canonical target JSON or source artifact's calibration_targets.

    No source-byte authentication is claimed. Source loaders may independently
    verify snapshots/manifests; this function only normalizes supplied targets.
    """
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError) as exc:
        raise ValueError('cannot read household marginal JSON') from exc
    if not isinstance(data, dict):
        raise ValueError('household marginal JSON must be an object')
    return _targets(data.get('calibration_targets', data))


def _revalidated_fit(calibration):
    if not isinstance(calibration, dict) or calibration.get('schema') != CALIBRATION_SCHEMA:
        raise ValueError('unsupported household calibration artifact')
    expected = fit_household_marginals(calibration.get('source_targets'))
    # Do not trust modified coefficients, incomplete vectors, or stale diagnostics.
    # Refit and compare every generated field; metadata authenticity is separate.
    try:
        actual_json = json.dumps(calibration, sort_keys=True, allow_nan=False)
        expected_json = json.dumps(expected, sort_keys=True, allow_nan=False)
    except (ValueError, TypeError) as exc:
        raise ValueError('household calibration must be finite JSON-compatible data') from exc
    if actual_json != expected_json:
        raise ValueError('household calibration differs from reconstruction of its source targets; refit it')
    return expected


def synthesize_households(calibration, demographic_population=None, *, reweight=False):
    """Return expected marginal masses, optionally ratio-bound to demography.

    A demographic total unequal to the ACS source total requires explicit
    ``reweight=True``. All household counts, resident masses, and group quarters
    then share one scale factor. Repeated calls at successive demographic states
    are static marginal rebalancing, NOT estimated household event dynamics.
    """
    if type(reweight) is not bool:
        raise ValueError('reweight must be an explicit boolean')
    fit = _revalidated_fit(calibration)
    targets = fit['source_targets']
    source_population = targets['population_total']
    total = source_population if demographic_population is None else _number(
        demographic_population, 'demographic_population')
    if total != source_population and not reweight:
        raise ValueError('different ACS and demographic population universes require explicit reweight=True')
    if source_population == 0:
        if total != 0:
            raise ValueError('cannot ratio-reweight an empty source population to a positive demographic population')
        scale = 1.
        policy = 'Empty source and target; ratio undefined, zero masses retained with unit scale.'
    else:
        scale = total / source_population if reweight else 1.
        policy = 'Static common-ratio marginal rebalancing.' if reweight else 'Source-universe masses; no reweighting.'
    if not math.isfinite(scale):
        raise ValueError('population reweighting scale must be finite')
    counts, residents, totals, populations, means = {}, {}, {}, {}, {}
    for kind in HOUSEHOLD_TYPES:
        source_counts = fit['fitted_household_counts_by_type_and_size'][kind]
        effective = fit['parameters']['effective_7plus_occupancy_for_mass_closure'][kind]
        counts[kind] = [_number(value * scale, kind + ' expected household count') for value in source_counts]
        residents[kind] = [(i + 1) * value for i, value in enumerate(counts[kind][:-1])] + [
            0. if effective is None else counts[kind][-1] * effective]
        totals[kind] = _sum(counts[kind], kind + ' expected households')
        populations[kind] = _sum(residents[kind], kind + ' expected residents')
        means[kind] = populations[kind] / totals[kind] if totals[kind] else None
    household_population = _sum(populations.values(), 'expected household population')
    household_count = _sum(totals.values(), 'expected household count')
    group_quarters = _number(targets['group_quarters_population'] * scale, 'expected group quarters')
    balance = _identity(_sum([household_population, group_quarters], 'expected population total'),
                        total, 'expected household plus group-quarters population')
    mean = household_population / household_count if household_count else None
    count_mass_residual = (household_count * mean if mean is not None else 0.) - household_population
    applied = {
        'household_totals_by_type': {kind: value * scale for kind, value in targets['household_totals_by_type'].items()},
        'household_population_by_type': {kind: value * scale for kind, value in targets['household_population_by_type'].items()},
        'total_households': targets['total_households'] * scale,
        'household_population': targets['household_population'] * scale,
        'group_quarters_population': targets['group_quarters_population'] * scale,
        'population_total': total,
    }
    return dict(
        schema=STATE_SCHEMA, year=targets['year'], geography=targets['geography'],
        reconstruction_kind='effective_marginal_mass_closure_not_physical_households',
        physical_household_reconstruction_supported=False,
        joint_microstructure_identified=False,
        empirical_joint_compatibility='not_established',
        algebraic_mass_closure_feasible=True,
        size_labels=list(SIZE_LABELS),
        source_targets=deepcopy(targets), applied_targets=applied,
        demographic_population=total,
        expected_household_counts_by_type_and_size=counts,
        expected_resident_mass_by_type_and_size=residents,
        household_totals_by_type=totals, household_population_by_type=populations,
        total_households=household_count, household_population=household_population,
        group_quarters_population=group_quarters,
        mean_effective_occupancy_by_type=means, mean_effective_occupancy=mean,
        parameters=deepcopy(fit['parameters']),
        bridge=dict(reweighting_requested=reweight, scale_factor=scale, policy=policy,
                    source_population=source_population, demographic_population=total,
                    demographic_minus_source_population=total - source_population,
                    source_household_share=targets['household_population'] / source_population if source_population else None,
                    source_group_quarters_share=targets['group_quarters_population'] / source_population if source_population else None,
                    mechanism='Static marginal closure; no household transitions or causal response.'),
        units=dict(household_counts='expected households', resident_masses='expected persons',
                   group_quarters='expected persons, not households', occupancy='persons per household'),
        diagnostics=dict(
            population_balance_residual=balance,
            households_times_mean_occupancy_residual=count_mass_residual,
            resident_target_residuals={kind: populations[kind] - applied['household_population_by_type'][kind]
                                      for kind in HOUSEHOLD_TYPES},
            household_target_residuals={kind: totals[kind] - applied['household_totals_by_type'][kind]
                                       for kind in HOUSEHOLD_TYPES},
            fit=deepcopy(fit['diagnostics']),
        ),
        parameter_registry=deepcopy(fit['parameter_registry']), limitations=list(_LIMITATIONS),
    )
