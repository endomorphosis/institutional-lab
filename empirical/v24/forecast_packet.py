"""Freeze an origin-only one-month forecast, then score an explicit later outcome."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import re

from empirical.v22.evaluate import CORE, FIELDS, ROOT, STATES
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.cohort_share_forecast import _distribution
from .online_transition_blend import blend_weight
from .online_blend_brier import COMPONENTS, METHODS, WEIGHTINGS
from .online_blend_log_score import log_decomposition, weighted_score
from .transition_brier_diagnostic import brier_decomposition

SCHEMA = 'institutional-lab/origin-only-forecast/v1'
MAX_BYTES = 8 * 1024 * 1024
LIMITATIONS = [
    'Origin-only computation is not evidence of prospective validity. Existing revised snapshots through 2024 were inspected during development.',
    'Hashes detect content changes against a separately retained digest; they do not authenticate sources, prove publication time, or establish availability at the origin.',
    'One-month conditional E/U/N transition probabilities and normalized closed-stock shares are distinct targets. No external scope mechanism, individual calibration, causal effect or whole-society validity is established.',
    'Realized core weights are outcome-dependent scoring weights, not forecast inputs or precision weights. No smoothing or objective retuning is performed.',
]


def _read(path):
    with Path(path).open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('input exceeds 8 MiB limit')
    return data


def _month(value):
    if not isinstance(value, str) or re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])', value) is None:
        raise ValueError('YYYY-MM month required')
    year, month = map(int, value.split('-'))
    if not 2021 <= year <= 2100:
        raise ValueError('month outside supported 2021-2100 window')
    return year * 12 + month - 1


def _next(value):
    number = _month(value) + 1
    result = f'{number // 12:04}-{number % 12 + 1:02}'
    _month(result)
    return result


def _rows(data):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8'), newline=''))
    if reader.fieldnames != list(FIELDS):
        raise ValueError('exact ordered v22 monthly CSV schema required')
    rows = []
    for raw in reader:
        if None in raw or any(raw[k] is None for k in FIELDS):
            raise ValueError('malformed CSV row')
        row = {'month': raw['month']}
        _month(row['month'])
        for key in FIELDS[1:]:
            pattern = r'[0-9]{1,10}(?:\.[0-9]{1,6})?' if key in STATES + CORE else r'-?[0-9]{1,10}(?:\.[0-9]{1,6})?'
            if re.fullmatch(pattern, raw[key]) is None:
                raise ValueError('bounded plain decimal values required; stocks/core must be nonnegative')
            row[key] = F(raw[key])
        if sum(row[s] for s in STATES) <= 0:
            raise ValueError('positive stock total required')
        _fit([row])
        if rows and row['month'] != _next(rows[-1]['month']):
            raise ValueError('unique contiguous chronological months required')
        rows.append(row)
    if not rows or len(rows) > 949:
        raise ValueError('nonempty bounded monthly observations required')
    return rows


def _fit(rows):
    masses = [[sum((row[s + t] for row in rows), F(0)) for t in STATES] for s in STATES]
    if any(sum(row) <= 0 for row in masses):
        raise ValueError('positive origin core exposure required')
    return [[v / sum(row) for v in row] for row in masses]


def _shares(row):
    return [row[s] / sum(row[t] for t in STATES) for s in STATES]


def _forecast(rows, origin):
    _month(origin)
    if rows[0]['month'] != '2021-12' or len(rows) < 13 or rows[-1]['month'] != origin:
        raise ValueError('history must run contiguously from 2021-12 through the explicit origin, with at least 13 rows and no later observations')
    target = _next(origin)
    contributions, pairs = [], []
    # Same development start and six completed pairs as online_transition_blend.
    for index in range(max(12, len(rows) - 7), len(rows) - 1):
        pooled, lagged, actual = _fit(rows[1:index + 1]), _fit([rows[index]]), _fit([rows[index + 1]])
        contributions.append((sum((lagged[i][j] - pooled[i][j]) * (actual[i][j] - pooled[i][j]) for i in range(3) for j in range(3)) / 3,
                              sum((lagged[i][j] - pooled[i][j]) ** 2 for i in range(3) for j in range(3)) / 3))
        pairs.append(dict(origin_month=rows[index]['month'], target_month=rows[index + 1]['month']))
    numerator = sum((c[0] for c in contributions), F(0))
    denominator = sum((c[1] for c in contributions), F(0))
    alpha = blend_weight(numerator, denominator)
    pooled, lagged = _fit(rows[1:]), _fit([rows[-1]])
    matrices = dict(expanding_pooled=pooled, lagged=lagged, persistence=[[int(i == j) for j in range(3)] for i in range(3)])
    matrices['online_blend'] = [[p + alpha * (l - p) for p, l in zip(pr, lr)] for pr, lr in zip(pooled, lagged)]
    # Freeze only forecasts that the unchanged scoring helpers can accept.
    # Long, high-precision histories can exceed their rational bit budget.
    for matrix in matrices.values():
        for row in matrix:
            _distribution(row)
    initial = _shares(rows[-1])
    return _jsonable(dict(origin_month=origin, target_month=target, initial_shares=initial, matrices=matrices,
        one_month_shares={name: [sum(initial[i] * matrix[i][j] for i in range(3)) for j in range(3)] for name, matrix in matrices.items()},
        training_pairs=pairs, training_pair_count=len(pairs), lagged_weight=alpha,
        training_numerator=numerator, training_denominator=denominator))


def _packet(data, origin):
    forecast = _forecast(_rows(data), origin)
    root = ROOT.parent.parent
    code_paths = ('empirical/v24/forecast_packet.py', 'empirical/v24/online_transition_blend.py',
                  'empirical/v24/online_blend_brier.py', 'empirical/v24/online_blend_log_score.py',
                  'empirical/v24/transition_brier_diagnostic.py', 'empirical/v24/rolling_share_forecast.py',
                  'empirical/v22/evaluate.py', 'institutional_lab/empirical_labor.py',
                  'institutional_lab/empirical_exit_game.py', 'institutional_lab/cohort_share_forecast.py',
                  'institutional_lab/shared_exit_game.py')
    packet = dict(schema=SCHEMA, forecast=forecast,
        implementation_sha256={name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in code_paths},
        history_csv=data.decode('utf-8'), history_sha256=hashlib.sha256(data).hexdigest(),
        algorithm='pooled-lagged-six-completed-pair-equal-row-brier-grid-0.001/v1',
        evaluation_role='unvalidated_forecast_packet', held_out_validation_established=False,
        whole_society_validated=False, external_source_authentication=False, limitations=list(LIMITATIONS))
    packet['content_sha256'] = _hash(packet)
    return packet


def freeze(history_path, origin):
    """Read only the supplied origin history. No default sources or outcomes opened."""
    return _packet(_read(history_path), origin)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def score(forecast_path, outcome_path, expected_forecast_sha256):
    """Score an unchanged packet against exactly its one target month."""
    data = _read(forecast_path)
    digest = hashlib.sha256(data).hexdigest()
    if expected_forecast_sha256 != digest:
        raise ValueError('forecast file SHA-256 does not match the retained digest')
    packet = json.loads(data, object_pairs_hook=_unique_object)
    if not isinstance(packet, dict) or packet.get('schema') != SCHEMA:
        raise ValueError('supported forecast packet required')
    content_hash = packet.pop('content_sha256', None)
    if _hash(packet) != content_hash:
        raise ValueError('forecast content hash mismatch')
    # Reconstruct strictly from embedded origin-only history, never from outcomes.
    history = packet.get('history_csv')
    if not isinstance(history, str):
        raise ValueError('embedded history required')
    history = history.encode('utf-8')
    forecast = packet.get('forecast')
    if not isinstance(forecast, dict) or hashlib.sha256(history).hexdigest() != packet.get('history_sha256'):
        raise ValueError('forecast history provenance mismatch')
    rebuilt = _packet(history, forecast.get('origin_month'))
    rebuilt.pop('content_sha256')
    if _hash(rebuilt) != _hash(packet):
        raise ValueError('packet rules, implementation or forecast do not reconcile with origin-only history')
    outcomes = _read(outcome_path)
    rows = _rows(outcomes)
    if len(rows) != 1 or rows[0]['month'] != forecast['target_month']:
        raise ValueError('outcome file must contain exactly the forecast target month')
    outcome = rows[0]
    actual, observed_shares = _fit(rows), _shares(outcome)
    masses = [sum(outcome[s + t] for t in STATES) for s in STATES]
    weights = dict(zip(WEIGHTINGS, [(F(1, 3),) * 3, list(map(F, forecast['initial_shares'])), [m / sum(masses) for m in masses]]))
    models = {}
    for method in METHODS:
        matrix = [list(map(F, row)) for row in forecast['matrices'][method]]
        brier = [brier_decomposition(matrix[i], actual[i]) for i in range(3)]
        logs = [log_decomposition(matrix[i], actual[i]) for i in range(3)]
        predicted = list(map(F, forecast['one_month_shares'][method]))
        models[method] = dict(
            brier={w: {c: sum(values[i] * brier[i][c] for i in range(3)) for c in COMPONENTS} for w, values in weights.items()},
            log_score={w: weighted_score(logs, values) for w, values in weights.items()},
            stock_share_total_variation=sum(abs(a - b) for a, b in zip(predicted, observed_shares)) / 2)
    return _jsonable(dict(schema='institutional-lab/forecast-packet-score/v1', forecast_file_sha256=digest,
        forecast_content_sha256=content_hash, history_sha256=packet['history_sha256'],
        outcome_csv_sha256=hashlib.sha256(outcomes).hexdigest(), origin_month=forecast['origin_month'], target_month=forecast['target_month'],
        observed_transition_rows=actual, observed_shares=observed_shares, weights=weights,
        realized_core_mass_thousands=sum(masses), models=models, log_units='nats',
        held_out_validation_established=False, whole_society_validated=False, limitations=list(LIMITATIONS)))


def write_report(output, result, inputs):
    output = Path(output)
    if output.is_symlink():
        raise FileExistsError('refusing symlink output')
    output = output.resolve()
    protected = [ROOT.parent.resolve(), *(Path(p).resolve().parent for p in inputs)]
    if any(output == root or root in output.parents for root in protected):
        raise ValueError('output must be outside empirical and supplied input directory trees')
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, indent=1, allow_nan=False) + '\n').encode('utf-8')
    with output.open('xb') as stream:
        stream.write(payload)
    return hashlib.sha256(payload).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    first = sub.add_parser('freeze')
    first.add_argument('--history', required=True, type=Path)
    first.add_argument('--origin', required=True)
    second = sub.add_parser('score')
    second.add_argument('--forecast', required=True, type=Path)
    second.add_argument('--forecast-sha256', required=True)
    second.add_argument('--outcome', required=True, type=Path)
    for command in (first, second):
        command.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'freeze':
            result, inputs = freeze(args.history, args.origin), [args.history]
        else:
            result, inputs = score(args.forecast, args.outcome, args.forecast_sha256), [args.forecast, args.outcome]
        print(write_report(args.output, result, inputs))
    except (ValueError, OSError, UnicodeError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
