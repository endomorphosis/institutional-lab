"""A small, frozen game-held-out prediction assay on actual human observations.

Run from project root: python -m empirical.v07.benchmark --output empirical/v07/results.json
No external dependencies, no network during evaluation, no society-engine fitting.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import urllib.request

HERE = Path(__file__).resolve().parent
SOURCE_URL = ('https://journals.plos.org/plosone/article/file?'
              'id=10.1371/journal.pone.0165974.s003&type=supplementary')
SOURCE_SHA256 = '45ec8aec8286bc5bc4ae9e4e2b4a72c3678a263c527a47a3271bebcc7633e1b9'
SPLIT_SALT = 'institutional-lab-v07-game-holdout:'
FIELDS = ('game', 'participant', 'wave', 'group_condition', 'starting_status',
          'ingroup_count', 'outgroup_count', 'self_count')
COUNTS = FIELDS[-3:]
CONTEXT = ('group_condition', 'starting_status', 'wave')
WARNING = ('Observed anonymous human allocation data; this is a retrospective '
           'same-study game-held-out prediction demonstration, not independent '
           'external validation, a causal regime estimate, a genetic estimate, '
           'or calibration/validation of the society simulation.')


def _integer(value, label):
    try:
        parsed = int(value)
    except (ValueError, TypeError) as exc:
        raise ValueError(f'{label}: expected integer') from exc
    if str(parsed) != str(value):
        raise ValueError(f'{label}: expected canonical integer')
    return parsed


def normalize_source(raw):
    """Verify the exact published source and retain only required observations."""
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('Published source SHA-256 mismatch')
    normalized = []
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        wave = _integer(row['roundcat'], 'roundcat')
        if _integer(row['roundno'], 'roundno') != 8 * wave:
            raise ValueError('Source wave/round mismatch')
        self_share = float(row['selfgiving'])
        in_share = float(row['ingroupfav'])
        if not all(math.isfinite(x) and 0 <= x <= 1 for x in (self_share, in_share)):
            raise ValueError('Invalid source share')
        self_count = self_share * 8
        in_count = (8 - self_count) * in_share
        if any(abs(x - round(x)) > 1e-7 for x in (self_count, in_count)):
            raise ValueError('Source shares cannot reconstruct integer wave counts')
        self_count, in_count = round(self_count), round(in_count)
        normalized.append(dict(zip(FIELDS, (row['game'], row['id'], wave,
            row['groupness'], row['equalitycondition'], in_count,
            8 - self_count - in_count, self_count))))
    validate_rows(normalized)
    return normalized


def encode_rows(rows):
    handle = io.StringIO(newline='')
    writer = csv.DictWriter(handle, FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return handle.getvalue().encode('utf-8')


def validate_rows(rows):
    if not rows:
        raise ValueError('No observations')
    seen = set()
    subjects = defaultdict(list)
    games = defaultdict(list)
    for row in rows:
        if set(row) != set(FIELDS):
            raise ValueError('Unexpected normalized fields')
        if not isinstance(row['game'], str) or not row['game'] or not isinstance(row['participant'], str) or not row['participant']:
            raise ValueError('Anonymous game/participant codes required')
        if type(row['wave']) is not int or row['wave'] not in range(1, 6):
            raise ValueError('Wave must be an integer from 1 to 5')
        if row['group_condition'] not in ('group', 'individual'):
            raise ValueError('Unknown group condition')
        if row['starting_status'] not in ('equalstatus', 'highstatus', 'lowstatus'):
            raise ValueError('Unknown starting status')
        values = [row[k] for k in COUNTS]
        if any(type(v) is not int or not 0 <= v <= 8 for v in values) or sum(values) != 8:
            raise ValueError('Three nonnegative integer counts must sum to eight')
        key = row['game'], row['participant'], row['wave']
        if key in seen:
            raise ValueError('Duplicate participant-wave')
        seen.add(key)
        subjects[key[:2]].append(row)
        games[row['game']].append(row)
    for subject_rows in subjects.values():
        if {r['wave'] for r in subject_rows} != set(range(1, 6)):
            raise ValueError('Every participant must have all five waves')
        if len({(r['group_condition'], r['starting_status']) for r in subject_rows}) != 1:
            raise ValueError('Participant condition changes within game')
    for game_rows in games.values():
        if len({r['participant'] for r in game_rows}) != 14:
            raise ValueError('Every game must contain 14 participants')
        if len({r['group_condition'] for r in game_rows}) != 1:
            raise ValueError('Group condition must be constant within game')
        status = {r['starting_status'] for r in game_rows}
        if status not in ({'equalstatus'}, {'highstatus', 'lowstatus'}):
            raise ValueError('Invalid game starting-status allocation')
        if status != {'equalstatus'}:
            n_high = len({r['participant'] for r in game_rows if r['starting_status'] == 'highstatus'})
            if n_high != 7:
                raise ValueError('Unequal game must have seven participants of each status')
    return rows


def load_rows(path=HERE / 'observations.csv', manifest_path=HERE / 'manifest.json'):
    raw = Path(path).read_bytes()
    manifest = json.loads(Path(manifest_path).read_text())
    if not isinstance(manifest, dict):
        raise ValueError('Provenance manifest must be a JSON object')
    if manifest.get('data_kind') != 'observed_human_experiment':
        raise ValueError('Expected observed human experiment provenance')
    if manifest.get('source_sha256') != SOURCE_SHA256:
        raise ValueError('Wrong pinned source identity')
    if hashlib.sha256(raw).hexdigest() != manifest.get('normalized_sha256'):
        raise ValueError('Normalized observations SHA-256 mismatch')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8')))
    if reader.fieldnames != list(FIELDS):
        raise ValueError('Wrong normalized column order')
    rows = []
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError('Malformed CSV row')
        for key in ('wave', *COUNTS):
            row[key] = _integer(row[key], key)
        rows.append(row)
    validate_rows(rows)
    if len(rows) != 1120 or len({r['game'] for r in rows}) != 16:
        raise ValueError('Published Study 2 sample dimensions mismatch')
    return rows, manifest


def split_games(rows):
    """Choose by game ID and assigned conditions, never by observed allocations."""
    games = defaultdict(list)
    for row in rows:
        games[row['game']].append(row)
    strata = defaultdict(list)
    for game, group in games.items():
        inequality = 'equal' if {r['starting_status'] for r in group} == {'equalstatus'} else 'unequal'
        strata[(group[0]['group_condition'], inequality)].append(game)
    if len(strata) != 4 or any(len(gs) != 4 for gs in strata.values()):
        raise ValueError('Expected four games in each of four experimental strata')
    test_games = set()
    for games_in_stratum in strata.values():
        ordered = sorted(games_in_stratum,
                         key=lambda g: (hashlib.sha256((SPLIT_SALT + g).encode()).hexdigest(), g))
        test_games.add(ordered[0])
    train = [r for r in rows if r['game'] not in test_games]
    test = [r for r in rows if r['game'] in test_games]
    return train, test


def fit(train, contextual=False):
    """Fixed add-one categorical count estimator. Call only with training rows."""
    if not train:
        raise ValueError('Training observations required')
    totals = [1, 1, 1]
    cells = defaultdict(lambda: [1, 1, 1])
    for row in train:
        key = tuple(row[k] for k in CONTEXT)
        for i, field in enumerate(COUNTS):
            totals[i] += row[field]
            if contextual:
                cells[key][i] += row[field]
    probability = lambda counts: tuple(c / sum(counts) for c in counts)
    return {'pooled': probability(totals),
            'cells': {key: probability(counts) for key, counts in cells.items()},
            'fit_games': tuple(sorted({r['game'] for r in train})), 'alpha': 1}


def predict(model, row):
    return model['cells'].get(tuple(row[k] for k in CONTEXT), model['pooled'])


def score(rows, model):
    """Losses from aggregate counts; no assertion of independent token trials."""
    by_game = defaultdict(lambda: {'tokens': 0, 'log_loss': 0.0, 'brier': 0.0})
    for row in rows:
        ps = predict(model, row)
        stats = by_game[row['game']]
        stats['tokens'] += 8
        for i, field in enumerate(COUNTS):
            stats['log_loss'] -= row[field] * math.log(ps[i])
            stats['brier'] += row[field] * sum((p - (i == j)) ** 2 for j, p in enumerate(ps))
    if not by_game:
        raise ValueError('Evaluation observations required')
    per_game = {game: {k: (v / st['tokens'] if k != 'tokens' else v) for k, v in st.items()}
                for game, st in sorted(by_game.items())}
    return {'n_games': len(per_game), 'per_game': per_game,
            'mean_game_log_loss': sum(st['log_loss'] for st in per_game.values()) / len(per_game),
            'mean_game_brier': sum(st['brier'] for st in per_game.values()) / len(per_game)}


def describe(rows, keys=()):
    buckets = defaultdict(list)
    for row in rows:
        buckets[tuple(row[k] for k in keys)].append(row)
    output = []
    for key, group in sorted(buckets.items()):
        counts = [sum(r[k] for r in group) for k in COUNTS]
        total = sum(counts)
        nonself = counts[0] + counts[1]
        output.append({**dict(zip(keys, key)), 'n_games': len({r['game'] for r in group}),
                       'participant_waves': len(group), 'tokens': total,
                       **dict(zip(COUNTS, counts)),
                       'ingroup_share_all_tokens': counts[0] / total,
                       'outgroup_share_all_tokens': counts[1] / total,
                       'self_share_all_tokens': counts[2] / total,
                       'ingroup_share_nonself_tokens': counts[0] / nonself if nonself else None,
                       'all_self_waves': sum(r['self_count'] == 8 for r in group)})
    return output


def run(rows, manifest):
    train, test = split_games(rows)
    models = {name: fit(train, contextual) for name, contextual in
              (('pooled', False), ('condition_wave', True))}
    results = {}
    for name, model in models.items():
        results[name] = {'training_scores': score(train, model), 'test_scores': score(test, model),
                         'parameters': {'alpha': model['alpha'], 'pooled': list(model['pooled']),
                            'cells': [{**dict(zip(CONTEXT, key)), 'probabilities': list(value)}
                                      for key, value in sorted(model['cells'].items())]}}
    return {'schema': 'institutional-lab-v07-human-game-benchmark-1',
            'warning': WARNING, 'data_kind': manifest['data_kind'],
            'source_doi': manifest['source_doi'], 'source_sha256': SOURCE_SHA256,
            'normalized_sha256': manifest['normalized_sha256'],
            'split_salt': SPLIT_SALT,
            'train_games': sorted({r['game'] for r in train}),
            'test_games': sorted({r['game'] for r in test}),
            'train_participants': len({(r['game'], r['participant']) for r in train}),
            'test_participants': len({(r['game'], r['participant']) for r in test}),
            'models': results,
            'test_log_loss_condition_wave_minus_pooled':
                results['condition_wave']['test_scores']['mean_game_log_loss'] -
                results['pooled']['test_scores']['mean_game_log_loss'],
            'all_observed_descriptive': describe(rows),
            'condition_status_wave_descriptive': describe(rows, CONTEXT),
            'uncertainty': 'Four held-out games; game scores shown, no independent-token SE or causal p-value.',
            'simulation_parameters_updated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--refresh-observations', action='store_true',
                        help='Download exact public source, verify pinned SHA and regenerate normalized CSV')
    args = parser.parse_args()
    if args.refresh_observations:
        raw = urllib.request.urlopen(SOURCE_URL, timeout=30).read()
        normalized = encode_rows(normalize_source(raw))
        manifest = json.loads((HERE / 'manifest.json').read_text())
        if hashlib.sha256(normalized).hexdigest() != manifest['normalized_sha256']:
            parser.error('Refreshed normalized checksum differs; refusing to replace observations')
        (HERE / 'observations.csv').write_bytes(normalized)
    rows, manifest = load_rows()
    result = json.dumps(run(rows, manifest), indent=2, allow_nan=False) + '\n'
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
