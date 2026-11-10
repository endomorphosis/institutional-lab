"""Declare a complete monthly forecast panel, then score every declared endpoint."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

from institutional_lab.empirical_exit_game import _hash, _jsonable
from .forecast_packet import _month, _next, _read, _unique_object, score, write_report
from .online_blend_brier import COMPONENTS, METHODS, WEIGHTINGS
from .online_blend_log_score import difference, weighted_score

SCHEMA = 'institutional-lab/forecast-panel-plan/v1'
MAX_ENDPOINTS = 120
LIMITATIONS = [
    'A complete declared calendar prevents silent omissions within that plan, not retrospective selection of the plan or replacement of separately retained hashes.',
    'Neither a plan nor content hashes authenticate issue time, source vintages, availability, preregistration or unseen outcomes. Inspected historical data remain development evidence.',
    'Equal-month and pooled realized-core summaries are different estimands. Realized core weights use outcomes, not independent sample sizes or precision weights.',
    'Endpoints share histories and may be dependent. No uncertainty interval, individual calibration, causal effect or whole-society validation is established.',
    'Brier and stock errors are exact rationals. Log scores use floating arithmetic, retain infinity and roundoff, and are never averaged over only finite endpoints.',
]


def plan(first_origin, last_origin):
    """Declare inclusive consecutive origins without opening forecast/outcome data."""
    start, end = _month(first_origin), _month(last_origin)
    if start < _month('2022-12') or not 0 <= end - start < MAX_ENDPOINTS:
        raise ValueError('one to 120 consecutive origins from 2022-12 onward required')
    origins = [f'{number // 12:04}-{number % 12 + 1:02}' for number in range(start, end + 1)]
    result = dict(schema=SCHEMA, first_origin=first_origin, last_origin=last_origin,
        endpoints=[dict(origin_month=origin, target_month=_next(origin)) for origin in origins],
        endpoint_count=len(origins), methods=list(METHODS), weightings=list(WEIGHTINGS),
        summaries=['equal_month', 'pooled_realized_core', 'equal_month_stock_share_tv'],
        implementation_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        evaluation_role='unvalidated_complete_forecast_panel',
        held_out_validation_established=False, whole_society_validated=False,
        external_source_authentication=False, limitations=list(LIMITATIONS))
    result['content_sha256'] = _hash(result)
    return result


def _json(data):
    return json.loads(data, object_pairs_hook=_unique_object)


def _digest(value):
    if not isinstance(value, str) or re.fullmatch(r'[0-9a-f]{64}', value) is None:
        raise ValueError('lowercase SHA-256 digest required')
    return value


def _load_plan(path, expected_sha256):
    data = _read(path)
    if hashlib.sha256(data).hexdigest() != _digest(expected_sha256):
        raise ValueError('plan file SHA-256 does not match the retained digest')
    declared = _json(data)
    if not isinstance(declared, dict) or declared.get('schema') != SCHEMA:
        raise ValueError('supported forecast panel plan required')
    rebuilt = plan(declared.get('first_origin'), declared.get('last_origin'))
    if _hash(declared) != _hash(rebuilt):
        raise ValueError('plan rules, types, calendar or implementation do not reconcile')
    return declared


def _inventory(path, declared):
    data = _read(path)
    records = _json(data)
    if not isinstance(records, list) or len(records) != declared['endpoint_count']:
        raise ValueError('inventory must cover every declared origin exactly once')
    indexed = {}
    keys = {'origin_month', 'forecast', 'forecast_sha256', 'outcome'}
    for row in records:
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError('exact origin_month, forecast, forecast_sha256, outcome fields required')
        origin = row['origin_month']
        _month(origin)
        if origin in indexed:
            raise ValueError('duplicate forecast origin')
        _digest(row['forecast_sha256'])
        paths = {}
        for key in ('forecast', 'outcome'):
            value = row[key]
            if not isinstance(value, str) or not value or '\x00' in value:
                raise ValueError('nonempty forecast and outcome file paths required')
            paths[key] = (Path(path).resolve().parent / value).resolve()
        indexed[origin] = dict(row, **paths)
    if set(indexed) != {row['origin_month'] for row in declared['endpoints']}:
        raise ValueError('inventory must cover every declared origin exactly once')
    return indexed, hashlib.sha256(data).hexdigest()


def _summary(records):
    n = len(records)
    masses = [F(row['realized_core_mass_thousands']) for row in records]
    total = sum(masses)
    summaries = {}
    for method in METHODS:
        models = [row['models'][method] for row in records]
        equal = {weighting: dict(
            brier={key: sum(F(model['brier'][weighting][key]) for model in models) / n for key in COMPONENTS},
            log_score=weighted_score([model['log_score'][weighting] for model in models], [F(1, n)] * n))
            for weighting in WEIGHTINGS}
        core = WEIGHTINGS[2]
        pooled = dict(
            brier={key: sum(mass * F(model['brier'][core][key]) for mass, model in zip(masses, models)) / total for key in COMPONENTS},
            log_score=weighted_score([model['log_score'][core] for model in models], [mass / total for mass in masses]))
        summaries[method] = dict(equal_month=equal, pooled_realized_core=pooled,
            equal_month_stock_share_tv=sum(F(model['stock_share_total_variation']) for model in models) / n)
    comparisons = {}
    blend = summaries['online_blend']
    for method in METHODS[:-1]:
        baseline = summaries[method]
        def delta(a, b):
            return dict(excess_brier_difference=a['brier']['excess_brier'] - b['brier']['excess_brier'],
                excess_log_loss_difference=difference(a['log_score']['excess_log_loss'], b['log_score']['excess_log_loss']))
        comparisons[method] = dict(
            equal_month={w: delta(blend['equal_month'][w], baseline['equal_month'][w]) for w in WEIGHTINGS},
            pooled_realized_core=delta(blend['pooled_realized_core'], baseline['pooled_realized_core']),
            equal_month_stock_share_tv_difference=blend['equal_month_stock_share_tv'] - baseline['equal_month_stock_share_tv'])
    return dict(models=summaries, online_blend_minus_baselines=comparisons,
        realized_core_mass_thousands=total)


def evaluate(plan_path, inventory_path, expected_plan_sha256):
    """Recompute every score; missing or invalid endpoints fail without a summary."""
    declared = _load_plan(plan_path, expected_plan_sha256)
    indexed, inventory_digest = _inventory(inventory_path, declared)
    records = []
    for endpoint in declared['endpoints']:
        inputs = indexed[endpoint['origin_month']]
        result = score(inputs['forecast'], inputs['outcome'], inputs['forecast_sha256'])
        if any(result[key] != endpoint[key] for key in ('origin_month', 'target_month')):
            raise ValueError('forecast endpoint does not match its declared panel slot')
        records.append(result)
    return _jsonable(dict(schema='institutional-lab/forecast-panel-score/v1',
        plan_file_sha256=expected_plan_sha256, plan_content_sha256=declared['content_sha256'],
        inventory_file_sha256=inventory_digest, plan=declared,
        endpoint_count=len(records), complete=True, endpoints=records,
        summary=_summary(records), difference_direction='online_blend minus baseline; lower is better',
        log_units='nats', held_out_validation_established=False, whole_society_validated=False,
        external_source_authentication=False, limitations=list(LIMITATIONS)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    first = sub.add_parser('plan')
    first.add_argument('--first-origin', required=True)
    first.add_argument('--last-origin', required=True)
    second = sub.add_parser('score')
    second.add_argument('--plan', required=True, type=Path)
    second.add_argument('--plan-sha256', required=True)
    second.add_argument('--inventory', required=True, type=Path)
    for command in (first, second):
        command.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'plan':
            result, inputs = plan(args.first_origin, args.last_origin), []
        else:
            result = evaluate(args.plan, args.inventory, args.plan_sha256)
            # Protect both explicitly supplied and inventory-referenced input trees.
            indexed, digest = _inventory(args.inventory, result['plan'])
            if digest != result['inventory_file_sha256']:
                raise ValueError('inventory changed during evaluation')
            inputs = [args.plan, args.inventory, *(row[k] for row in indexed.values() for k in ('forecast', 'outcome'))]
        print(write_report(args.output, result, inputs))
    except (ValueError, OSError, UnicodeError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
