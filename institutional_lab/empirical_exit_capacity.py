"""Partial identification of SHED emergency-savings capacity, NOT migration.

Exact rational bounds handle published rounding jointly with unknown within-bin
capacity. No ACS households, food accounts, or causal institutional dynamics are
joined. The closed rounding envelope is a conservative explicit assumption, not
survey sampling uncertainty or a confidence interval.
"""
import argparse
from copy import deepcopy
from fractions import Fraction
import json
import math
import os
import tempfile
from pathlib import Path

SCHEMA = 'institutional-lab/empirical-exit-capacity/v1'
REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = REPO_ROOT / 'empirical' / 'v23'
EDGES = (0, 100, 500, 1000, 2000, None)


def _rational(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        raise ValueError(name + ' must be a finite nonnegative number, not bool or text')
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(name + ' must be finite')
    result = Fraction(str(value)) if isinstance(value, float) else Fraction(value)
    try:
        representable = math.isfinite(float(result))
    except OverflowError:
        representable = False
    if not representable:
        raise ValueError(name + ' exceeds finite output range')
    if result < 0:
        raise ValueError(name + ' must be nonnegative')
    return result


def validate_capacity_profile(profile):
    if not isinstance(profile, dict) or profile.get('schema') != SCHEMA:
        raise ValueError('unsupported capacity profile schema')
    if type(profile.get('year')) is not int or profile['year'] != 2024:
        raise ValueError('source year must be 2024')
    if profile.get('rounding_half_width_percentage_points') != '1/2':
        raise ValueError('explicit half-percentage-point rounding envelope required')
    rows = profile.get('bins')
    if not isinstance(rows, list) or len(rows) != 5:
        raise ValueError('five complete savings-capacity bins required')
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError('capacity bin must be an object')
        for field, expected in (('lower_usd', EDGES[i]), ('upper_exclusive_usd', EDGES[i+1])):
            value = row.get(field)
            if field not in row or (expected is None and value is not None) or (expected is not None and (type(value) is not int or value != expected)):
                raise ValueError('invalid capacity bin boundary')
        pct = row.get('published_percent')
        if type(pct) is not int or not 0 <= pct <= 100:
            raise ValueError('published_percent must be integer 0..100')
    lower, upper = _envelopes(rows)
    if sum(lower) > 1 or sum(upper) < 1:
        raise ValueError('rounding envelopes incompatible with total probability one')
    for name in ('universe', 'estimand', 'units', 'source_url', 'provenance_kind', 'source_excerpt_sha256'):
        if not isinstance(profile.get(name), str) or not profile[name].strip():
            raise ValueError('missing source metadata: ' + name)
    return deepcopy(profile)


def _envelopes(rows):
    return ([max(Fraction(0), Fraction(2*r['published_percent']-1, 200)) for r in rows],
            [min(Fraction(1), Fraction(2*r['published_percent']+1, 200)) for r in rows])


def load_capacity_profile(path=None):
    """Schema-only loader for explicit custom scenarios; CLI verifies provenance first."""
    path = DEFAULT_ROOT/'capacity_profile.json' if path is None else Path(path)
    try:
        profile = json.loads(path.read_text())
    except (ValueError, OSError) as exc:
        raise ValueError('cannot read capacity profile JSON') from exc
    return validate_capacity_profile(profile)


def capacity_bounds(profile, cost_usd):
    """Sharp infimum/supremum over grouped support and rounding envelope.

    Event is capacity >= cost. At an upper-exclusive boundary, that bin cannot
    pass. The open top bin has no invented cap: above $2000 all its mass can
    either fail or pass. Capacity zero meets zero cost, including in first bin.
    """
    source = validate_capacity_profile(profile)
    cost = _rational(cost_usd, 'cost_usd')
    rows = source['bins']
    definite = [i for i, r in enumerate(rows) if cost <= r['lower_usd']]
    possible = [i for i, r in enumerate(rows) if r['upper_exclusive_usd'] is None or cost < r['upper_exclusive_usd']]
    lo, hi = _envelopes(rows)
    lower = max(sum((lo[i] for i in definite), Fraction()), 1-sum((hi[i] for i in range(5) if i not in definite), Fraction()))
    upper = min(sum((hi[i] for i in possible), Fraction()), 1-sum((lo[i] for i in range(5) if i not in possible), Fraction()))
    return dict(schema='institutional-lab/exit-capacity-bound/v1',
                cost_usd=float(cost), cost_usd_fraction=str(cost),
                lower_share=float(lower), upper_share=float(upper),
                lower_share_fraction=str(lower), upper_share_fraction=str(upper),
                definite_bin_indices=definite, possible_bin_indices=possible,
                published_percentage_sum=sum(r['published_percent'] for r in rows),
                rounding_and_grouping_only=True, survey_confidence_interval=False,
                observed_migration_probability=False, relocation_transfer_assumed=False,
                universe=source['universe'], estimand=source['estimand'])


def relocation_scenario_bounds(profile, cost_usd, *, assume_emergency_capacity_transfers=False):
    """Explicit optional necessary savings-only constraint, NOT actual exit rate.

    Destination admission, capacity, willingness, information and legal ability
    are unmeasured. Hence actual scenario exits have lower bound zero. Borrowing,
    subsidies, asset sales, and transfers are excluded by scenario, not data.
    """
    if assume_emergency_capacity_transfers is not True:
        raise ValueError('explicit emergency-to-relocation transfer assumption required')
    capacity = capacity_bounds(profile, cost_usd)
    return dict(schema='institutional-lab/relocation-capacity-scenario/v1',
                capacity=capacity, actual_exit_share_lower=0.0,
                actual_exit_share_upper=capacity['upper_share'],
                relocation_transfer_assumed=True, causal_effect_identified=False,
                assumptions=['Emergency savings capacity transfers to relocation funding',
                             'Savings-only funding: no borrowing, subsidy, sale or transfer',
                             'Cost supplied exogenously in 2024 nominal dollars'],
                unidentified=['Admission and jointly allocated destination slots',
                              'Willingness and outside-option gains', 'Legal and practical exit barriers',
                              'Incremental exits versus baseline and owner lost net present value'])


def aggregate_consistency_diagnostic(profile):
    """Same-source rounded aggregate comparison; never changes category bounds."""
    source = validate_capacity_profile(profile)
    comparison = source.get('same_page_aggregate_comparison')
    if not isinstance(comparison, dict) or comparison.get('threshold_usd') != 500 or comparison.get('published_percent') != 69:
        raise ValueError('expected retained same-page 500-dollar/69-percent comparison')
    bounds = capacity_bounds(source, 500)
    lo, hi = F69_LO, F69_HI
    overlap_lo = max(Fraction(bounds['lower_share_fraction']), lo)
    overlap_hi = min(Fraction(bounds['upper_share_fraction']), hi)
    return dict(published_percent=69, threshold_usd=500,
                published_category_tail_sum_percent=sum(r['published_percent'] for r in source['bins'][2:]),
                category_sum_minus_published_aggregate_percentage_points=sum(r['published_percent'] for r in source['bins'][2:])-69,
                aggregate_rounding_interval_fraction=[str(lo),str(hi)],
                table_only_bounds_fraction=[bounds['lower_share_fraction'],bounds['upper_share_fraction']],
                compatible_under_rounding=overlap_lo<=overlap_hi,
                used_to_fit_or_tighten_bounds=False, independent_validation=False)


F69_LO, F69_HI = Fraction(137,200), Fraction(139,200)


def safe_output_path(path, data_root=DEFAULT_ROOT):
    """Resolved runs/JSON or retained report only; new external JSON is allowed."""
    output = Path(path).resolve()
    if output.suffix.lower() != '.json' or output.is_dir():
        raise ValueError('output must be a JSON file')
    if output.is_relative_to(Path(data_root).resolve()) or output.is_relative_to(DEFAULT_ROOT.resolve()):
        raise ValueError('output must be outside source data directory')
    runs = (REPO_ROOT/'runs').absolute()
    retained = (REPO_ROOT/'validation/empirical_exit_capacity/threshold_assay.json').absolute()
    if output.is_relative_to(REPO_ROOT):
        if output != retained and runs not in output.parents:
            raise ValueError('output must be in runs/ or the explicitly retained threshold_assay.json')
    elif output.exists():
        raise ValueError('outside repository output must be a new JSON file')
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, default=DEFAULT_ROOT)
    parser.add_argument('--output', type=Path, default=REPO_ROOT/'runs/exit-capacity.json')
    args = parser.parse_args(argv)
    destination = safe_output_path(args.output, args.data_root)
    # Trusted source-tree verifier, never executable code from --data-root.
    from empirical.v23.ingest import verify
    verify(args.data_root)
    profile = load_capacity_profile(args.data_root/'capacity_profile.json')
    protocol = json.loads((args.data_root/'scenario_protocol.json').read_text())
    output = dict(schema='institutional-lab/exit-capacity-assay/v1', protocol=protocol,
                  results=[capacity_bounds(profile, c) for c in protocol['thresholds_usd_2024']],
                  aggregate_comparison=aggregate_consistency_diagnostic(profile),
                  causal_whole_society_validated=False)
    encoded = json.dumps(output, indent=2, sort_keys=True, allow_nan=False)+'\n'
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=destination.parent, suffix='.tmp', delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(encoded)
    try:
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)
    return output


if __name__ == '__main__':
    main()
