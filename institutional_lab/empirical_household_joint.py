"""ACS PUMS housing-weighted NP/type/income joint expected-household masses.

Unlike the separate algebraic person-control closure, this component preserves
reported NP and actual housing weights. NP*WGTP roster slots are NOT the ACS
person-weighted household resident total. It creates no individual identities,
relationships, causal income model, or household formation/dissolution events.
"""

from copy import deepcopy
import json
import math
from pathlib import Path

from .empirical_households import HOUSEHOLD_TYPES, _number, _sum, _tolerance


JOINT_SCHEMA = 'institutional-lab/household-joint-profile/v1'
SUMMARY_SCHEMA = 'institutional-lab/household-joint-expected-masses/v1'
INCOME_EDGES_2024 = (None, 10000, 15000, 20000, 25000, 30000, 35000, 40000,
                     45000, 50000, 60000, 75000, 100000, 125000, 150000, 200000, None)
_WARNINGS = (
    'Housing-weighted reported NP roster slots are a different estimand from '
    'person-weighted household residents; no equality is forced.',
    'PUMS is a public-use subsample with disclosure protection and weight '
    'perturbation; summary-table discrepancies are retained, not erased.',
    'NP is reported on support 1..20 for occupied housing units. No exact size '
    'above the public-use support is inferred.',
    'Income is HINCP*ADJINC/1000000 in 2024 dollars and is grouped into 16 '
    'B19001-style bins. Negative income stays in the first bin; no bin '
    'midpoints, mean income, wealth, resources, or purchasing power are inferred.',
    'Optional household-count scaling freezes the entire measured joint '
    'composition. It is not household formation/dissolution or causal income dynamics.',
    'No individual person linkage, within-household age/relationship/genomic '
    'joint distribution, or institutional causal response is calibrated.',
    'No confidence interval is calculated; sample record counts are not '
    'independent weighted population replicates.',
)


def _integer(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(name + ' must be a nonnegative integer, not a boolean')
    _number(value, name)
    return value


def _same(actual, expected, name):
    if abs(actual - expected) > _tolerance(actual, expected):
        raise ValueError('inconsistent ' + name)


def _cells(rows):
    if not isinstance(rows, list) or len(rows) != 640:
        raise ValueError('complete 640-cell type x reported NP 1..20 x income 1..16 joint required')
    result, seen = [], set()
    required = ('household_type', 'size', 'income_bin', 'income_lower_2024',
                'income_upper_exclusive_2024', 'sample_households', 'households_wgtp',
                'resident_slots_np_x_wgtp', 'b19001_cell')
    for row in rows:
        if not isinstance(row, dict) or any(key not in row for key in required):
            raise ValueError('incomplete household joint cell')
        kind, size, income = row['household_type'], row['size'], row['income_bin']
        if kind not in HOUSEHOLD_TYPES or type(size) is not int or not 1 <= size <= 20:
            raise ValueError('invalid household type or reported NP')
        if type(income) is not int or not 1 <= income <= 16:
            raise ValueError('income_bin must be an integer in 1..16')
        key = kind, size, income
        if key in seen:
            raise ValueError('duplicate household joint cell')
        seen.add(key)
        lower, upper = INCOME_EDGES_2024[income - 1:income + 1]
        for value, expected in ((row['income_lower_2024'], lower),
                                (row['income_upper_exclusive_2024'], upper)):
            if value is None:
                if expected is not None:
                    raise ValueError('incorrect income bin bounds')
            elif type(value) is not int or value != expected:
                raise ValueError('incorrect income bin bounds')
        if row['b19001_cell'] != 'B19001_' + str(income + 1).zfill(3):
            raise ValueError('income source-cell mapping does not match bin')
        samples = _integer(row['sample_households'], 'sample_households')
        households = _integer(row['households_wgtp'], 'households_wgtp')
        slots = _integer(row['resident_slots_np_x_wgtp'], 'resident_slots_np_x_wgtp')
        if slots != size * households:
            raise ValueError('reported NP x household weight must equal roster slots in every joint cell')
        if (samples == 0) != (households == 0) or samples > households:
            raise ValueError('positive integer occupied-housing weights must agree with sample counts')
        if kind == 'family' and size == 1 and (samples or households or slots):
            raise ValueError('one-person family household cells must be structural zero')
        result.append({key: deepcopy(row[key]) for key in required})
    result.sort(key=lambda row: (HOUSEHOLD_TYPES.index(row['household_type']), row['size'], row['income_bin']))
    for name in ('households_wgtp', 'resident_slots_np_x_wgtp', 'sample_households'):
        _sum((row[name] for row in result), name)
    return result


def _check_source_marginals(source, rows):
    """Verify redundant source summaries when present, never fit them away."""
    by_size = source.get('by_size_and_type')
    if by_size is not None:
        if not isinstance(by_size, list) or len(by_size) != 40:
            raise ValueError('complete 40-row type/size source marginal required')
        seen = set()
        for row in by_size:
            if not isinstance(row, dict):
                raise ValueError('invalid source type/size marginal')
            key = row.get('household_type'), row.get('size')
            if (not isinstance(key[0], str) or key[0] not in HOUSEHOLD_TYPES
                    or type(key[1]) is not int or not 1 <= key[1] <= 20 or key in seen):
                raise ValueError('duplicate or invalid source type/size marginal')
            seen.add(key)
            selected = [cell for cell in rows if (cell['household_type'], cell['size']) == key]
            for field in ('households_wgtp', 'resident_slots_np_x_wgtp', 'sample_households'):
                actual = _integer(row.get(field), 'source ' + field)
                if actual != sum(cell[field] for cell in selected):
                    raise ValueError('joint does not match source type/size marginal: ' + field)
    binned = source.get('by_type_sizebin_income')
    if binned is not None:
        if not isinstance(binned, list) or len(binned) != 224:
            raise ValueError('complete 224-cell type/size-bin/income source marginal required')
        seen = set()
        for row in binned:
            if not isinstance(row, dict):
                raise ValueError('invalid source binned joint')
            kind, size_bin, income = row.get('household_type'), row.get('size_bin'), row.get('income_bin')
            if (not isinstance(kind, str) or kind not in HOUSEHOLD_TYPES
                    or not isinstance(size_bin, str) or size_bin not in ('1', '2', '3', '4', '5', '6', '7+')
                    or type(income) is not int or not 1 <= income <= 16):
                raise ValueError('invalid source binned joint coordinates')
            key = kind, size_bin, income
            if key in seen:
                raise ValueError('duplicate source binned joint cell')
            seen.add(key)
            selected = [cell for cell in rows if cell['household_type'] == kind
                        and cell['income_bin'] == income
                        and (('7+' if cell['size'] >= 7 else str(cell['size'])) == size_bin)]
            for field in ('households_wgtp', 'resident_slots_np_x_wgtp', 'sample_households'):
                if _integer(row.get(field), 'source binned ' + field) != sum(cell[field] for cell in selected):
                    raise ValueError('joint does not match source binned joint: ' + field)
    summary = source.get('summary')
    if summary is not None:
        if not isinstance(summary, dict) or any(kind not in summary for kind in (*HOUSEHOLD_TYPES, 'all')):
            raise ValueError('complete source household joint summary required')
        for kind in (*HOUSEHOLD_TYPES, 'all'):
            if not isinstance(summary[kind], dict) or not isinstance(summary[kind].get('all_sizes'), dict):
                raise ValueError('source all_sizes summary required')
            selected = [row for row in rows if kind == 'all' or row['household_type'] == kind]
            for field in ('households_wgtp', 'resident_slots_np_x_wgtp', 'sample_households'):
                actual = _integer(summary[kind]['all_sizes'].get(field), 'source summary ' + field)
                if actual != sum(row[field] for row in selected):
                    raise ValueError('joint does not match source all_sizes summary: ' + field)
            if 'seven_plus' in summary[kind]:
                tail = summary[kind]['seven_plus']
                if not isinstance(tail, dict):
                    raise ValueError('invalid source seven-plus summary')
                tail_rows = [row for row in selected if row['size'] >= 7]
                for field in ('households_wgtp', 'resident_slots_np_x_wgtp', 'sample_households'):
                    if _integer(tail.get(field), 'source tail ' + field) != sum(row[field] for row in tail_rows):
                        raise ValueError('joint does not match source seven-plus summary: ' + field)
                if tail['households_wgtp']:
                    _same(_number(tail.get('mean_np_wgtp'), 'source tail mean NP'),
                          tail['resident_slots_np_x_wgtp'] / tail['households_wgtp'], 'source tail mean NP')
                elif tail.get('mean_np_wgtp') is not None:
                    raise ValueError('empty seven-plus mean must be undefined, not seven')


def validate_household_joint(source):
    """Validate source aggregate cells and return a detached portable profile.

    Accepts the retained PUMS source artifact (``by_type_size_income``) or a
    previously returned profile (``cells``). Arithmetic/source assertions are
    checked, not agency authenticity or the unretained microdata extraction.
    """
    if not isinstance(source, dict):
        raise ValueError('household joint source must be an object')
    normalized = source.get('schema') == JOINT_SCHEMA
    if 'schema' in source and not normalized:
        raise ValueError('unsupported household joint profile schema')
    rows = _cells(source.get('cells') if normalized else source.get('by_type_size_income'))
    geography = source.get('geography')
    if not isinstance(geography, str) or not geography.strip():
        raise ValueError('household joint source geography required')
    if normalized:
        if type(source.get('year')) is not int or source['year'] != 2024:
            raise ValueError('household joint profile requires source year 2024')
        provenance = source.get('provenance')
        if not isinstance(provenance, dict):
            raise ValueError('household joint provenance required')
    else:
        if source.get('dataset') != '2024 ACS 1-year Public Use Microdata Sample housing file':
            raise ValueError('expected 2024 ACS 1-year PUMS housing source')
        if type(source.get('schema_version')) is not int or source['schema_version'] != 1:
            raise ValueError('unsupported PUMS household source schema_version')
        _check_source_marginals(source, rows)
        provenance = {key: deepcopy(source[key]) for key in (
            'dataset', 'source_url', 'source_sha256', 'source_bytes', 'retrieved_at_utc',
            'source_last_modified_http', 'zip_members', 'transform', 'validation',
            'limitations', 'summary_source_sha256') if key in source}
    try:
        provenance = json.loads(json.dumps(provenance, allow_nan=False))
    except (TypeError, ValueError) as exc:
        raise ValueError('joint provenance must be finite JSON-compatible data') from exc
    return dict(schema=JOINT_SCHEMA, year=2024, geography=geography, cells=rows,
                provenance=provenance,
                source_authentication='Not established by runtime arithmetic validation; verify retained source manifest separately')


def load_household_joint(path):
    """Load a retained source artifact or profile without network access."""
    try:
        source = json.loads(Path(path).read_text())
    except (OSError, ValueError) as exc:
        raise ValueError('cannot read household joint JSON') from exc
    return validate_household_joint(source)


def _aggregate(rows):
    households = _sum((row['households_wgtp'] for row in rows), 'household mass')
    slots = _sum((row['resident_slots_np_x_wgtp'] for row in rows), 'roster slot mass')
    return dict(households_wgtp=households, resident_slots_np_x_wgtp=slots,
                mean_reported_np=slots / households if households else None)


def summarize_household_joint(profile, *, scale_by_households=None, resident_person_control=None):
    """Summarize or scale joint household masses without altering reported NP.

    ``scale_by_households`` is an optional target expected number of households,
    not a population target. ``resident_person_control`` is comparison-only; it
    never changes cells, occupancies, income, or the household scale factor.
    """
    source = validate_household_joint(profile)
    rows = source['cells']
    source_totals = _aggregate(rows)
    source_households = source_totals['households_wgtp']
    target = source_households if scale_by_households is None else _number(scale_by_households, 'scale_by_households')
    if source_households == 0:
        if target != 0:
            raise ValueError('cannot scale an empty household joint to positive households')
        scale = 1.
    else:
        scale = target / source_households
    if not math.isfinite(scale):
        raise ValueError('household scaling factor must be finite')
    control = None if resident_person_control is None else _number(resident_person_control, 'resident_person_control')
    applied = []
    for row in rows:
        count = _number(row['households_wgtp'] * scale, 'expected household joint count')
        slots = _number(count * row['size'], 'expected reported NP roster slots')
        applied.append(dict(household_type=row['household_type'], size=row['size'],
                            income_bin=row['income_bin'], b19001_cell=row['b19001_cell'],
                            income_lower_2024=row['income_lower_2024'],
                            income_upper_exclusive_2024=row['income_upper_exclusive_2024'],
                            households_wgtp=count, resident_slots_np_x_wgtp=slots,
                            source_sample_households=row['sample_households']))
    totals = _aggregate(applied)
    _same(totals['households_wgtp'], target, 'scaled total household count')
    by_type, by_type_size, by_income, tail = {}, [], [], {}
    for kind in HOUSEHOLD_TYPES:
        selected = [row for row in applied if row['household_type'] == kind]
        by_type[kind] = _aggregate(selected)
        tail[kind] = _aggregate([row for row in selected if row['size'] >= 7])
        tail[kind]['source_sample_households'] = sum(row['sample_households'] for row in rows
                                                     if row['household_type'] == kind and row['size'] >= 7)
        for size in range(1, 21):
            by_type_size.append(dict(household_type=kind, size=size,
                                     **_aggregate([row for row in selected if row['size'] == size])))
    for income in range(1, 17):
        by_income.append(dict(income_bin=income, income_lower_2024=INCOME_EDGES_2024[income - 1],
                              income_upper_exclusive_2024=INCOME_EDGES_2024[income],
                              **_aggregate([row for row in applied if row['income_bin'] == income])))
    return dict(
        schema=SUMMARY_SCHEMA, year=source['year'], geography=source['geography'],
        joint_distribution_basis='PUMS housing-weighted reported NP x household type x adjusted-income bin',
        individual_households_generated=False, person_weighted_joint_identified=False,
        causal_household_dynamics_identified=False,
        source_totals=source_totals, applied_totals=totals,
        joint_cells=applied, by_type=by_type, by_type_size=by_type_size,
        by_income=by_income, seven_plus=tail,
        scaling=dict(requested=scale_by_households is not None, factor=scale,
                     source_households=source_households, target_households=target,
                     policy='Common household-count ratio only; measured joint proportions frozen.'),
        comparison=dict(
            resident_person_control=control,
            source_roster_slots_minus_resident_person_control=None if control is None else
            source_totals['resident_slots_np_x_wgtp'] - control,
            applied_roster_slots_minus_resident_person_control=None if control is None else
            totals['resident_slots_np_x_wgtp'] - control,
            weighting_estimands_equal=False,
            interpretation='Cross-weight estimand discrepancy, not a person-population accounting error; no equality forced.'),
        diagnostics=dict(
            household_count_target_residual=totals['households_wgtp'] - target,
            slots_minus_households_times_mean_np=totals['resident_slots_np_x_wgtp'] -
            (totals['households_wgtp'] * totals['mean_reported_np'] if totals['mean_reported_np'] is not None else 0),
            joint_cells=len(applied), source_sample_households=sum(row['sample_households'] for row in rows),
            source_authentication=source['source_authentication']),
        units=dict(households='expected housing-unit-weighted households',
                   roster_slots='expected NP x WGTP housing-weighted roster slots, not person-weighted residents',
                   income='2024 inflation-adjusted dollars, grouped bins', sample_counts='unscaled public-use sample records'),
        parameter_registry={
            'anchored': ['joint type/reported-NP/adjusted-income aggregate household weights',
                         'reported-NP conditional tail shape'],
            'assumed': ['static common household-count ratio if requested'],
            'unidentified': ['person-weighted joint microstructure', 'income within grouped bins',
                             'household event dynamics', 'genomic and institutional causal effects'],
        },
        provenance=deepcopy(source['provenance']), limitations=list(_WARNINGS),
    )
